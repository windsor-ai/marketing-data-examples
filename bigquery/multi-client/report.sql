-- GoogleSQL for BigQuery. Run the entire statement. All figures are fictional.
-- The two sources deliberately reuse account 101 for different clients.
WITH
  account_map AS (
    SELECT 'Google Ads' AS platform, '101' AS account_id, 'Cedar' AS client_id
    UNION ALL SELECT 'Google Ads', '202', 'Lake'
    UNION ALL SELECT 'Meta Ads', '101', 'Lake'
    UNION ALL SELECT 'Meta Ads', '303', 'Cedar'
  ),
  google_daily AS (
    SELECT '2026-12-07' AS report_day, '101' AS account_id, 12000 AS spend_cents, 4 AS purchases
    UNION ALL SELECT '2026-12-08', '101', 6000, 0
    UNION ALL SELECT '2026-12-07', '202', 9000, 3
    UNION ALL SELECT '2026-12-08', '202', 5000, 1
  ),
  meta_daily AS (
    SELECT '2026-12-07' AS report_day, '101' AS account_id, 4000 AS spend_cents, 0 AS purchases
    UNION ALL SELECT '2026-12-08', '101', 2000, 0
    UNION ALL SELECT '2026-12-07', '303', 5000, 2
    UNION ALL SELECT '2026-12-08', '303', 7000, 1
  ),
  daily AS (
    SELECT 'Google Ads' AS platform, report_day, account_id, spend_cents, purchases FROM google_daily
    UNION ALL
    SELECT 'Meta Ads', report_day, account_id, spend_cents, purchases FROM meta_daily
  ),
  -- An account must have one owner. A duplicate mapping would multiply spend.
  invalid_mapping AS (
    SELECT platform, account_id
    FROM account_map
    GROUP BY platform, account_id
    HAVING COUNT(*) <> 1 OR COUNT(client_id) <> 1
  ),
  invalid_day AS (
    SELECT platform, account_id, report_day
    FROM daily
    GROUP BY platform, account_id, report_day
    HAVING COUNT(*) <> 1 OR COUNT(spend_cents) <> 1 OR COUNT(purchases) <> 1
       OR report_day IS NULL
  ),
  assigned AS (
    SELECT m.client_id, d.platform, d.report_day, d.spend_cents, d.purchases
    FROM daily AS d
    LEFT JOIN account_map AS m
      ON d.platform = m.platform AND d.account_id = m.account_id
  )
SELECT
  client_id,
  platform,
  SUM(spend_cents) / 100.0 AS spend_usd,
  SUM(purchases) AS purchases,
  ROUND(SUM(spend_cents) / 100.0 / NULLIF(SUM(purchases), 0), 2) AS cpa_usd
FROM assigned
WHERE NOT EXISTS (SELECT 1 FROM invalid_mapping)
  AND NOT EXISTS (SELECT 1 FROM invalid_day)
  AND NOT EXISTS (SELECT 1 FROM assigned WHERE client_id IS NULL)
GROUP BY client_id, platform
ORDER BY client_id, platform;
