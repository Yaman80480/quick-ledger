# YAMAN Quick Ledger v2.55.0 — Backup & Multi-Device Safety

Android Studio package: `com.yamangsm.qledger.app` · minSdk 23 · versionCode 25500.

This archive is the **Android Studio source project**, without signing credentials.
For current source tests: `npm ci && npm run build:legacy && npm test`.
Historical version-specific regression files remain under `tests/` for auditing their associated releases, but are not part of the current-version test runner.

## v2.55.0 changes

- **Read-only verification of an existing JSON backup**: checks envelope, SHA-256 (or legacy hash), file structure, total and per-collection counts. Does not import or modify records. A verified historical file is not automatically treated as a current backup.
- **Backup freshness notes**: exports verified at file read-back, and warns when a newer edit or age makes a new export advisable.
- **Multi-device diagnostics**: each device may report last-known counts of active transactions, customers, suppliers and inventory. The UI compares last-reported counts; it does **not** claim row-level equality.
- **Bounded local sync failure history**: keeps up to 12 redacted local error messages for troubleshooting. Later successful sync is indicated; no logs are uploaded as financial records.
- **No ledger migrations or automatic deletes**. Existing keys, package ID, financial calculations and cloud record reconciliation logic remain unchanged.

## Safe validation sequence

1. Export a **verified** JSON backup using Backup & Security. Copy it to a second location.
2. Use **Choose JSON to Verify** to check the downloaded backup independently. This never restores data.
3. Run Sync Now on each device and inspect Connected Devices. The counts should be compared after both devices finish syncing.
4. Review Sync error history if a device shows an error. No error entries does not guarantee all devices are synchronized.

## Signing

Use the **original owner-controlled release keystore** to sign the release APK, not a newly generated debug key. Never commit keystore or signing passwords to GitHub or attach them to a public release.