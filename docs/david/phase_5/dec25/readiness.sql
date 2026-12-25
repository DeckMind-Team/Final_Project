-- Aggregate readiness checks only. Execute the two SELECTs separately.
BEGIN READ ONLY;
WITH per_deck AS (
    SELECT d.deck_id, count(DISTINCT d.card_id) FILTER (WHERE d.section='main') AS main_ids,
           count(*) FILTER (WHERE c.card_id IS NULL OR c.is_placeholder) AS missing,
           bool_and(d.role = 'train_candidate') AS expected_role,
           count(*) AS rows, sum(d.quantity) AS copies
    FROM public.ycs_2025_train_candidates d
    LEFT JOIN public.cards c USING (card_id)
    GROUP BY d.deck_id
)
SELECT count(*) AS decks, sum(rows) AS memberships, sum(copies) AS copies,
       sum(missing) AS unmapped, count(*) FILTER (WHERE main_ids < 10) AS below_minimum,
       bool_and(expected_role) AS roles_ok
FROM per_deck;

WITH per_deck AS (
    SELECT d.deck_id, count(DISTINCT d.card_id) FILTER (WHERE d.section='main') AS main_ids,
           count(*) FILTER (WHERE c.card_id IS NULL OR c.is_placeholder) AS missing,
           bool_and(d.role = 'test_only') AS expected_role,
           count(*) AS rows, sum(d.quantity) AS copies
    FROM public.ycs_2026_test_only d
    LEFT JOIN public.cards c USING (card_id)
    GROUP BY d.deck_id
)
SELECT count(*) AS decks, sum(rows) AS memberships, sum(copies) AS copies,
       sum(missing) AS unmapped, count(*) FILTER (WHERE main_ids < 10) AS below_minimum,
       bool_and(expected_role) AS roles_ok
FROM per_deck;
ROLLBACK;
