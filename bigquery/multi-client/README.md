# Report Google Ads and Meta Ads spend for two clients

Which client owns account 101? On Google Ads it belongs to Cedar. On Meta Ads it belongs to Lake. Joining on the account number alone would put both clients’ spend in both reports.

Run the query to see how to assign each account using **platform and account ID together**. The eight fictional rows cover 7–8 December 2026 in USD. The example uses a fixed owner per account for both days.

## Try it

1. Open a new query in the [BigQuery console](https://console.cloud.google.com/bigquery). Copy all of [report.sql](report.sql) into the editor and run it as GoogleSQL. The query contains its own sample data and writes no tables.
2. Compare the output with [expected.csv](expected.csv). An empty CPA cell represents SQL `NULL`.
3. Change the mapping for Meta Ads account 303 to 404 and run again. The query returns no rows because one account has no owner. Undo the change before trying the next check.

| Client | Platform | Spend (USD) | Purchases | Cost per purchase (USD) |
| --- | --- | ---: | ---: | ---: |
| Cedar | Google Ads | 180.00 | 4 | 45.00 |
| Cedar | Meta Ads | 120.00 | 3 | 40.00 |
| Lake | Google Ads | 140.00 | 4 | 35.00 |
| Lake | Meta Ads | 60.00 | 0 | — |

**Reconcile the totals.** Cedar spent $300 and Lake spent $200. The same $500 appears as $320 on Google Ads and $180 on Meta Ads. Cedar’s second Google Ads day spent $60 without a purchase. Keeping that day gives $180 / 4 = $45 per purchase. Dropping it would give $30. Lake has no Meta purchases on either day, so its CPA is undefined.

**Check locally.** From this folder, run `python3 verify.py`. The standard-library check runs the same statement in SQLite, compares all four rows with the CSV and tests missing owners, duplicate mappings, duplicate days and a missing purchase count. This checks the arithmetic and joins without a cloud account.

## Use scheduled Windsor.ai exports

Follow the [Google Ads and Meta Ads export guide](https://windsor.ai/documentation/use-cases/scheduled-ad-export-bigquery/) to create a [BigQuery destination](https://windsor.ai/documentation/destinations/google-bigquery/) task for each platform. Use a separate table per task. Check the latest successful run and the dates available in both tables before combining them.

Replace the three input sections at the start of the query.

| Input | What to provide |
| --- | --- |
| `account_map` | A private mapping with one owner per platform and account ID. Use text IDs on both sides. If ownership changes, use effective dates and verify exactly one match per account and day. |
| `google_daily` | Group by date and account ID. Sum spend and use `conversions` only if the selected conversion actions count purchases alone. |
| `meta_daily` | Group by date and account ID. Sum spend and use `actions_purchase` for the chosen purchase definition. |

In each daily input, name the date `report_day`, preserve `account_id`, convert the daily USD spend to `spend_cents` with `CAST(ROUND(SUM(spend) * 100) AS INT64)`, and name the purchase total `purchases`. Align reporting dates, time zones and currencies first. Check for missing days separately. A missing row is different from a row with zero purchases.

The query withholds the entire report if it detects a duplicate mapping, an unmapped account, a duplicate account-day or a missing daily metric. To investigate, replace the final SELECT with `SELECT * FROM invalid_mapping`, `SELECT * FROM invalid_day` or `SELECT * FROM assigned WHERE client_id IS NULL`. Check both ad tables against the source totals before distributing a report. Keep purchases separate by platform because both platforms may claim the same order.

## Share one client’s results

The query returns both clients for an internal analyst. Keep the combined view and account map private. Share only a client-specific output with permissions enforced in the warehouse. Test it as a restricted reader using the [access checklist](../../mcp/README.md). A dashboard filter alone does not restrict warehouse access.
