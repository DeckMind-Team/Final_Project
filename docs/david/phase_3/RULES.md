# Three Maliss restrictions resolved on 25 December 2026

After the [team correction](https://github.com/DeckMind-Team/Final_Project/commit/12461eb), David compared shared banlist 1 against the private interval effective 11 November. Both contained 256 entries. A full outer join found zero missing IDs, status differences or copy-limit differences. The caps below now match in both snapshots. No sample membership changed. This check covers one shared snapshot and does not establish historical legality for every event.

## Original finding on 15 December 2026

Comparing the 19 November shared TCG snapshot (253 rows) to the latest reconstructed interval starting 11 November (256 rows) returned three missing entries and no differing statuses for shared keys. A full outer join in Neon reproduced the local export comparison. The dates on the two snapshots differ. The evidence below checks applicability to the shared snapshot.

| Passcode | Card | Cap across all sections | Observed in 100 decks |
| --- | --- | ---: | ---: |
| 32061192 | Maliss &lt;P&gt; Dormouse | 1 | One copy |
| 69272449 | Maliss &lt;P&gt; White Rabbit | 1 | One copy |
| 95454996 | Maliss &lt;Q&gt; White Binder | 0 | Absent |

Both copies occurred in the same Columbus list. No selected deck violates these three limits. In the project legality view, a missing restriction falls back to three copies. Other decks could therefore pass incorrectly if checked against the shared list. The cause of the omission is unconfirmed.

The [official September list](https://www.yugioh-card.com/en/limited/list_2026-09-21/) and [official October list](https://www.yugioh-card.com/en/limited/list_2026-10-19/) support these statuses. The October notice delays a different card's change to 11 November. For the earlier events the [May archive at Yugipedia](https://yugipedia.com/wiki/May_2026_Lists_%28TCG%29) provides secondary evidence. All three match the private database for the dates used. See [event-level checks](restrictions.csv).

The original investigation and the 25 December verification were read-only. The private schema uses event-specific keys. Its v_deck_legality checks combined copy limits and section sizes and types. Release dates are verified separately.

## Reproduce the comparison

```sql
WITH p AS (
    SELECT card_id, status::text AS status, max_copies
    FROM public.banlist_entries WHERE banlist_id = 1
), r AS (
    SELECT card_id, status, max_copies
    FROM david_plan_b_20261215.banlist_entries WHERE banlist_id = DATE '2026-11-11'
)
SELECT count(p.card_id) AS shared, count(r.card_id) AS reconstructed,
       count(*) FILTER (WHERE p.card_id IS NULL OR r.card_id IS NULL
                         OR p.status IS DISTINCT FROM r.status
                         OR p.max_copies IS DISTINCT FROM r.max_copies) AS differences
FROM p FULL JOIN r USING (card_id);
```
