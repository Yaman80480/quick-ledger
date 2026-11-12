# YAMAN Quick Ledger v2.56.1 — Recovery + Durable Quick Entry

Android: `com.yamangsm.qledger.app`, versionCode `25601`, Android 6+ (minSdk 23); Android 10 legacy bundle.

Preserves v2.56.0 read-only recovery drill. Adds commit-gated cloud sync and repair stock safeguards: negative or invalid quantities, duplicate parts, insufficient stock or invalid payment inputs block saving; keyboard focus is retained while typing. Local persistence succeeds before success toast or cloud sync.

No ledger balances, schema, storage keys, cloud server records or signing keys changed.

Test: `npm test` — existing ledger + supplier workflow, recovery drill, and strict entry validation tests. Compile source using Android Studio or the GitHub workflow; never commit release keystore. Verify backup before upgrading.