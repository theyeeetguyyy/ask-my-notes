# SQL joins

## The four I use

- `INNER JOIN` keeps only rows that match on both sides.
- `LEFT JOIN` keeps every row from the left table, filling NULL where the
  right side has nothing. Good for "customers with no orders".
- `RIGHT JOIN` is the mirror image, I almost never use it, I swap the tables.
- `FULL OUTER JOIN` keeps everything from both sides (not in MySQL).

## Gotchas

A `WHERE` on a column of the right table turns a left join back into an inner
join, because NULL fails the comparison. Put the condition in the `ON` clause
instead.

```sql
SELECT c.name, COUNT(o.id)
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
GROUP BY c.name;
```

Joining on a non-unique column multiplies rows. Count with `COUNT(DISTINCT ...)`
when in doubt.
