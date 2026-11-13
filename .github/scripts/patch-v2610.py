#!/usr/bin/env python3
"""Patch already assembled v2.60.0 Quick Ledger source to safe 2.61.0 Khata UX.
Existing transaction persistence and cloud sync are intentionally untouched.
Run over v2.60.0 source, or in GitHub immediately after v2.60 patch.
"""
from pathlib import Path
import sys
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
assets = root/'app/src/main/assets'
main = assets/'main.js'
html = assets/'index.html'

def once(s, needle, repl, label):
    count=s.count(needle)
    if count!=1: raise RuntimeError(f'{label} expected exactly once, found {count}')
    return s.replace(needle,repl,1)

s=main.read_text()
s=once(s, "  const ACCOUNT_AUDIT = globalThis.QuickLedgerAccountingAudit;", "  const ACCOUNT_AUDIT = globalThis.QuickLedgerAccountingAudit;\n  const KHATA = globalThis.QuickLedgerKhata;\n  if (!KHATA || KHATA.VERSION !== CFG.version) throw new Error('Khata UI module missing or version mismatch');", 'module bootstrap')
# The primary Khata action always points to an existing validated workflow.
s=once(s, '''      const balance = supplierBalance(s.id), pos=supplierPosition(balance);''', '''      const balance = supplierBalance(s.id), pos=supplierPosition(balance), primary=KHATA.primaryAction('supplier',balance);''', 'supplier primary')
s=once(s, '''        <div class="ql-party-quick"><button type="button" data-supplier-pay="${esc(s.id)}">Pay</button><button type="button" data-party-actions="supplier" aria-label="More actions for ${esc(s.name)}">⋯</button></div>''', '''        <div class="ql-party-quick"><button type="button" data-${primary.action}="${esc(s.id)}">${primary.label}</button><button type="button" data-party-actions="supplier" aria-label="More actions for ${esc(s.name)}">⋯</button></div>''', 'supplier quick action')
s=once(s, '''    $('#suppliersList').innerHTML = suppliers.length ? suppliers.map(s => {''', '''    if ($('#supplierMatchCount')) $('#supplierMatchCount').textContent = `Showing ${suppliers.length} / ${activeSuppliers().length} suppliers`;
    $('#suppliersList').innerHTML = suppliers.length ? suppliers.map(s => {''', 'supplier list count')
s=once(s, '''      const balance = customerBalance(c.id);
      const last = customerTransactions(c.id).sort(sortNewest)[0];''', '''      const balance = customerBalance(c.id), primary=KHATA.primaryAction('customer',balance);
      const last = customerTransactions(c.id).sort(sortNewest)[0];''', 'customer primary')
s=once(s, '''        <div class="ql-party-quick"><button type="button" data-customer-receive="${esc(c.id)}">Receive</button><button type="button" data-party-actions="customer" aria-label="More actions for ${esc(c.name)}">⋯</button></div>''', '''        <div class="ql-party-quick"><button type="button" data-${primary.action}="${esc(c.id)}">${primary.label}</button><button type="button" data-party-actions="customer" aria-label="More actions for ${esc(c.name)}">⋯</button></div>''', 'customer quick action')
s=once(s, '''    $('#customersList').innerHTML = customers.length ? customers.map(c => {''', '''    if ($('#customerMatchCount')) $('#customerMatchCount').textContent = `Showing ${customers.length} / ${activeCustomers().length} customers`;
    $('#customersList').innerHTML = customers.length ? customers.map(c => {''', 'customer list count')
# Search runs against existing calculated ledger rows only, never persisted.
s=once(s, '''    const rows = customerLedgerRows(customer);
    $('#customerLedgerList').innerHTML = rows.length ? rows.map(row =>''', '''    const search=$('#customerLedgerSearch');
    if (!dialog.open && search) search.value='';
    const fullRows=customerLedgerRows(customer);
    const rows=KHATA.filterRows(fullRows,search?.value||'');
    if ($('#customerLedgerMatchCount')) $('#customerLedgerMatchCount').textContent=`Showing ${rows.length} / ${fullRows.length} entries`;
    $('#customerLedgerList').innerHTML = rows.length ? rows.map(row =>''', 'customer ledger search')
s=once(s, ''' : emptyHtml('Abhi koi repair ya payment history nahi.');
    dialog.showModal();
  }''', ''' : emptyHtml(fullRows.length ? 'Is search se koi ledger entry match nahi hui.' : 'Abhi koi repair ya payment history nahi.');
    if (!dialog.open) dialog.showModal();
  }''', 'customer ledger render and open')
s=once(s, '''    const rows = supplierLedgerRows(s);
    $('#supplierLedgerList').innerHTML = rows.length ? rows.map(row =>''', '''    const dialog=$('#supplierLedgerDialog'),search=$('#supplierLedgerSearch');
    if (!dialog.open && search) search.value='';
    const fullRows=supplierLedgerRows(s);
    const rows=KHATA.filterRows(fullRows,search?.value||'');
    if ($('#supplierLedgerMatchCount')) $('#supplierLedgerMatchCount').textContent=`Showing ${rows.length} / ${fullRows.length} entries`;
    const action=KHATA.primaryAction('supplier',ledgerBalance), payButton=$('#ledgerPayBtn');
    if (payButton){ payButton.textContent=action.action==='supplier-receive'?'Receive Credit':action.action==='supplier-pay'?'Pay Supplier':'Account Clear';payButton.disabled=action.action==='open-supplier'; }
    $('#supplierLedgerList').innerHTML = rows.length ? rows.map(row =>''', 'supplier ledger search')
s=once(s, ''' : emptyHtml('Abhi koi purchase ya payment nahi.');
    $('#supplierLedgerDialog').showModal();
  }''', ''' : emptyHtml(fullRows.length ? 'Is search se koi ledger entry match nahi hui.' : 'Abhi koi purchase ya payment nahi.');
    if (!dialog.open) dialog.showModal();
  }''', 'supplier ledger render and open')
# Existing forms handle all validations, impacts and atomic transaction persistence.
s=once(s, "    $('#supplierBalanceFilter').addEventListener('change', renderSuppliers);", "    $('#supplierBalanceFilter').addEventListener('change', renderSuppliers);\n    $('#supplierLedgerSearch')?.addEventListener('input',debounce(()=>{const d=$('#supplierLedgerDialog');if(d?.open&&d.dataset.supplierId)openSupplierLedger(d.dataset.supplierId);},100));", 'supplier search event')
s=once(s, "    $('#customerBalanceFilter').addEventListener('change', renderCustomers);", "    $('#customerBalanceFilter').addEventListener('change', renderCustomers);\n    $('#customerLedgerSearch')?.addEventListener('input',debounce(()=>{const d=$('#customerLedgerDialog');if(d?.open&&d.dataset.customerId)openCustomerLedger(d.dataset.customerId);},100));", 'customer search event')
s=once(s, "    $('#ledgerPayBtn').addEventListener('click', () => prepareSupplierQuick('pay', $('#supplierLedgerDialog').dataset.supplierId));", "    $('#ledgerPayBtn').addEventListener('click', () => {const id=$('#supplierLedgerDialog').dataset.supplierId;const action=KHATA.primaryAction('supplier',supplierBalance(id));if(action.action==='supplier-receive'){ $('#supplierLedgerDialog').close();openSupplierReceive(id); }else if(action.action==='supplier-pay')prepareSupplierQuick('pay',id);});", 'supplier ledger contextual primary')
s=once(s, "    $('#ledgerReceiveBtn')?.addEventListener('click', () => openSupplierReceive($('#supplierLedgerDialog').dataset.supplierId));", "    $('#ledgerReceiveBtn')?.addEventListener('click', () => {const id=$('#supplierLedgerDialog').dataset.supplierId;$('#supplierLedgerDialog').close();openSupplierReceive(id);});", 'supplier ledger no modal stacking')
# Full-balance shortcuts only change input UI; never submit or sync.
anchor="    $('#payForm').addEventListener('input', updatePayPreview); $('#payForm').addEventListener('change', updatePayPreview);"
addition='''    function ql261FillFullBalance(type,formId,partyField) {
      const form=$('#'+formId);if(!form)return;
      const id=valueOf(form,partyField);
      const balance=type==='customer-due'?customerBalanceBeforeEditing(id):type==='supplier-due'?supplierBalanceBeforeEditing(id):supplierBalance(id);
      const amount=KHATA.fullAmount(type,balance);
      if(amount<=0)return toast('Is account ka relevant due / credit zero hai','bad');
      form.elements.amount.value=String(amount);
      form.elements.amount.dispatchEvent(new Event('input',{bubbles:true}));
      form.elements.amount.focus();
      toast('Full balance amount filled — review and press Save','good');
    }
    $('#ql261CustomerFullDue')?.addEventListener('click',()=>ql261FillFullBalance('customer-due','receiveForm','customerId'));
    $('#ql261SupplierFullDue')?.addEventListener('click',()=>ql261FillFullBalance('supplier-due','payForm','supplierId'));
    $('#ql261SupplierFullCredit')?.addEventListener('click',()=>ql261FillFullBalance('supplier-credit','supplierReceiveForm','supplierId'));
'''
s=once(s,anchor,anchor+'\n'+addition,'full balance UI controls')
# Version migration is label and bundled assets only, not a data migration.
s=s.replace("version: '2.60.0'","version: '2.61.0'").replace("RECOVERY.VERSION !== '2.60.0'","RECOVERY.VERSION !== '2.61.0'")
main.write_text(s)

h=html.read_text()
h=once(h,'  <link rel="stylesheet" href="studio-260.css?v=2.60.0" />','  <link rel="stylesheet" href="studio-260.css?v=2.60.0" />\n  <link rel="stylesheet" href="studio-261.css?v=2.61.0" />','CSS')
h=once(h,'  <script src="accounting-audit-260.js?v=2.60.0"></script>','  <script src="accounting-audit-260.js?v=2.60.0"></script>\n  <script src="khata-261.js?v=2.61.0"></script>','module load order')
h=once(h,'        <div id="customersList" class="supplier-list"></div>','        <div id="customerMatchCount" class="ql261-match-note" aria-live="polite"></div>\n        <div id="customersList" class="supplier-list"></div>','customer match status')
h=once(h,'        <div id="suppliersList" class="supplier-list"></div>','        <div id="supplierMatchCount" class="ql261-match-note" aria-live="polite"></div>\n        <div id="suppliersList" class="supplier-list"></div>','supplier match status')
h=once(h,'      <div class="section-head"><h2>Complete Ledger History</h2></div>\n      <div id="customerLedgerList"','      <div class="section-head"><h2>Complete Ledger History</h2></div>\n      <div class="ql261-ledger-search"><input id="customerLedgerSearch" type="search" placeholder="Search work, payment, amount..." aria-label="Search customer ledger" /></div>\n      <div id="customerLedgerMatchCount" class="ql261-match-note" aria-live="polite"></div>\n      <div id="customerLedgerList"','customer ledger search UI')
h=once(h,'      <div class="section-head"><h2>Khata History</h2></div>\n      <div id="supplierLedgerList"','      <div class="section-head"><h2>Khata History</h2></div>\n      <div class="ql261-ledger-search"><input id="supplierLedgerSearch" type="search" placeholder="Search purchase, payment, amount..." aria-label="Search supplier ledger" /></div>\n      <div id="supplierLedgerMatchCount" class="ql261-match-note" aria-live="polite"></div>\n      <div id="supplierLedgerList"','supplier ledger search UI')
# Place full due buttons immediately below the related amount+account row, no new form.
h=once(h,'''          <div class="form-grid two"><label>Amount<input name="amount" type="number" inputmode="decimal" min="0" required /></label><label>Received In<select name="accountId" data-account-select required></select></label></div>
          <details class="split-details">''','''          <div class="form-grid two"><label>Amount<input name="amount" type="number" inputmode="decimal" min="0" required /></label><label>Received In<select name="accountId" data-account-select required></select></label></div>
          <div class="ql261-full-due"><button id="ql261CustomerFullDue" type="button">Fill Full Due</button><small>Amount only · Save manually</small></div>
          <details class="split-details">''','receive prefill')
pre,pay_suffix=h.split('        <form id="payForm"',1)
pay_suffix=once(pay_suffix,'''          <div class="form-grid two"><label>Amount<input name="amount" type="number" inputmode="decimal" min="0" required /></label><label>Paid From<select name="accountId" data-account-select required></select></label></div>
          <details class="split-details">''','''          <div class="form-grid two"><label>Amount<input name="amount" type="number" inputmode="decimal" min="0" required /></label><label>Paid From<select name="accountId" data-account-select required></select></label></div>
          <div class="ql261-full-due"><button id="ql261SupplierFullDue" type="button">Fill Full Due</button><small>Amount only · Save manually</small></div>
          <details class="split-details">''','supplier prefill')
h=pre+'        <form id="payForm"'+pay_suffix
h=once(h,'''      <div class="form-grid two"><label>Amount Received<input name="amount" type="number" min="1" inputmode="decimal" required /></label><label>Received In<select name="accountId" data-account-select required></select></label></div>
      <label>Date<input name="date"''','''      <div class="form-grid two"><label>Amount Received<input name="amount" type="number" min="1" inputmode="decimal" required /></label><label>Received In<select name="accountId" data-account-select required></select></label></div>
      <div class="ql261-full-due"><button id="ql261SupplierFullCredit" type="button">Fill Full Credit</button><small>Amount only · Save manually</small></div>
      <label>Date<input name="date"''','supplier credit prefill')
h=h.replace('2.60.0','2.61.0')
html.write_text(h)
# Critical version consistency for modules that assert identical CFG.version.
for fn in ('ledger-safety-core.js','recovery-256.js','recovery-257.js','daily-register-259.js','ultra-quick-258.js','accounting-audit-260.js','compat-loader.js','manifest.webmanifest','service-worker.js'):
    p=assets/fn
    if p.exists():p.write_text(p.read_text().replace('2.60.0','2.61.0'))
for p in (root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java', root/'app/build.gradle.kts',root/'package.json',root/'package-lock.json',root/'README.md'):
    if p.exists():p.write_text(p.read_text().replace('2.60.0','2.61.0').replace('versionCode = 26000','versionCode = 26100'))
print('v2.61.0 Quick Khata UX patch applied — read-only classification, search, manual amount shortcuts; no ledger migrations')