# Data review for Ziv, 19 December 2026

## §5 and Appendix A

The [architecture](../../reports/interim/sections/05_architecture_ziv.md) and [Figure A1](../../reports/interim/sections/appendices_ziv.md) describe the shared application. The following clarifications keep the figure aligned with [§4](../../reports/interim/sections/04_data_david.md).

| Check | Finding and proposed clarification |
| --- | --- |
| Source and import | [Loaders](../../../etl/loaders/) preserve import runs, raw payloads and quality issues. PostgreSQL stores these as well as the core tables. RAW and QUALITY are audit records in the database. Separate scheduled ingestion is not shown in the implementation. |
| Source labels | The YGOPRODeck catalogue has already been used. Distinguish existing catalogue data from planned direct API ingestion. Published YCS lists were used for private checks. An automated shared tournament feed is still pending. |
| Join and export | [export_decks.py](../../../etl/loaders/export_decks.py) reads decks.event_date and joins tournaments via tournament_id. The event table uses start_date. The export includes legality flags and covers community and tournament origins. The [reader](../../../ml/preprocessing/decks.py) applies its legal-only option and Main section selection. The shared tournament table contained zero events on 19 Dec. |
| Private data | The separate Neon schema contains 100 test decks. The separate SQLite collection has 364. Neither is part of the shared export → training → serving path. Show any private EDA path separately. |
| Serving | [Legality service](../../../backend/app/services/legality_service.py) selects the latest stored format list and defaults an absent card to three copies. A date-specific historical lookup is a separate operation. Do not promise event legality in the current UI. Distinguish the optional Item2Vec file and fallback from experimental hybrid scores. |
| Logging | §5.3 correctly separates proposed accounts and run persistence from the prototype. Figure A1 still lists MLflow as unbuilt. [Compose](../../../docker-compose.yml) defines the service. A configured service alone is not evidence of tracked training runs. |

## Appendices B, C and E

- B points to [database.md](../database.md). Seven shared tables and 82 fields checked. Inline the diagram and dictionary during assembly. Keep the separate 64-field private appendix out of the shared schema description.
- C1–C6 all resolve. Use [the six figures](../phase_3/FINDINGS.md) once and renumber references during assembly. The standalone report has a different order. C1 corresponds to standalone Figure 2, C2 to 3, C3 to 1 and C4–C6 to 4–6. Map by file, since the independent §4 draft also contains earlier charts. The heatmaps show the percentage of decks containing both cards, including single-card prevalence on the diagonal.
- E has [David’s proposed disclosure](APPENDIX_E.md). Retain separate attributions. No shared appendix has been edited.

## §8 and §9

[§8](../../reports/interim/sections/08_engineering_ziv.md) still describes mandatory peer approval and missing administrator access. Match the current [workflow](../../../CONTRIBUTING.md) and organization roles. Describe DVC as configured until versioned artifacts are evidenced. Exclude private exports before broad data operations. See [privacy review](REVIEW.md#private-storage).

For §9, record Plan B as active. The interim grouped experiment uses the undated HF community sample. No tournament upload is required for that experiment. The 20 December permission cutoff determines the interim record. Silence does not grant permission. The private 2025 audit established 68 composition matches, including 53 with supported finishes. Revisit dated evaluation only with adequate evidence and permission.

Both existing ZIPs passed integrity checks. They predate the 19 December review. Use current report files for the decision and disclosure. No files have been sent.
