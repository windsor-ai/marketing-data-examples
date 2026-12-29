# Google Ads and Meta Ads in one Looker Studio report

Build a two-row report from three fictional ad accounts. It uses six campaign-day rows in US dollars. You can check the numbers without connecting an ad account.

## Reproduce the report

1. Import [campaigns.csv](campaigns.csv) into a blank Google Sheet. Use the first row as headers. Set the date column to Date and leave account and campaign IDs as dimensions.
2. In [Looker Studio](https://lookerstudio.google.com/), create a report, add the Google Sheets connector and select that tab. Check that spend, purchases and purchase_value are numeric and date is a Date. Use a fixed range from 7 through 8 December 2026.
3. Insert a table with platform as the dimension. Add spend, purchases and purchase_value using Sum. Turn off the summary row. Add the following two calculated fields and display two decimals. Format CPA in USD and ROAS as a number.
4. Sort by platform ascending. Compare with [expected.csv](expected.csv). Add account_id as a filter and check that G02 alone has $150 spend and three purchases. Filtering G02 to 8 December should leave CPA blank.

**Cost per purchase**

```text
CASE WHEN SUM(purchases) > 0 THEN SUM(spend) / SUM(purchases) END
```

**Purchase ROAS**

```text
CASE WHEN SUM(spend) > 0 THEN SUM(purchase_value) / SUM(spend) END
```

| Platform | Spend | Purchases | Purchase value | CPA | ROAS |
|---|---:|---:|---:|---:|---:|
| Google Ads | $350 | 9 | $1,020 | $38.89 | 2.91× |
| Meta Ads | $300 | 6 | $900 | $50.00 | 3.00× |

Run `python3 verify.py` from this folder to check the CSV against the expected result. The script runs locally using the standard library. The fixture tests a zero-purchase day. Its $60 spend still belongs in Google's CPA numerator.

## Replace the fixture with Windsor.ai data

Use [Google Ads](https://windsor.ai/documentation/connectors/google-ads/) and [Meta Ads](https://windsor.ai/documentation/connectors/facebook-ads/) with authorized reporting access. In Windsor.ai select the intended accounts. In Preview and Destination verify one day by account before exporting. Use one reporting currency and comparable reporting days. A free account can have limits on combining sources. [Check current plan limits](https://windsor.ai/pricing/).

For a direct setup use the [Windsor.ai Looker Studio connector](https://windsor.ai/documentation/destinations/looker-studio/). For the exact combined table above, export each source to a separate private [Sheets tab](https://windsor.ai/documentation/destinations/google-sheets/) and map the fields below. Append the standardized rows vertically to one reporting tab. Joining on date alone would multiply spend.

| Fixture | Google Ads | Meta Ads |
|---|---|---|
| date, account_id, campaign_id, campaign, spend | Same field IDs | Same field IDs |
| platform | Google Ads | Meta Ads |
| purchases | conversions, only when these count purchases alone | actions_purchase |
| purchase_value | conversion_value for the same purchases | action_values_purchase |
| currency | Check account currency | Check account currency |

Confirm the attribution window and event definition in each native export. Two platforms can claim the same order. Keep purchase counts separate. Compare each account and day with its native report, including any filters, before sharing. Only synthetic files belong in this repository. Keep authenticated connector URLs, access tokens and client exports private.

## More reporting examples

- [Build a multi-client report in BigQuery](bigquery/multi-client/README.md). Map accounts to clients and verify spend with a self-contained SQL example.
- [Check client access in an MCP reporting tool](mcp/README.md). Use two test users to verify client isolation, read-only access and revocation.
