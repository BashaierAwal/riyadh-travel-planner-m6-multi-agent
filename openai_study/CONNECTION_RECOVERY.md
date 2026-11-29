# Connection recovery appendix — 29 November 2026

After 43 formal attempts, a network timeout stopped the worker during the coordinator repair stage. That failed attempt remains saved and is not run again. The next scheduled attempt resumed after inspection.

A separate operational continuation process now waits 60 seconds after a connection/timeout error or HTTP 408, 500, 502, 503 or 504, then starts only unstarted attempts under the same frozen generation policy. It stops for rate/account errors, the spending guard, changed evidence, interrupted journals or a manual stop file. It also stops after three consecutive short service stops or twelve service stops in total. Every stop, wait and continuation is logged.

This process changes scheduling only. It does not retry a failed completed record, change the prompt, model, tools, per-stage/per-attempt request caps or timeout, or remove a failed result from the denominator. The shared conservative $4.50 spending guard still covers all study requests. Temporary sleep prevention remains active through recovery waits.

The formal generation source remains `b1847286cadf7d64c4003619fae54841da2e2297`. The operational source is published separately so that the recovery policy can be inspected without altering the frozen source identity.


## Local connectivity incident

Two G16 repetition-22 attempts failed immediately because the recovery process lacked internet access. They remain saved and are not retried. The [incident record](evidence/LOCAL_CONNECTIVITY_INCIDENT.json) distinguishes this setup problem from planning errors. The recovery process now checks connectivity without a key before starting another formal attempt. A passed check confirms network access only; it does not establish account credit or model-generation availability.
