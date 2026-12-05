BEGIN;
SET LOCAL search_path=rentgo,public;
ALTER TABLE ledger DROP CONSTRAINT ledger_kind_check;
ALTER TABLE ledger ADD CONSTRAINT ledger_kind_check CHECK(kind IN ('received','refunded','late_charge','damage_charge','fee_received','price_credit'));
CREATE OR REPLACE VIEW rental_balance AS
SELECT b.id,b.total+coalesce(sum((CASE WHEN l.reverses IS NULL THEN 1 ELSE -1 END)*l.amount*
(CASE WHEN l.kind IN ('received','price_credit') THEN -1 WHEN l.kind='fee_received' THEN 0 ELSE 1 END)),0) AS net_due
FROM booking b LEFT JOIN ledger l ON l.booking_id=b.id
WHERE b.status IN ('ST-01','ST-02','ST-03','ST-04') GROUP BY b.id;
COMMIT;