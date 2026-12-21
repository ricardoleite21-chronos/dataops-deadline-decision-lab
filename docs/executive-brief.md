# Decision brief | Protect critical BI deadlines

**Decision:** in the delayed-hand-off setting, run a four-week trial of earlier warnings, with an illustrative £400 ceiling. Do not commit to a permanent policy on the strength of this simulation.

**Why:** at the default seed, warnings reduce critical misses from 34 to 22 out of 80 for £314. Targeted retries and a feeder fix each reduce the same baseline to 29, at £269 and £336.67, respectively. The decision rule prioritises the number of critical deadlines met before picking the cheaper option. At £200, keep the baseline and collect evidence.

**When the choice changes:** with more transient job errors, one pre-approved and safe retry is the best simulated option (41 to 23 misses, £322.33). Where a known feeder repeatedly starts late, fix that specific dependency (32 to 12, £336.67). Neither conclusion transfers to another workload without evidence.

**What the warning does not solve:** in the hand-off replay there are 33 warnings. Three deliveries would have been on time anyway, and 13 warned deliveries are still late. D01-01 is blocked upstream; the 45-minute notice helps communicate the risk but not meet the deadline. These two warning-quality measures answer different questions.

## Who decides and when to stop

| Role | Agreement before a pilot |
| --- | --- |
| BI service owner | Agree which deadlines are critical and use delivery time, not job success, as the acceptance measure. |
| On-call lead | Start in shadow mode, with no automated retries and at most two warnings a day. If false warnings exceed 25% of a sample of at least 20, tune rather than expand. |
| Source owner | Take a dependency change only after recurring misses are tied to that feeder and a rollback is agreed. |
| Budget sponsor | Review the cap weekly. Stop if the cap cannot be met or if the pilot provides no usable lead time. |

**Pilot evidence:** log the detection time, delivery deadline, acknowledgement, action and actual arrival. Seek a median lead of at least 20 minutes and report unacted warnings separately. Shadow mode can validate notice and alert burden; it cannot prove how many delays would have been prevented. A separately agreed live trial would be needed to measure that.
