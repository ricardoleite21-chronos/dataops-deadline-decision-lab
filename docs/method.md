# Replay design and KPI contract

## Comparison unit

Twenty fictional working days, eight scheduled BI deliveries a day, four marked critical. Each scenario changes the mix of source and run conditions. Exactly the same event history feeds all four replay options within a scenario. Three histories are independent comparisons, not a sample from one organisation. Minutes are measured from midnight; all examples are within a single morning.

## Interventions

- **Baseline:** the generated delivery minute is unchanged.
- **Earlier warning:** at T−45, alert if the source has not become ready. Reserve up to two alerts per day for critical slots in schedule order; a single non-critical warning can use spare capacity after the last published critical checkpoint. For an actionable hand-off, the model grants up to 34 minutes of recovery, no earlier than 20 minutes after the alert; the event's eventual cause affects the simulated benefit, not whether the alert fires. Permanent and shared-source blockers are not rescued.
- **Targeted retry:** after an observed transient error, retry once only for operations marked safe to repeat and only if the assumed 17-minute retry fits by the deadline. No retry is made for known unsafe operations or if the time budget is insufficient.
- **Upstream fix:** change only the previously designated feeder family, assumed to deliver 40 minutes sooner. Other source failures are unaffected.

This is an illustrative replay, not a fitted model. No concurrent contention, queue dynamics, staffing outages, cascading effects, or joint interventions are modelled. Comparing outcomes with and without a policy is mechanical under these assumptions, not causal evidence about a real team.

## Scorecard

| Measure | Definition |
| --- | --- |
| Missed delivery | Final delivery minute strictly exceeds the deadline. Exactly on time counts as met. |
| Critical miss | A missed delivery on the predefined critical list. Denominator: 80 in each default replay. |
| Critical miss avoided | The same critical delivery is late in the baseline but on time in the policy replay. |
| Unnecessary warning | An issued warning for a delivery that would have been on time in the paired baseline. |
| Warned but still late | An issued warning where baseline and policy both miss the deadline. It measures limits of intervention, not false alerts. |
| Notice | Deadline minute minus signal minute. T−45 warnings give 45 minutes by design, not by empirical observation. |
| Cases touched | A warning, a single retry, or a delivery affected by the upstream change. These are not effort equivalents. |

## Hypothetical pilot costs and selection

Labour is costed at £40 an hour. The four-week fixed cash allowance and initial labour are respectively: warning £110 and 75 min; retry £175 and 105 min; upstream £240 and 145 min. Each warning adds 7 min and each retry 4 min; the feeder option has no per-delivery manual work in this simplified model. Costs are rounded to pennies. The rule ranks eligible options first by fewer critical misses, then by lower cost; options that do not improve on the baseline are never funded. Do not interpret these costs as supplier quotes, corporate KPIs, actual savings or promised ROI.

The seed controls the run mix and timings. The dashboard budget applies to the chosen scenario only.
