#!/usr/bin/env python3
"""Incremental v2.61.0 patch on v2.60.0 generated Android Studio project.
Reuses receiveForm/payForm transaction handlers; never changes balance algorithms/storage schema.
"""
from pathlib import Path
import sys
r=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
a=r/'app/src/main/assets';main=a/'main.js';html=a/'index.html'
def once(s,needle,replacement,label):
    count=s.count(needle)
    if count!=1:raise RuntimeError(f'{label}: expected one anchor got {count}')
    return s.replace(needle,replacement,1)
s=main.read_text()
s=once(s,"    version: '2.60.0'","    version: '2.61.0'",'CFG version')
s=once(s,"  const ACCOUNT_AUDIT = globalThis.QuickLedgerAccountingAudit;",
"  const ACCOUNT_AUDIT = globalThis.QuickLedgerAccountingAudit;\n  const KHATA = globalThis.QuickLedgerKhata;\n  if(!KHATA || KHATA.VERSION!==CFG.version)throw new Error('Quick Khata module missing');",'khata module')
s=once(s,"    $('#supplierTotalDue').textContent = money(totalDue);", "    $('#supplierTotalDue').textContent = money(totalDue);",'supplier balance marker')
s=once(s,'<div class="ql-party-quick"><button type="button" data-supplier-pay="${esc(s.id)}">Pay</button><button type="button" data-party-actions="supplier" aria-label="More actions for ${esc(s.name)}">⋯</button></div>',
'''<div class="ql261-quick-row"><button type="button" class="ql261-primary" data-ql261-pay="supplier:${esc(s.id)}" ${balance<=0?'disabled':''}>Pay Due</button>${balance<0?`<button type="button" data-supplier-receive="${esc(s.id)}">Receive Credit</button>`:''}<button type="button" data-open-supplier="${esc(s.id)}">Ledger</button><button type="button" class="ql261-more" data-party-actions="supplier" aria-label="More actions for ${esc(s.name)}">⋯</button></div>''','supplier quick')
s=once(s,'<div class="ql-party-quick"><button type="button" data-customer-receive="${esc(c.id)}">Receive</button><button type="button" data-party-actions="customer" aria-label="More actions for ${esc(c.name)}">⋯</button></div>',
'''<div class="ql261-quick-row"><button type="button" class="ql261-primary" data-ql261-pay="customer:${esc(c.id)}" ${balance<=0?'disabled':''}>Receive Due</button><button type="button" data-open-customer="${esc(c.id)}">Ledger</button><button type="button" class="ql261-more" data-party-actions="customer" aria-label="More actions for ${esc(c.name)}">⋯</button></div>''','customer quick')
s=once(s,"    $('#customerCountLabel').textContent = `${activeCustomers().length} customer account(s) • repair + payment history`;",
"    $('#customerCountLabel').textContent = `${activeCustomers().length} customer account(s) • quick due / receive history`;",'label')
anchor='  function openCustomerLedger(id) {'
func='''  // v2.61.0 Quick Khata: presentation + safe hand-off to existing audited receive/pay form.
  function openKhataQuickPayment(kind,id) {
    const party=kind==='customer'?customerById(id):kind==='supplier'?supplierById(id):null;
    if(!party)return toast('Khata not found','bad');
    const txKind=kind==='customer'?'RECEIVABLE_COLLECTION':'PAYABLE_PAYMENT';
    if(!roleCanWriteTransaction(txKind))return toast('Is role ko is payment ki permission nahi','bad');
    const balance=kind==='customer'?customerBalance(id):supplierBalance(id);
    if(KHATA.due(balance)<=0)return toast('Positive due nahi hai; ledger check karein','good');
    const accounts=activeAccounts();
    if(!accounts.length)return toast('Pehle payment account add karein','bad');
    const oldLedger=$('#customerLedgerDialog'),oldSupplier=$('#supplierLedgerDialog');
    if(oldLedger?.open)oldLedger.close();if(oldSupplier?.open)oldSupplier.close();
    const dlg=$('#ql261PaymentDialog'),f=$('#ql261PaymentForm');
    f.reset();dlg.dataset.kind=kind;dlg.dataset.partyId=id;
    $('#ql261PartyName').textContent=party.name||'Account';
    $('#ql261ActionTitle').textContent=kind==='customer'?'Receive Customer Due':'Pay Supplier Due';
    $('#ql261Hint').textContent=kind==='customer'?'Old customer due receive — no new sale/income':'Old supplier due payment — not a business expense';
    $('#ql261CurrentDue').textContent=money(KHATA.due(balance));
    const select=f.elements.accountId;
    select.innerHTML=accounts.map(a=>`<option value="${esc(a.id)}">${esc(a.name)}</option>`).join('');
    const preferred=defaultPaymentAccountId();
    if(preferred&&accounts.some(a=>String(a.id)===String(preferred)))select.value=preferred;
    f.elements.amount.value=String(KHATA.due(balance));
    f.elements.date.value=localDate();
    updateKhataQuickPreview();
    dlg.showModal();
    setTimeout(()=>f.elements.amount?.focus(),30);
  }

  function updateKhataQuickPreview(){
    const dlg=$('#ql261PaymentDialog'),f=$('#ql261PaymentForm'),el=$('#ql261After');
    if(!dlg||!f||!el)return;
    const id=dlg.dataset.partyId,kind=dlg.dataset.kind;
    const balance=kind==='customer'?customerBalance(id):supplierBalance(id);
    const valid=KHATA.validate(kind,balance,f.elements.amount.value);
    el.classList.toggle('invalid',!valid.ok);
    el.textContent=valid.ok?`After payment: ${money(valid.after)} remaining • ${kind==='customer'?'Not a new sale':'Not an expense'}`:valid.reason;
    const save=$('#ql261Save');if(save)save.disabled=!valid.ok||!f.elements.accountId.value;
  }

  function finishKhataQuickPayment(event){
    event.preventDefault();
    const dlg=$('#ql261PaymentDialog'),quick=$('#ql261PaymentForm'),kind=dlg.dataset.kind,id=dlg.dataset.partyId;
    const party=kind==='customer'?customerById(id):supplierById(id);
    if(!party)return toast('Khata missing; refresh screen','bad');
    if(!roleCanWriteTransaction(kind==='customer'?'RECEIVABLE_COLLECTION':'PAYABLE_PAYMENT'))return toast('Payment permission missing','bad');
    const balance=kind==='customer'?customerBalance(id):supplierBalance(id),check=KHATA.validate(kind,balance,quick.elements.amount.value);
    if(!check.ok){updateKhataQuickPreview();return toast(check.reason,'bad');}
    const accountId=quick.elements.accountId.value;
    if(!activeAccounts().some(a=>String(a.id)===String(accountId)))return toast('Payment account invalid','bad');
    const date=quick.elements.date.value||localDate(),note=quick.elements.note.value.trim();
    const panel=kind==='customer'?'receive':'pay',view=kind==='customer'?'credit':'suppliers';
    dlg.close();
    showView('quick');showQuickPanel(panel);
    const f=kind==='customer'?$('#receiveForm'):$('#payForm');
    f.reset();setDefaultDates(false);setSelectDefault(f);
    if(kind==='customer'){f.elements.customerId.value=id;f.elements.originalTransactionId.value='';f.elements.saveExcessAsAdvance.checked=false;}
    else{f.elements.supplierId.value=id;f.elements.party.value='';}
    f.elements.amount.value=String(check.amount);
    if(f.elements.amount2)f.elements.amount2.value='';
    f.elements.accountId.value=accountId;
    f.elements.date.value=date;
    f.elements.note.value=note;
    setQuickReturnContext(view,'','',panel);
    if(panel==='receive')updateReceivePreview();else updatePayPreview();
    if(typeof f.requestSubmit==='function')f.requestSubmit();else f.querySelector('button[type="submit"]').click();
    // The original atomicForm handler performs validation, commit, undo and cloud sync.
    // On error, the prefilled full form stays visible for review; we do not claim saved.
  }

'''
s=once(s,anchor,func+anchor,'khata quick functions')
s=once(s,"    $('#ledgerPayBtn').addEventListener('click', () => prepareSupplierQuick('pay', $('#supplierLedgerDialog').dataset.supplierId));",
"    $('#ledgerPayBtn').addEventListener('click', () => openKhataQuickPayment('supplier', $('#supplierLedgerDialog').dataset.supplierId));",'ledger supplier button')
s=once(s,"    $('#customerReceiveBtn').addEventListener('click', () => prepareCustomerQuick('receive', $('#customerLedgerDialog').dataset.customerId));",
"    $('#customerReceiveBtn').addEventListener('click', () => openKhataQuickPayment('customer', $('#customerLedgerDialog').dataset.customerId));",'ledger customer button')
s=once(s,"      if (supplierPay) prepareSupplierQuick('pay', supplierPay.dataset.supplierPay);",
"      if (supplierPay) openKhataQuickPayment('supplier', supplierPay.dataset.supplierPay);",'supplier more pay')
s=once(s,"      if (customerReceive) prepareCustomerQuick('receive', customerReceive.dataset.customerReceive);",
"      if (customerReceive) openKhataQuickPayment('customer', customerReceive.dataset.customerReceive);",'customer more receive')
s=once(s,"      const supplierPurchase = e.target.closest('[data-supplier-purchase]');",
"      const qkhata = e.target.closest('[data-ql261-pay]');\n      if(qkhata){const raw=qkhata.dataset.ql261Pay||'',split=raw.indexOf(':');if(split>0)openKhataQuickPayment(raw.slice(0,split),raw.slice(split+1));return;}\n      const supplierPurchase = e.target.closest('[data-supplier-purchase]');",'delegate quick buttons')
# Register safe modal event handlers near existing customer/supplier event setup.
anchor="    $('#supplierSearch').addEventListener('input', debounce(renderSuppliers, 160));"
events='''    $('#ql261PaymentForm')?.addEventListener('submit',finishKhataQuickPayment);
    $('#ql261PaymentForm')?.addEventListener('input',updateKhataQuickPreview);
    $('#ql261PaymentForm')?.addEventListener('change',updateKhataQuickPreview);
    $('#ql261Full')?.addEventListener('click',()=>{
      const dlg=$('#ql261PaymentDialog'),kind=dlg.dataset.kind,id=dlg.dataset.partyId;
      $('#ql261PaymentForm').elements.amount.value=String(KHATA.due(kind==='customer'?customerBalance(id):supplierBalance(id)));
      updateKhataQuickPreview();
    });
    $('#ql261Advanced')?.addEventListener('click',()=>{
      const dlg=$('#ql261PaymentDialog'),kind=dlg.dataset.kind,id=dlg.dataset.partyId;
      const f=$('#ql261PaymentForm'),amount=f.elements.amount.value,accountId=f.elements.accountId.value;
      dlg.close();
      if(kind==='customer')prepareCustomerQuick('receive',id);else prepareSupplierQuick('pay',id);
      const main=kind==='customer'?$('#receiveForm'):$('#payForm');
      main.elements.amount.value=amount;
      if(accountId)main.elements.accountId.value=accountId;
      main.elements.note.value=f.elements.note.value;
      main.elements.date.value=f.elements.date.value;
      if(kind==='customer')updateReceivePreview();else updatePayPreview();
    });
'''
s=once(s,anchor,events+anchor,'quick event hooks')
main.write_text(s)

h=html.read_text()
anchor='  <dialog id="txActionSheet"'
modal='''  <dialog id="ql261PaymentDialog" class="ql261-sheet" aria-labelledby="ql261ActionTitle">
    <form id="ql261PaymentForm" class="dialog-card">
      <div class="dialog-head"><div><div class="card-kicker">QUICK KHATA · v2.61</div><h2 id="ql261ActionTitle">Quick Payment</h2><p class="ql261-subtitle" id="ql261PartyName"></p></div><button type="button" class="icon-btn" data-close-dialog="ql261PaymentDialog" aria-label="Close">×</button></div>
      <div class="ql261-dues"><span>Current due</span><strong id="ql261CurrentDue">Rs 0</strong></div>
      <div class="ql261-amount"><label>Amount (Rs)<input name="amount" type="number" inputmode="decimal" min="0.01" step="0.01" autocomplete="off" required /></label><button id="ql261Full" type="button" class="ql261-full">Full Due</button></div>
      <label>Payment Account<select name="accountId" required></select></label>
      <details><summary>Optional note / date</summary><label>Note<textarea name="note" rows="2" placeholder="Payment detail (optional)"></textarea></label><label>Date<input name="date" type="date" required /></label></details>
      <p id="ql261After" class="ql261-after" role="status" aria-live="polite"></p><p id="ql261Hint" class="ql261-note"></p>
      <div class="ql261-actions"><button type="button" class="secondary-btn" id="ql261Advanced">Split / Advanced</button><button type="submit" id="ql261Save">Save Payment</button></div>
      <p class="ql261-note">Save uses original audited ledger handler. Customer due collection is not new sale. Supplier payment is not a business expense.</p>
    </form>
  </dialog>
'''
h=once(h,anchor,modal+anchor,'quick modal')
h=once(h,'  <script src="accounting-audit-260.js?v=2.60.0"></script>',
'  <script src="accounting-audit-260.js?v=2.60.0"></script>\n  <script src="khata-261.js?v=2.61.0"></script>','khata script')
# insert CSS link after studio-260.css
css='  <link rel="stylesheet" href="studio-260.css?v=2.60.0" />'
if css not in h:
    print('CSS references sample:',[x.strip() for x in h.splitlines() if 'studio-260.css' in x]);raise RuntimeError('missing CSS link')
h=once(h,css,css+'\n  <link rel="stylesheet" href="studio-261.css?v=2.61.0" />','style')
h=h.replace('2.60.0','2.61.0')
html.write_text(h)
# Keep legacy source module versions tied to same CFG, leave storage keys unchanged.
for fn in ('ledger-safety-core.js','recovery-256.js','recovery-257.js','ultra-quick-258.js','daily-register-259.js','accounting-audit-260.js','compat-loader.js','manifest.webmanifest','service-worker.js'):
    p=a/fn
    if p.exists():p.write_text(p.read_text().replace('2.60.0','2.61.0'))
for fn in ('app/src/main/java/com/yamangsm/qledger/app/MainActivity.java','app/build.gradle.kts','package.json','package-lock.json','README.md'):
    p=r/fn
    if p.exists():p.write_text(p.read_text().replace('2.60.0','2.61.0').replace('versionCode = 26000','versionCode = 26100'))
print('v2.61.0 Quick Khata patch applied: existing audited payment handler preserved')