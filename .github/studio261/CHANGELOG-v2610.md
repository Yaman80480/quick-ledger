# YAMAN Quick Ledger v2.61.0 — One-Tap Customer & Supplier Khata

## Quick-first features
- Compact Receive Due action on customer cards, Pay Due action on supplier cards.
- Direct Ledger button always visible alongside due action.
- Optional note/date hidden in compact sheet; default date is today.
- Full Due amount prefilled; changing the amount previews remaining due.
- Payment account selection uses existing active accounts and user's preferred default.
- Supplier credit (negative due) uses existing Receive Credit form, not Pay Due.
- Advanced/split button opens existing full customer receive / supplier payment form.
- One-tap Save delegates to **the existing audited forms**, preserving the same calculations, atomic transaction saves, duplicate detection, Undo and cloud sync.
- No new accounting engine, storage key, cloud schema, repair status, IMEI or warranty requirements.

## Guardrails
- Cannot pay or receive zero/negative due as debt settlement.
- Cannot pay more than current positive due; validation repeats immediately before submitting.
- Permission and active payment account are validated.
- No automatic fix of customer or supplier balances.
- Confirm success only after the original audited save handler commits.

## Testing scope
- Unit tests for positive/negative/zero dues, overpayments, amounts and account validation.
- Existing ledger / supplier regression, independent accounting audit test and Android JS syntax checks.
- Actual phone, old Android WebView and two-device sync must still be verified separately.