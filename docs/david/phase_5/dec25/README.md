# Tournament data cards | 25 December 2026

The interim experiment used **206 undated HF community decks** from 245 imports. The 22 December run predates the shared tournament copies. None of the counts below extends that experiment. Count each deck once, regardless of its copies in other schemas.

| Cohort and evidence | Dates | Events | Decks | Section rows | Copies | Intended use |
|---|---|---:|---:|---:|---:|---|
| [2025 YCS](../../ycs_2025/DATA_CARD.md) | 1 Feb–29 Nov 2025 | 16 | 364 | 14,943 | 25,975 | Candidates only. 68 composition matches, 53 supported finishes |
| [Frozen 2026](../../phases_1_2/DATA_CARD.md) | 23 May–7 Nov 2026 | 4 | 100 | 4,281 | 7,225 | Test only. All compositions matched, no individual finish certified in the export |
| [Other 2026 candidates](../CARD_AUDIT_2026.md) | 3 Jan–12 Dec 2026 | 396 reported event/date pairs | 717 | 31,885 | 52,794 | Internal research. 21 compared to official lists, 16 matches, seven supported finishes |

**Storage update.** The dated source cards document the original selection. The team retained the SQLite and private Neon sources. On 25 December David also copied the first two cohorts into separate tables in the public schema before external approval. Both tournament sources remain `pending_review`. Schema visibility does not establish permission to train, evaluate or distribute. No change to the 245 core decks or empty core tournaments table was needed. The 717 and the separate 105-card index remain private. Those 105 IDs have no deck memberships in the 717.

**Quality limits.** The pinned [HF snapshot](https://huggingface.co/datasets/feregrino/yugioh-decks/tree/fec4b99af4353978c2efd5320c9c52c3c75f479b) supplies the underlying tournament claims. The screens use project release dates, canonical IDs, structure and provisional [historical rules](../../phase_3/RULES.md). The 717 include 615 regional qualifiers. Similarity exclusions, event selection and successful finishes all affect representation. Do not combine the two 2026 cohorts into one test set. Keep the nine reserves outside both.

## Deliverables

- [ERD and field dictionary](SCHEMA.md) · [Reut preparation note](HANDOFF.md) · [Aggregate checks](readiness.sql)
- [Bias and exploratory results](ANALYSIS.md) · [Report review](REVIEW.md)
- From the repo root, run `python -B docs/david/phase_5/dec25/schema_check.py` with an authorized DATABASE_URL and psycopg. It uses a read-only snapshot, checks the two SQL results and compares schema metadata with the saved files. The offline [analysis](analysis.py) uses existing local exports. No connection strings or individual observations are included here.
