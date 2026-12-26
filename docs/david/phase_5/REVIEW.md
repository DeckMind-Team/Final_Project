# David’s data review for the interim report

19 December 2026. Compared the working tree at 0f9e19b with main at a5ad351. The two trees were identical before this review. All changes are confined to David’s documents and checks. No changes to models, splits, shared infrastructure or database records.

**Decision.** Proceed with the HF community data for interim experiments. The original shared tournament import remains deferred. The 100-deck cohort is private and reserved for descriptive comparison and testing. The separate 364-deck audit is evidence of collection and source coverage. Neither cohort supplies an interim model result. Check for permission replies on 20 December. Until the scope is clear, keep tournament rows private.

## Cross-chapter checks

| Evidence | Verified interpretation | Where it matters |
| --- | --- | --- |
| [Community export checks](verify.py) | 14,683 catalogue cards, 512 missing TCG release dates. Of 245 imported lists, 29 exceeded Extra size and 10 exceeded copy limits, with no overlap. 206 passed the stored rules. No event dates. | §4.1–4.6 and §6. Do not infer a 2017 event date. Earlier 324 → 261 → 255 counts are historical intake figures, outside this export. |
| [Group review](REUT.md) | 202 community groups vs 38 groups within the 100-deck cohort. Earlier five-seed diagnostic counts are distinct from final measurements. | §3, §5 and §6 still contain run placeholders. Only Reut can confirm final results. |
| [2026 selection](../phases_1_2/DATA_CARD.md) | 127 candidates, 18 exclusions, 109 eligible, 9 reserve, 100 selected. Four events × 25, 4,281 section rows, 7,225 copies. Exact placements unverified. | §4, §7 and Appendix C. Report conditional selection and geographic bias. |
| [2025 collection](../ycs_2025/EVIDENCE.md) | 514 candidates minus 150 exclusions leaves 364 unique compositions across 16 events. Of 68 matched, 53 have a supported finish (47 exact, six bands), 15 have numbering only. 296 unmatched plus 15 leaves 311 without joint confirmation. | §4 and §9. The 53 are included in 68. Keep this collection separate from the 100. |
| [EDA](../phase_3/summary.csv) | Main slots 8,745 vs 4,225. Distinct identities 1,781 vs 289, intersection 34, union 2,036. Mean sizes 42.45 vs 42.25. | Appendix C and standalone §4. Use the same denominator for every comparison. |
| [Schema](../database.md) | Checked seven tables, 82 fields and the relationships inside the selected scope against db/schema.sql. The ERD highlights selected keys. | Appendix B. The private dictionary contains 64 separate fields. |
| [Draft report](../phase_4/David.md) | Updated Plan B, 2025 evidence, permissions, AI disclosure and proposed KPI status in Markdown, Word and PDF. | The revised standalone report has ten pages, three tables, six figures and 23 distinct external link targets. No combined report was regenerated. |

For changes requested from the chapter authors see [Ziv](ZIV.md) and [Reut](REUT.md). [David’s disclosure](APPENDIX_E.md) is ready for individual confirmation and integration.

## Product measures

Checked [the use case](../../reports/interim/sections/03_use_case_david.md), [schema](../../../db/schema.sql), [web client](../../../web/src/services/api.ts), [recommendation endpoint](../../../backend/app/routes/recommendations.py) and [legality service](../../../backend/app/services/legality_service.py). The API serves a response without a persisted study session. All four outcomes are proposed. None can be reported as measured from the current prototype.

| Measure | Definition for the study | Current evidence and gap |
| --- | --- | --- |
| Acceptance | Accepted / (accepted + rejected), one final decision per user and item. Also report decisions / displayed items. Leave a zero denominator undefined. | The schema enforces a unique item/user pair and supports saved_for_later. Exposures and responses still need collection. Count saved and unanswered separately. |
| Legal completion | Verified legal submissions / all submitted, and verified completions / all started. Keep unknown rules in the denominator and label them unverified. | The API can check a list under stored rules. Record the selected rule version and a fresh check at completion. Suggested-card filtering alone cannot establish this outcome. |
| Completion time | First valid import to first confirmed legal finish. Report paired differences, median and IQR, including separate timeout and withdrawal counts. | No paired task clock or reliable finish log. API latency is a different quantity. |
| Satisfaction | Same 1–5 question after each condition, distribution, median and response rate. | Requires voluntary responses and a pseudonymous task key. Offline recall cannot substitute. |

For a future study, alternate the order of assisted and unassisted tasks and match format, rules and time limits. Keep participant keys separate and omit free text and direct identifiers from the analysis export.

## Private storage

Checked the current Git index and ignore rules locally. Only metadata is tracked under data/exports. Git ignores both test exports, the SQLite database and the ZIPs. The root .dvcignore has comments only. No tracked .dvc artifact pointers, dvc.yaml or dvc.lock were found, and no nested .dvcignore or .dvc pointer was found under data. This does not prove that a remote has never received files. DVC was unavailable on PATH. No remote contents were examined, no data were staged and no DVC operations were run.

Before any directory-wide tracking, Ziv should review the [DVC exclusion rules](https://doc.dvc.org/user-guide/project-structure/dvcignore-files). Keep private directories outside shared tracking, including data/exports/david_* and any copies in staging. Prefer an explicit allowlist of approved files. Check the proposed paths with dvc check-ignore and inspect the staged inventory before sharing. The shared configuration was left untouched.

## Rules and handoff verification

**25 December follow-up.** The [new comparison](../phase_3/RULES.md) closes the three omissions recorded below. See the [updated architecture review](dec25/REVIEW.md#ziv) for the changes since this 19 December review.

The read-only Neon query on 19 December returned 245 shared decks, zero shared tournaments, one shared ban list and 100 private test decks. The shared TCG snapshot dated 19 November has 253 entries. A full outer join against the 256 reconstructed entries for 11 November found just three omissions. Dormouse (32061192) and White Rabbit (69272449) are limited to one each. White Binder (95454996) is forbidden. The [September](https://www.yugioh-card.com/en/limited/list_2026-09-21/) and [October](https://www.yugioh-card.com/en/limited/list_2026-10-19/) publications agree. [Event checks](../phase_3/restrictions.csv) found two single copies in Columbus and no violations. No rule was changed. Both load_banlists.py and load_cards.py can replace existing entries. Recheck the target snapshot and obtain explicit approval before correction.

Both internal packages for Ziv passed CRC, membership, SHA-256, local link, source-content and CSV header checks. The review did not transmit them. They contain the earlier appendix materials. Use the updated report and separate notes for the 19 December decision.

| Archive | Members including manifest | SHA-256 |
| --- | ---: | --- |
| Ziv_phase3.zip | 23 | 3176088c02041ecdc556977b7a42fcf3e0f2b231f04a4210536ad7cddb2a1e0f |
| Ziv_summary.zip | 4 | acb10b95881d1e4fe79dc601f6216a040bd023c0ae60a40c65af99ef64c28b44 |

## Reproduction

From the repository root with David’s local exports, Python, Pillow and Git, run `python -B docs/david/phase_5/verify.py`. It reads local artifacts only. The live Neon check, official source check and document inspection were separate. The 2025 verifier independently confirmed 364 hashes, 14,943 section rows and 150 exclusions. Rerunning the existing EDA in a temporary output folder reproduced all 11 CSVs and all six PNGs pixel for pixel. Both 30 × 30 co-occurrence matrices were also recomputed from the private inputs. Future work is limited to feedback, the permissions cutoff and the final merged report check within David’s scope.
