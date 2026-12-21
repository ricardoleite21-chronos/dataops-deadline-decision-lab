# What each module changed

These are Ricardo's independent applications of the modules, not a claim that the programme taught DataOps or set this assignment. Certificate titles are kept in Spanish as issued.

| Module certificate | Concept applied | Concrete choice in this case | Evidence |
| --- | --- | --- | --- |
| Desarrollo de un caso de negocios | Compare alternatives against a decision criterion | Compare warnings, retries and source repair with a do-nothing baseline; fund at most one option | [Decision brief](executive-brief.md), [recommendation rule](../src/replay.py) |
| Enfoque en el cliente | Define value from the user's point of view | Count whether a BI consumer gets their critical delivery on time. A late success is still late | [KPI contract](method.md), [SQL definition](../sql/scorecard.sql) |
| Fundamentos de finanzas | Recognise the opportunity cost of a constrained budget | Price fixed cash commitments, set-up and response time; test what changes at £200 rather than assuming a positive return | [Cost assumptions](method.md), [budget control](../dashboard.html) |
| Fundamentos de marketing | Explain the benefit in the audience's language | Describe availability by the deadline for BI consumers, not just workflow completion; the opening decision strip states the action, cost and expected effect | [Dashboard](../dashboard.html), [brief](executive-brief.md) |
| Medición del desempeño | Fix the denominator and track unintended effects | Report critical misses alongside unnecessary alerts and warned deliveries that still miss; compare options on identical runs | [SQL scorecard](../sql/scorecard.sql), [tests](../tests/test_replay.py) |
| Negociación | Agree responsibilities and concessions before committing | A BI owner agrees deadlines, an on-call lead sets alert capacity, and a source owner accepts evidence before funding source repair | [Decision gates](executive-brief.md#who-decides-and-when-to-stop) |

[Programme and six modules: credential index](../certificate/README.md)
