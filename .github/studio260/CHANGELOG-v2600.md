# YAMAN Quick Ledger v2.60.0 — Accounting Accuracy Audit

- Added read-only Accounting Accuracy Audit in Settings > Data Health.
- Month / today / all-time summaries for sales, booked profit, expenses, customer collections, supplier payments, cash movements and stock purchases.
- Independent history replay of active account impacts compared with the app ledger engine.
- Flags orphan account impacts, invalid amounts, non-zero-sum transfers, duplicate IDs, suspicious revenue classifications and profit calculation differences.
- Reversal-aware accounting: original plus reversal affects cash history; reversed earnings do not double-count in P&L.
- Redacted local CSV of review flags; no automatic financial correction, cloud write, sync cursor change, schema migration or deletion.
- Existing storage keys, native package and Android 10 legacy WebView compatibility retained.
- Current counts and test results are validated by CI; physical cash and device-to-device data remain separately verifiable.