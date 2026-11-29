import json
from pathlib import Path
import tempfile
import unittest

from .provider import DollarLedger, OpenAIClient, openai_schema
from revision.provider import BudgetError, ServiceError

MODEL = 'gpt-4o-mini-2024-07-18'


class ProviderTests(unittest.TestCase):
    def test_function_history_and_optional_schema(self):
        requests = []
        class Tools:
            def call(self, name, args):
                self.called = name, args
                return [{'place_id': 'fixture'}]
        tools = Tools()
        def transport(model, body):
            requests.append(json.loads(json.dumps(body)))
            if len(requests) == 1:
                return {'status': 'completed', 'output': [{'type': 'function_call',
                    'call_id': 'call1', 'name': 'find_hotels', 'arguments': '{"budget_level":"Low"}'}]}
            return {'status': 'completed', 'output': [{'type': 'message', 'content':
                [{'type': 'output_text', 'text': '{"ok":true}'}]}]}
        client = OpenAIClient('private-fixture', 5, pacing=0, transport=transport)
        result = client.complete('Return JSON', tools, 11, MODEL, lambda x: None, allowed=['find_hotels'])
        self.assertEqual(result, {'ok': True})
        self.assertEqual(tools.called, ('find_hotels', {'budget_level': 'Low'}))
        self.assertEqual(requests[1]['input'][-1]['call_id'], 'call1')
        self.assertEqual(requests[1]['input'][-2]['type'], 'function_call')
        self.assertFalse(requests[0]['tools'][0]['strict'])
        self.assertFalse(requests[0]['store'])
        self.assertNotIn('seed', requests[0])
        self.assertEqual(requests[0]['tools'][0]['parameters']['type'], 'object')

    def test_request_limits_and_redaction(self):
        client = OpenAIClient('sk-private-secret', 1, pacing=0, transport=lambda m,b: {})
        self.assertNotIn('sk-private-secret', client.sanitize('failure sk-private-secret'))
        client.request(MODEL, {}, lambda x: None)
        with self.assertRaises(BudgetError): client.request(MODEL, {}, lambda x: None)

    def test_incomplete_output_is_failure(self):
        client = OpenAIClient('private-fixture', 1, transport=lambda m,b:
                              {'status': 'incomplete', 'output': []})
        with self.assertRaises(ServiceError):
            client.complete('JSON', None, 11, MODEL, lambda x:None, allowed=[])

    def test_persisted_budget_unknown_usage_and_no_overspend(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'ledger.json'
            ledger = DollarLedger(path, .01)
            row = ledger.reserve(MODEL, {'max_output_tokens': 100})
            self.assertGreater(ledger.used, 0)
            self.assertEqual(DollarLedger(path).used, ledger.used)
            ledger.settle(row, {'usage': {'input_tokens': 10, 'output_tokens': 10}})
            self.assertAlmostEqual(ledger.used, .0000075)
            tight = DollarLedger(path, ledger.used)
            with self.assertRaises(BudgetError): tight.reserve(MODEL, {'max_output_tokens': 100})

    def test_schema_conversion(self):
        self.assertEqual(openai_schema({'type':'ARRAY','items':{'type':'STRING'}}),
                         {'type':'array','items':{'type':'string'}})


if __name__ == '__main__': unittest.main()
