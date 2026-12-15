# §3 Player workflow and product measures

A player pastes 37 Main Deck cards and an optional Extra and Side Deck. The player wants to finish a legal list while preserving an existing strategy. DeckMind resolves names, reports unrecognised entries and distinguishes an incomplete list from one that already violates a rule. For instance, two copies in the Main Deck and two in the Side Deck exceed the usual three-copy limit even if each section looks valid on its own.

The player corrects spelling and copy counts, then requests ten suggestions. The service takes context from known Main Deck identities. It excludes cards already present and checks candidates against the available restrictions. Each result includes a score and a reason. A shared pattern in example lists is evidence of association. The reason should never imply a guaranteed combo or victory. The player can currently edit the input and submit it again. Explicit acceptance, rejection, session timing and a finish action are proposed additions to the study workflow.

## Proposed user test

Use equivalent partial lists in two conditions, with and without ranked assistance. Alternate the order across players. Use the same format, rule date, time limit and completion instructions. Record only anonymous study IDs, condition, timing, counts, actions and final validation. Exclude test accounts, automated traffic and retries. Record abandonment separately. Report the participant count alongside each estimate and summarize repeated tasks within participant before comparing conditions.

| Measure | Operational definition | Interpretation |
| --- | --- | --- |
| Suggestion acceptance | Count distinct accepted items divided by distinct accepted plus rejected items. Use the final verdict per user and item in recommendation_feedback. Report saved and unanswered items separately. | Measures explicit decisions. Also report decisions per item shown to reveal response bias. |
| Legal completion | Completed lists passing a fresh check divided by all completed lists. Separately report legal completions per task started. | Require known cards, correct sections, 40–60 Main cards, 0–15 per other section, combined copy limits and confirmed rules for the selected date. Mark missing rules as unverified. |
| Completion time | Median and interquartile range from first valid import to first confirmed legal completion. Report timeouts separately. | Compare paired times for completed tasks and provide completion rates so slow abandoned tasks remain visible. |
| Satisfaction | After each condition ask “How satisfied were you with the process of completing this deck?” Use 1 (very dissatisfied) to 5 (very satisfied). | Report the distribution, median, response rate and optional coded reasons. |

The study will test whether assistance reduces typical completion time while preserving legal completion. A high acceptance rate alone can reflect familiar staples. Compare acceptance for common and uncommon cards, using training data to define popularity. Offline Recall@20 measures a different outcome. The present database contains no evidence for a user satisfaction or time-saving claim.
