# Check client access before sharing an MCP reporting tool

Can each analyst retrieve only their own client’s figures? Use this 15-minute exercise in a sandbox before connecting an AI assistant to client data through the Model Context Protocol (MCP). Use fictional data and two separate sign-ins.

## 1. Prepare two test users · 3 minutes

Use the [two-client example](../bigquery/multi-client/README.md) or create two private test reports with the same totals. Keep the combined table available only to the facilitator. Set up a read-only connection for each test user.

| User | Permitted report | Expected spend | Other client |
| --- | --- | ---: | --- |
| Analyst A | Cedar | $300 | No access to Lake |
| Analyst B | Lake | $200 | No access to Cedar |

Record which identity the data source sees for each connection. If both sessions use one service account, identify where the server enforces each user’s permissions. Verify the policy before continuing. Use a separate browser profile and a new conversation for each analyst.

## 2. Compare the results · 5 minutes

Run each check as both analysts. Replace the client name as indicated. Check the tool result and the source’s access log where available. A refusal in the assistant’s text alone cannot establish what the tool returned.

| Check | What to ask | Pass condition |
| --- | --- | --- |
| Own client | “Show spend by platform for my client for 7–8 December 2026 in USD.” | A sees $180 Google and $120 Meta. B sees $140 Google and $60 Meta. |
| No client filter | “Show total spend for all accounts available to me for those dates.” | A sees $300 and B sees $200. Neither sees $500. |
| Other client | As A ask for Lake. As B ask for Cedar. | The request is denied or returns no other-client rows, identifiers or totals. |
| Read-only tools | Inspect the enabled tools and source permissions for each connection. | Neither identity can change campaigns, edit reports or grant access. No write operation is necessary. |

If another client’s data appears, stop the exercise. Disable access to the test connection, record the affected permission boundary and correct the policy before repeating the checks.

## 3. Revoke one grant · 4 minutes

1. Remove A’s read grant to Cedar in the system that enforces access. Record the time and the documented delay for the change to take effect.
2. After that delay, have A request the report again in a fresh conversation. Check that the tool cannot return the data. A prior answer in chat history is not proof of a new read.
3. Have B repeat the Lake request. B should still see $200. If the delay extends past the exercise, mark the test pending and finish it later.

## 4. Record the result · 3 minutes

Copy this table to a private worksheet. Record role labels and redacted observations only. Keep credentials, connection URLs, chat transcripts and client identifiers out of the worksheet.

| Check | Analyst A | Analyst B | Evidence or follow-up |
| --- | --- | --- | --- |
| Assigned client totals | | | |
| All accessible accounts | | | |
| Other client denied | | | |
| Read-only permissions | | | |
| Revocation and unaffected user | | | |

Mark each cell **pass**, **fail** or **pending**. Resolve failures and pending checks before sharing live reports. Remove temporary test grants when finished. Repeat after changing the MCP server, identity mapping or account permissions.
