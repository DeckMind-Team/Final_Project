# Three Maliss restrictions | read-only reconciliation, 15 December 2026

Comparing the 19 November shared TCG snapshot (253 rows) to the latest reconstructed interval starting 11 November (256 rows) returned three missing entries and no differing statuses for shared keys. A full outer join in Neon reproduced the local export comparison. The dates on the two snapshots differ. The evidence below checks applicability to the shared snapshot.

| Passcode | Card | Cap across all sections | Observed in 100 decks |
| --- | --- | ---: | ---: |
| 32061192 | Maliss &lt;P&gt; Dormouse | 1 | One copy |
| 69272449 | Maliss &lt;P&gt; White Rabbit | 1 | One copy |
| 95454996 | Maliss &lt;Q&gt; White Binder | 0 | Absent |

Both copies occurred in the same Columbus list. No selected deck violates these three limits. In the project legality view, a missing restriction falls back to three copies. Other decks could therefore pass incorrectly if checked against the shared list. The cause of the omission is unconfirmed.

The [official September list](https://www.yugioh-card.com/en/limited/list_2026-09-21/) and [official October list](https://www.yugioh-card.com/en/limited/list_2026-10-19/) support these statuses. The October notice delays a different card's change to 11 November. For the earlier events the [May archive at Yugipedia](https://yugipedia.com/wiki/May_2026_Lists_%28TCG%29) provides secondary evidence. All three match the private database for the dates used. See [event-level checks](restrictions.csv).

No shared data was changed. A future correction requires David's approval and should target the intended snapshot after rechecking its version. The private schema uses event-specific keys. Its v_deck_legality checks combined copy limits and section sizes and types. Release dates are verified separately.

Read-only query for the current single-snapshot shared layout

```sql
SELECT coalesce(p.card_id,r.card_id) AS card_id,
       p.status::text AS shared, r.status AS reconstructed
FROM public.banlist_entries p
FULL JOIN (SELECT card_id,status FROM david_plan_b_20261215.banlist_entries
           WHERE banlist_id = DATE '2026-11-11') r USING(card_id)
WHERE p.status::text IS DISTINCT FROM r.status;
```
