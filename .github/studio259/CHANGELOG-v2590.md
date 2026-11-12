# YAMAN Quick Ledger v2.59.0 — Daily Digital Register

**Purpose:** A quick daily business record after completed work. No mandatory IMEI, warranty, receiving, delivery tracking or technician job status.

## What changed
- History opens as a Daily Register with Today, Yesterday, 7 Days, This Month, All History and Select Date filters.
- Date-scoped search and transaction kind filters with compact action rows.
- Read-only billed work/sales, work receipts, work costs and booked-profit totals, plus separate business expense, old dues received and supplier due paid amounts.
- Reversed originals and reversal transactions are excluded from totals, but remain visible with existing audit actions.
- Quick Work shortcut in the register reuses the original v2.58.0 audited save endpoint.
- All history, edit, audit, safe reverse, trash and undo continue through existing ledger logic.
- No database schema, localStorage key, cloud API, transaction computation or financial persistence changes.

**Accounting note:** Booked work profit is not total net business profit. Old dues received are not counted as fresh revenue. Work/sale received may be less than billed if credit is outstanding.

## Compatibility and safety
- Package ID: `com.yamangsm.qledger.app` unchanged.
- Version Code: `25900`; Version Name `2.59.0`.
- Legacy Android 10 WebView bundle regenerated.
- Full-install and multi-device tests on user devices still needed.

## Automated testing
- Daily Digital Register: 37 targeted pure/calculation/source checks.
- Ledger/supplier regression: 26 existing checks.
- Non-debug APK release verified with original release signing certificate (when final release is signed).