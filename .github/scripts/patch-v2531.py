#!/usr/bin/env python3
"""UI-only YAMAN Quick Ledger 2.53.1 patch on the 2.53.0 source tree.
No transaction data, local storage keys, cloud schemas, or signing material changed.
"""
from pathlib import Path
import sys

root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
assets=root/'app/src/main/assets'
source=Path(__file__).resolve().parent.parent/'studio2531'

def replace_once(path, before, after):
    txt=path.read_text()
    if txt.count(before)!=1:raise RuntimeError('%s: expected one exact match, found %d'%(str(path),txt.count(before)))
    path.write_text(txt.replace(before,after))

p=assets/'index.html'
replace_once(p, '''        <button id="ledgerReturnBtn" class="secondary-btn" type="button">Return / Exchange</button>
        <button id="ledgerReceiveBtn" class="secondary-btn" type="button">Receive from Supplier</button>
        <button id="ledgerAdjustBtn" class="secondary-btn" type="button">Adjust Balance</button>
        <button id="supplierDownloadPdfBtn" class="secondary-btn" type="button">Download PDF</button>
        <button id="supplierSharePdfBtn" class="secondary-btn" type="button">Share PDF</button>
        <button id="supplierWhatsAppPdfBtn" class="secondary-btn" type="button">WhatsApp PDF</button>
        <button id="ledgerEditBtn" class="secondary-btn" type="button">Edit</button>
      </div>''','''      </div>
      <details class="ql-ledger-secondary-actions">
        <summary>Other supplier actions</summary>
        <div class="ql-ledger-secondary-grid">
        <button id="ledgerReturnBtn" class="secondary-btn" type="button">Return / Exchange</button>
        <button id="ledgerReceiveBtn" class="secondary-btn" type="button">Receive from Supplier</button>
        <button id="ledgerAdjustBtn" class="secondary-btn" type="button">Adjust Balance</button>
        <button id="supplierDownloadPdfBtn" class="secondary-btn" type="button">Download PDF</button>
        <button id="supplierSharePdfBtn" class="secondary-btn" type="button">Share PDF</button>
        <button id="supplierWhatsAppPdfBtn" class="secondary-btn" type="button">WhatsApp PDF</button>
        <button id="ledgerEditBtn" class="secondary-btn" type="button">Edit Supplier</button>
        </div>
      </details>''')
replace_once(p,'  <link rel="stylesheet" href="studio-253.css?v=2.53.0" />',
 '  <link rel="stylesheet" href="studio-253.css?v=2.53.1" />\n  <link rel="stylesheet" href="studio-2531.css?v=2.53.1" />')
replace_once(p,'<div id="txSheetActions" class="tx-sheet-actions"></div><button type="button" id="txSheetCancel"',
 '<div id="txSheetActions" class="tx-sheet-actions"></div><p class="ql-tx-action-note">Reverse or Trash can change ledger history. Review Audit first.</p><button type="button" id="txSheetCancel"')
p.write_text(p.read_text().replace('STUDIO PRO v2.53.0','STUDIO v2.53.1'))
(assets/'studio-2531.css').write_bytes((source/'studio-2531.css').read_bytes())
for rel in ['app/src/main/assets/index.html','app/src/main/assets/manifest.webmanifest','app/src/main/assets/service-worker.js','app/src/main/assets/compat-loader.js','app/src/main/java/com/yamangsm/qledger/app/MainActivity.java','app/build.gradle.kts','package.json']:
    target=root/rel
    if target.exists():
        t=target.read_text().replace('2.53.0','2.53.1').replace('2-53-0','2-53-1')
        if rel.endswith('build.gradle.kts'):t=t.replace('versionCode = 25300','versionCode = 25301')
        target.write_text(t)
# Build number label explicitly overrides v2.52's hiding rule.
assert 'versionCode = 25301' in (root/'app/build.gradle.kts').read_text()
assert 'app.yamangsm.local' in (root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java').read_text()
print('v2.53.1 UI-only patch applied; no ledger or cloud data touched')