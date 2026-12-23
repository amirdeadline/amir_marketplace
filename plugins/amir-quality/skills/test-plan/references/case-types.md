# Case types and when they apply

| Type | Use when | Ask |
| --- | --- | --- |
| Positive | Always | Does the main path give the stated result? |
| Negative | Input, permission or state can be wrong | Is it refused, with a useful message and no side effect? |
| Boundary | There is a limit, range, size, date or count | What happens at zero, one, the limit, just past it, and with an empty or very long value? |
| Integration | Two parts exchange data or events | Do both sides agree on format, errors, time-outs and versions? |
| End-to-end | A journey is critical to users or revenue | Does the whole path work in an environment like production? |
| Regression | Existing behaviour is close to the change | Which behaviour must stay the same? Does each fixed bug have a test? |
| Failure | A dependency, node, link or disk can fail | What does the user see, what is lost, and is it reported? |
| Recovery | Service must return after a failure | Does it recover by itself, how fast, with consistent data? Does rollback or restore work? |
| Security | There is login, authorization, secrets or untrusted input | Can one user reach another user's data? Is hostile input handled? |
| Concurrency | Several users, workers or retries act at once | What if the same request arrives twice, or two updates overlap? |
| Performance | There is a stated time, load or volume target | Is the target met under the stated load? Without a target, ask for one. |
| User acceptance | Fitness for the job needs a person | Can a real user finish the task without help, in their own terms? |

## Infrastructure and network changes

Add these when the plan covers a network, platform or migration:

- Reachability before and after, from each user group to each service, including what must stay blocked.
- Loss of one device, link, zone or provider at a time, measuring the interruption and the return to normal.
- Failback, not only failover. Many designs are tested in one direction only.
- Name resolution, time, authentication, logging and monitoring after the change.
- Rollback rehearsal with the time it takes.

## Common mistakes

- A test that repeats the implementation and passes whatever the code does.
- Mocking the part that carries the risk.
- Only end-to-end tests: slow, and hard to trace to a cause.
- One long case with several expected results. Split it so that a failure points to one thing.
- Tests that depend on the order in which they run or on data left behind by another test.
