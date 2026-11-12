#!/usr/bin/env python3
"""YAMAN Quick Ledger v2.59.0 — UI-only Daily Register overlay.
Runs over v2.58.0 source; no data migration or schema changes.
The new JS/CSS/test files are copied into the project by CI before this patch.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
assets=root/'app/src/main/assets'; main=assets/'main.js'; html=assets/'index.html'
def once(s,old,new,label):
    n=s.count(old)
    if n!=1:raise RuntimeError(f'{label}: expected one anchor; found {n}')
    return s.replace(old,new,1)
# Modern app script; no new writes or ledger storage keys.
s=main.read_text()
s=once(s, "  const ULTRA = globalThis.QuickLedgerUltraQuick;", "  const ULTRA = globalThis.QuickLedgerUltraQuick;\n  const DAILY = globalThis.QuickLedgerDailyRegister;\n  if(!DAILY || DAILY.VERSION !== CFG.version) throw new Error('Daily Register module missing');", 'Daily module')
s=once(s, '  let historyVisibleCount = 30;', "  let historyVisibleCount = 30;\n  let historyDateScope = 'today'; // view-only; not persisted or synced\n  let historyCustomDate = '';", 'history state')
start=s.index('  function renderHistory(reset = false) {');end=s.index('\n  function trashCount()',start)
replacement='''  // v2.59.0 Daily Register is a filtered VIEW of the existing audited history.
  // No alternate ledger totals, mutations, or network requests are performed here.
  function renderHistory(reset = false) {
    if (reset) historyVisibleCount = 30;
    const q = ($('#historySearch').value || '').trim().toLowerCase();
    const kind = $('#historyKind').value;
    const dateRange=DAILY.range(historyDateScope,localDate(),historyCustomDate);
    const d=getDerived();
    const filtered=d.activeTransactions.filter(t=>{
      if(!DAILY.inRange(t,dateRange))return false;
      if(kind && t.kind!==kind)return false;
      return !q || (d.txSearchText.get(String(t.id))||'').includes(q) || String(t.id).toLowerCase().includes(q) || [t.revenue,t.cashReceived,t.amount,t.profit,t.businessExpense,t.stockAssetIn,t.returnAmount].some(v=>v!=null && v!=='' && Number.isFinite(Number(v)) && String(v).includes(q));
    }).slice().sort(sortNewest);
    const summary=DAILY.summarize(filtered,isTransactionReversed);
    const showProfit=can('profit');
    const summaryFields={ql259Billed:summary.billed,ql259Received:summary.received,
      ql259Cost:summary.cost,ql259Profit:summary.profit,ql259Expenses:summary.expenses,
      ql259DueReceived:summary.dueReceived,ql259SupplierPaid:summary.supplierPaid};
    Object.entries(summaryFields).forEach(([id,value])=>{
      const el=$('#'+id);if(el)el.textContent=(!showProfit && (id==='ql259Cost'||id==='ql259Profit'))?'Restricted':money(value);
    });
    const caption=$('#ql259RangeCaption');if(caption)caption.textContent=dateRange.label+' • '+dateRange.from+(dateRange.to!==dateRange.from?' — '+dateRange.to:'');
    const count=$('#ql259RowCount');if(count)count.textContent=filtered.length+' entries'+(q||kind?' (filtered)':'');
    const excluded=$('#ql259ReversedCount');if(excluded)excluded.textContent=summary.reversed?summary.reversed+' reversed/reversal excluded from totals':'Reversals excluded from totals';
    const dateInput=$('#ql259CustomDate');if(dateInput && !dateInput.value)dateInput.value=historyCustomDate||localDate();
    const custom=$('#ql259CustomWrap');if(custom)custom.hidden=historyDateScope!=='custom';
    $$('[data-ql259-range]').forEach(b=>{
      const active=b.dataset.ql259Range===historyDateScope;
      b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));
    });
    const visible=filtered.slice(0,historyVisibleCount);
    const grouped=[];let lastDate='';
    visible.forEach(t=>{
      const date=String(t.date||'').slice(0,10);
      if(date!==lastDate){grouped.push(`<div class="history-day"><span>${esc(historyDayLabel(date))}</span><small>${esc(date)}</small></div>`);lastDate=date;}
      grouped.push(txHtml(t,true)); // Existing audited Edit / Reverse / Trash actions.
    });
    const more=filtered.length>visible.length?`<button id="historyShowMore" type="button" class="secondary-btn history-more">Show More (${visible.length}/${filtered.length})</button>`:'';
    $('#historyList').innerHTML=filtered.length?grouped.join('')+more:emptyHtml('Is date / filter par koi entry nahi. All History select karein.');
    $('#historyShowMore')?.addEventListener('click',()=>{historyVisibleCount+=30;renderHistory(false);});
  }

  function bindDailyRegisterControls(){
    const custom=$('#ql259CustomDate');if(custom)custom.value=localDate();
    $$('[data-ql259-range]').forEach(button=>button.addEventListener('click',()=>{
      historyDateScope=button.dataset.ql259Range;
      if(historyDateScope==='custom'){historyCustomDate=custom?.value||localDate();}
      renderHistory(true);
      if(historyDateScope==='custom')setTimeout(()=>custom?.focus(),20);
    }));
    custom?.addEventListener('change',()=>{
      historyCustomDate=custom.value||localDate();historyDateScope='custom';renderHistory(true);
    });
    $('#ql259HistoryAll')?.addEventListener('click',()=>{historyDateScope='all';renderHistory(true);});
  }
'''
s=s[:start]+replacement+s[end:]
s=once(s,"    $('#historyKind').addEventListener('change', () => renderHistory(true));", "    $('#historyKind').addEventListener('change', () => renderHistory(true));\n    bindDailyRegisterControls();", 'register events')
# Preserve global search returning entries from any date, not only Today.
s=once(s,"if(view==='history'){const input=$('#historySearch');if(input){input.value=id;renderHistory();}}", "if(view==='history'){historyDateScope='all';const input=$('#historySearch');if(input){input.value=id;renderHistory(true);}}", 'global search integration')
s=s.replace('2.58.0','2.59.0')
main.write_text(s)
h=html.read_text()
h=once(h,'<section class="view" id="view-history">\n        <div class="section-head"><h2>Transaction History</h2><button class="secondary-btn small" data-go="trash">Trash / Undo</button></div>', '''<section class="view" id="view-history">
        <div class="ql259-top"><div><h2>Daily Digital Register</h2><small id="ql259RangeCaption">Today</small></div><div class="ql259-top-actions"><button type="button" class="primary-btn" data-open-quick="repair">＋ Quick Work</button><button class="secondary-btn" type="button" data-go="trash">Trash</button></div></div>
        <div class="ql259-ranges" role="group" aria-label="Daily register date filters">
          <button type="button" class="active" data-ql259-range="today" aria-pressed="true">Today</button>
          <button type="button" data-ql259-range="yesterday" aria-pressed="false">Yesterday</button>
          <button type="button" data-ql259-range="week" aria-pressed="false">7 Days</button>
          <button type="button" data-ql259-range="month" aria-pressed="false">This Month</button>
          <button type="button" data-ql259-range="all" aria-pressed="false">All History</button>
          <button type="button" data-ql259-range="custom" aria-pressed="false">Select Date</button>
        </div>
        <label id="ql259CustomWrap" class="ql259-custom" hidden>Register date <input id="ql259CustomDate" type="date" /></label>
        <div class="ql259-summary" aria-label="Filtered register totals">
          <div><span>Work / Sale Billed</span><strong id="ql259Billed">—</strong></div>
          <div><span>Work / Sale Received</span><strong id="ql259Received">—</strong></div>
          <div><span>Work / Sale Cost</span><strong id="ql259Cost">—</strong></div>
          <div><span>Work / Sale Profit</span><strong id="ql259Profit">—</strong></div>
        </div>
        <div class="ql259-detail" aria-label="Other transactions, not included in work revenue">
          <span>Business expenses: <b id="ql259Expenses">—</b></span>
          <span>Old dues received: <b id="ql259DueReceived">—</b></span>
          <span>Supplier dues paid: <b id="ql259SupplierPaid">—</b></span>
        </div>
        <p class="ql259-fineprint">Booked work/sale profit is separate from expenses and other transactions; not total net business profit. Old due payments do not add new revenue. Totals exclude reversed entries.</p>''','history section')
h=once(h,'<input id="historySearch" type="search" placeholder="Search model, person, note..." />','<input id="historySearch" type="search" placeholder="Search kaam, name, amount, note..." />','history search')
h=once(h,'        <div id="historyList" class="list"></div>','        <div class="ql259-row-count"><strong id="ql259RowCount">0 entries</strong><span id="ql259ReversedCount">Reversals excluded from totals</span></div>\n        <div id="historyList" class="list"></div>','history list')
h=once(h,'<script src="ultra-quick-258.js?v=2.58.0"></script>','<script src="ultra-quick-258.js?v=2.58.0"></script>\n  <script src="daily-register-259.js?v=2.59.0"></script>','module loading')
h=once(h,'<link rel="stylesheet" href="studio-258.css?v=2.58.0" />','<link rel="stylesheet" href="studio-258.css?v=2.58.0" />\n  <link rel="stylesheet" href="studio-259.css?v=2.59.0" />','CSS loading')
h=once(h,'<div class="studio-section-top"><h2>Recent activity</h2><button class="text-btn" data-go="history">View all</button></div>', '<div class="studio-section-top"><h2>Recent activity</h2><button class="text-btn" data-go="history">Today Register</button></div>','Dashboard quick link')
h=h.replace('2.58.0','2.59.0')
html.write_text(h)
# Keep version identity of older components identical to runtime CFG.version.
for fn in ('ledger-safety-core.js','recovery-256.js','recovery-257.js','ultra-quick-258.js','compat-loader.js','manifest.webmanifest','service-worker.js'):
    p=assets/fn
    if p.exists():p.write_text(p.read_text().replace('2.58.0','2.59.0'))
for p in [root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'app/build.gradle.kts',root/'package.json',root/'README.md']:
    if p.exists():p.write_text(p.read_text().replace('2.58.0','2.59.0').replace('versionCode = 25800','versionCode = 25900'))
# Update current runnable tests without removing accounting regressions.
runner=root/'tools/run-current-tests.js'; runner.write_text('''\'use strict\';\nconst cp=require('node:child_process'),path=require('node:path');const root=path.resolve(__dirname,'..');\nconst tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_59_0_daily_register_test.js'];\nlet failed=0;for(const t of tests){console.log('\\n=== '+t+' ===');const r=cp.spawnSync(process.execPath,[path.join(root,'tests',t)],{stdio:'inherit',cwd:root});if(r.status!==0)failed++;}\nif(failed){console.error('FAIL '+failed+' test files');process.exit(1);}console.log('\\nPASS v2.59.0 daily register suite');\n''')
# Package lock version only: no dependency bump.
lock=root/'package-lock.json'
if lock.exists():lock.write_text(lock.read_text().replace('"version": "2.58.0"','"version": "2.59.0"'))
print('v2.59.0 Daily Digital Register patch applied; read-only date filters, existing audited history preserved')