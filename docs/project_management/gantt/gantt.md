# §9 Gantt — interim submission to final submission

Scope: the work still open after the 13 Jan 2027 interim submission, through
the named milestones the work plan calls out (DAE, full web flow, user test,
final pitch, final report). This is a two-semester project
(`Final_Project_Guidelines_2026`); the final submission and demo land
**after the end of the 2nd semester**, whose exact date the course has not
published yet. Rather than invent one, the near-term tasks below are dated
concretely and the final milestone is left as an explicit placeholder —
consistent with how this report flags other not-yet-known numbers (e.g. the
`[RUN]` placeholders in `05_model_selection_reut.md`) instead of guessing.

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title DeckMind AI – interim to final submission
    excludes weekends

    section Interim (done)
    Interim report submitted            :milestone, m1, 2027-01-13, 0d

    section DAE (Reut)
    Implement + train DAE                :dae1, 2027-01-14, 10d
    Evaluate vs. Item2Vec on §3 target    :dae2, after dae1, 4d
    Decision: promote DAE or keep Item2Vec :milestone, m2, after dae2, 0d

    section Full web flow (Ziv)
    Persist recommendation_runs/items     :web1, 2027-01-14, 7d
    Wire the chosen model from m2          :web2, after m2, 5d
    Expand UI past the thin slice          :web3, after web1, 10d

    section User test (Ziv + team)
    Recruit participants                  :ut1, after web3, 5d
    Run sessions, log acceptance feedback :ut2, after ut1, 5d
    Analyze acceptance/usability results  :ut3, after ut2, 3d

    section Final deliverables
    Final report draft                    :fr1, after ut3, 14d
    Final pitch prep (demo + slides)      :fp1, after fr1, 5d
    Final submission + demo (date TBD — after end of 2nd semester) :milestone, m3, after fp1, 0d
```

| Milestone / task | Owner | Window | Depends on |
| --- | --- | --- | --- |
| DAE implement + train | Reut | 14–23 Jan | Item2Vec (shipped) |
| DAE vs. Item2Vec evaluation | Reut | 24–27 Jan | DAE trained |
| **Decision: promote DAE or keep Item2Vec** | Reut | 28 Jan | Evaluation result |
| Persist `recommendation_runs`/`recommendation_items` | Ziv | 14–20 Jan | None — independent of the DAE decision |
| Wire the chosen model into the backend | Ziv | 28 Jan – 1 Feb | DAE/Item2Vec decision |
| Expand UI past the thin slice | Ziv | 14–23 Jan | None — can run in parallel with DAE |
| Recruit user-test participants | Ziv + team | after UI expansion | Web flow far enough along to test |
| Run user-test sessions | Ziv + team | +5 days | Participants recruited |
| Analyze acceptance/usability | Ziv | +3 days | Sessions run |
| Final report draft | All | 14 days after user test | Final model + user-test results |
| Final pitch prep | All | 5 days after report draft | Report draft, final demo working |
| **Final submission + demo** | All | TBD — after end of 2nd semester | Course has not published the date |

Plan B per the two biggest schedule risks is already in `risk_register.md`:
"Advanced models overfit or take too long" (DAE) and "No real users for
evaluation" (user test) — both degrade gracefully to what's already shipped
(Item2Vec as primary, offline hidden-card evaluation as the evidence of
value) rather than blocking the final submission on either one.
