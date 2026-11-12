# YAMAN Quick Ledger v2.58.0 — Ultra Quick Entry
- Same REPAIR transaction, cash impact, profit calculation, cloud sync and 3-second safe Undo as v2.57.0.
- Fast mode: completed service label, received amount (fully paid), manual cost, default payment account. Date auto-filled; customer, IMEI, warranty are never required.
- Defaults: amount received = total, customer = walk-in. Credit, split payment, inventory usage, advance, and other costs remain available in Advanced.
- Preset service buttons and Repeat Last (prefill only, never auto-save).
- No localStorage key or database migration, no cloud/table writes by patching, original Android package.
- Safety: force fully paid in fast mode, block invalid amounts, preserve transaction audit / duplicate-tap protection, show edits and customer-linked flows in Advanced mode.
- Roll out only after verified backup, local device test and owner/manager sync checks.