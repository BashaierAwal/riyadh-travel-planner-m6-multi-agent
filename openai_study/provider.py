"""Audited Responses client. No network calls occur during import."""
import json
import os
from pathlib import Path
import re
import time
import urllib.error
import urllib.request
import uuid

from revision.provider import BudgetError, ServiceError, clean_json
from revision.tools import declarations

PRICES = {'gpt-4o-mini-2024-07-18': (0.15, 0.60),
          'gpt-4.1-mini-2025-04-14': (0.40, 1.60),
          'gpt-4.1-2025-04-14': (2.00, 8.00)}
STAGE_NOTE = ('\nStage boundary: Perform only the current role and return its requested JSON message. '
              'The trip rules describe the final plan; an intermediate role need not complete other roles. '
              'Use only tools offered in this stage. Once you have the information needed for this role, '
              'return its JSON message instead of repeating the same searches.')


def save(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix('.tmp')
    with temp.open('w') as stream:
        json.dump(value,stream,indent=2,allow_nan=False);stream.write('\n');stream.flush();os.fsync(stream.fileno())
    temp.replace(path)


class DollarLedger:
    """Unknown billed usage keeps its pessimistic reservation, never a zero cost."""
    def __init__(self, path, cap=4.50):
        self.path=Path(path);self.cap=cap
        self.rows=json.loads(self.path.read_text()) if self.path.exists() else []

    @property
    def used(self):
        return sum(row.get('observed_usd') if row.get('observed_usd') is not None else row['reserved_usd'] for row in self.rows)

    def reserve(self, model, body):
        price=PRICES[model]
        ceiling=((len(json.dumps(body,ensure_ascii=False).encode())+2048)*price[0]+body['max_output_tokens']*price[1])/1e6
        if self.used+ceiling>self.cap:
            raise BudgetError('Study dollar cap reached before request')
        row={'id':uuid.uuid4().hex,'model':model,'reserved_usd':ceiling,'observed_usd':None,'state':'reserved'}
        self.rows.append(row);save(self.path,self.rows)
        return row

    def settle(self,row,response):
        usage=response.get('usage') or {}
        if type(usage.get('input_tokens')) is int and type(usage.get('output_tokens')) is int:
            price=PRICES[row['model']]
            # Ignore caching discounts for the spending guard; keep a conservative total.
            row['observed_usd']=(usage['input_tokens']*price[0]+usage['output_tokens']*price[1])/1e6
            row['usage']=usage;row['state']='usage_recorded'
        save(self.path,self.rows)


def openai_schema(value):
    if isinstance(value,list):return [openai_schema(x) for x in value]
    if not isinstance(value,dict):return value
    return {key: (item.lower() if key=='type' and isinstance(item,str) else openai_schema(item)) for key,item in value.items()}


class OpenAIClient:
    mode='live'
    def __init__(self,key,max_requests,*,pacing=3,timeout=60,ledger=None,transport=None,clock=time.monotonic,sleep=time.sleep):
        if not isinstance(key,str) or len(key)<8:raise ValueError('A private API credential is required')
        if type(max_requests) is not int or max_requests<1:raise ValueError('An explicit request cap is required')
        self._key=key;self.cap=max_requests;self.count=0;self.pacing=pacing;self.timeout=timeout
        self.ledger=ledger;self.transport=transport;self.clock=clock;self.sleep=sleep;self.last=None
        if transport:self.mode='fixture'

    def sanitize(self,value):
        if isinstance(value,str):return re.sub(r'sk-[A-Za-z0-9_-]{8,}','[REDACTED]',value.replace(self._key,'[REDACTED]'))
        if isinstance(value,list):return [self.sanitize(x) for x in value]
        if isinstance(value,dict):return {k:self.sanitize(v) for k,v in value.items()}
        return value

    def request(self,model,body,emit):
        if model not in PRICES:raise ValueError('Use a registered model snapshot')
        if self.count>=self.cap:raise BudgetError('Session request limit reached')
        body={'model':model,**body}
        reservation=self.ledger.reserve(model,body) if self.ledger else None
        if not self.transport and not self.ledger:raise ValueError('A spending ledger is required for live requests')
        delay=0 if self.last is None else max(0,self.last+self.pacing-self.clock())
        if delay:
            start=self.clock();self.sleep(delay);emit({'kind':'pacing_wait','requested_seconds':delay,'elapsed_seconds':self.clock()-start})
        self.last=self.clock();self.count+=1
        emit({'kind':'http_request','number':self.count,'model':model,'endpoint':'https://api.openai.com/v1/responses','body':self.sanitize(body)})
        start=self.clock()
        try:
            if self.transport:response=self.transport(model,body)
            else:
                request=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(body,allow_nan=False).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+self._key},method='POST')
                with urllib.request.urlopen(request,timeout=self.timeout) as stream:response=json.load(stream)
            if reservation:self.ledger.settle(reservation,response)
            emit({'kind':'http_response','number':self.count,'status':200,'body':self.sanitize(response),'elapsed_seconds':self.clock()-start})
            return response
        except urllib.error.HTTPError as error:
            try:body=json.loads(error.read())
            except (ValueError,OSError):body={'error':'Unreadable provider error'}
            emit({'kind':'http_response','number':self.count,'status':error.code,'body':self.sanitize(body),'elapsed_seconds':self.clock()-start})
            raise ServiceError(error.code,f'Provider returned HTTP {error.code}; batch stopped') from None
        except (urllib.error.URLError,TimeoutError,OSError) as error:
            emit({'kind':'http_failure','number':self.count,'type':type(error).__name__})
            raise ServiceError(None,'Connection or timeout failure; batch stopped') from None

    def complete(self,prompt,tools,seed,model,emit,*,allowed,max_requests=12):
        history=[{'role':'user','content':prompt+STAGE_NOTE}]
        emit({'kind':'provider_configuration','model':model,'repeat_label':seed,'seed_parameter_sent':False,'api':'Responses','store':False})
        for _ in range(max_requests):
            body={'input':history,'temperature':0,'max_output_tokens':8192,'store':False,'text':{'format':{'type':'json_object'}}}
            if allowed:
                body['tools']=[{'type':'function',**openai_schema(spec),'strict':False} for spec in declarations(allowed)]
                body['parallel_tool_calls']=False
            response=self.request(model,body,emit)
            if response.get('status')!='completed':raise ServiceError(None,'Provider response did not complete')
            output=response.get('output',[])
            if not isinstance(output,list):raise ValueError('Invalid provider output')
            calls=[item for item in output if item.get('type')=='function_call']
            if len(calls)>20:raise BudgetError('More than 20 tool calls in one model response')
            if not calls:
                text=''.join(part.get('text','') for item in output if item.get('type')=='message' for part in item.get('content',[]) if part.get('type')=='output_text')
                emit({'kind':'model_output','model':model,'raw_text':self.sanitize(text)})
                return clean_json(text)
            history.extend(output)
            for call in calls:
                if not isinstance(call.get('call_id'),str):raise ValueError('Missing function call identifier')
                name=call.get('name');arguments=clean_json(call.get('arguments',''))
                value=tools.call(name,arguments if arguments is not None else {}) if name in allowed else {'error':'Tool is unavailable in this stage'}
                history.append({'type':'function_call_output','call_id':call['call_id'],'output':json.dumps({'result':value},ensure_ascii=False,allow_nan=False)})
        raise BudgetError('Model stage request limit reached')
