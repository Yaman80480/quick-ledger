# YAMAN Quick Ledger v2.61.0 — One-Tap Customer & Supplier Khata

## Purpose
Everyday business entries should remain quick. This is a UI-only enhancement to existing audited customer/supplier ledgers. No mandatory IMEI, warranty, receiving-status or service-job workflow added.

## Improvements
- **Context-aware shortcuts:** Customer with due → Receive; otherwise Ledger. Supplier with due → Pay; supplier credit → Receive; cleared supplier → Ledger.
- **Full Due / Full Credit buttons:** Prefill exact current positive balance in an existing validated payment/receipt form. They never submit, save, or sync automatically. Partial payments remain supported.
- **Search within individual customer and supplier ledgers:** Filter visible historical rows by work/item, date, notes and amounts while retaining existing Edit/Audit/Reverse and PDF buttons.
- **Compact list counters:** Show number of matched accounts and matched historical entries to make filters understandable.
- **Supplier credit modal safety:** Close supplier ledger before opening supplier receipt modal to avoid stacked dialogs on older WebViews.

## Preservation and constraints
- Same package `com.yamangsm.qledger.app` and original release keystore.
- App version `2.61.0`, Android versionCode `26100`.
- No ledger schema, storage-key, Supabase database, transaction calculation, `saveState()`, or `syncNow()` changes.
- Existing finance permissions, manual Save, split payments, adjustments, audit trail, reversal and backups remain in use.

## Verification
- New 41 pure-helper + UI source checks.
- Existing 26 supplier/ledger regression assertions.
- Android 10 legacy JavaScript bundle regenerated in release workflow.
- Real-device flows and Owner/Manager cloud reconciliation must still be tested on installed devices.

## Safe installation and test
Back up and verify current data, install over the original release-signed app without uninstalling or clearing data, test a customer receipt and a supplier payment using small controlled amounts, verify transaction history, then test credit supplier Receive (if one exists). Never test by manufacturing financial transactions in the production ledger.