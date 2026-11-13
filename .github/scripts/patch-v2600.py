#!/usr/bin/env python3
"""Apply additive, read-only Accounting Accuracy Audit to Quick Ledger v2.59.0."""
import sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
assets=root/'app/src/main/assets'
main=assets/'main.js'
html=assets/'index.html'
def once(text, old, new, what):
    found=text.count(old)
    if found!=1: raise RuntimeError(f'{what}: required 1 exact anchor, got {found}')
    return text.replace(old,new,1)
s=main.read_text()
s=once(s, '  const DAILY = globalThis.QuickLedgerDailyRegister;', '  const DAILY = globalThis.QuickLedgerDailyRegister;\n  const ACCOUNT_AUDIT = globalThis.QuickLedgerAccountingAudit;\n  if (!ACCOUNT_AUDIT || ACCOUNT_AUDIT.VERSION !== CFG.version) throw new Error(\'Accounting Audit module version mismatch\');', 'module runtime')
s=once(s, '  let lastHealthReport = null;', '  let lastHealthReport = null;\n  let lastAccountingAudit = null;\n  let lastAccountingAuditRevision = -1;', 'local-only audit state')
ui='''  // v2.60.0: read-only per-period accounting check; never modifies user state.
  function runAccountingAudit() {
    try {
      const scope = $('#accountAuditPeriod')?.value || 'month';
      const month = $('#accountAuditMonth')?.value || localMonth();
      const d = getDerived();
      const report = ACCOUNT_AUDIT.check({accounts:state.accounts,transactions:state.transactions},{
        scope,month,today:localDate(),
        accountBalances:Object.fromEntries(d.accountBalances.entries())
      });
      if (scope === 'month') {
        // Independent period sum compared with the existing accrual P&L engine.
        const canonical = monthStats(month);
        if (round(canonical.netProfit) !== round(report.totals.netProfit)) {
          report.issues.unshift({severity:'error',code:'MONTHLY_PROFIT_MISMATCH',id:'',detail:'Period audit profit differs from Reports accrual profit.'});
          report.errorCount += 1;
        }
      }
      lastAccountingAudit = report;
      lastAccountingAuditRevision = dataRevision;
      renderAccountingAudit();
    } catch (error) {
      console.error('Accounting audit failed', error);
      toast('Accounting audit could not finish: ' + String(error.message||error), 'bad');
    }
  }
  function renderAccountingAudit() {
    const root = $('#accountAuditPanel'), output = $('#accountAuditResults');
    if (!root || !output) return;
    const monthPicker = $('#accountAuditMonth');
    if (monthPicker) { if (!monthPicker.value) monthPicker.value=localMonth(); monthPicker.classList.toggle('hidden', ($('#accountAuditPeriod')?.value || 'month') !== 'month'); }
    const report = lastAccountingAudit;
    if (!report) { output.textContent='Press Run Read-Only Audit to compare accounting history with displayed balances.'; return; }
    if (lastAccountingAuditRevision !== dataRevision) {
      output.textContent='Ledger changed since last review. Run Accounting Audit again for fresh results.';
      if ($('#accountAuditCsvBtn')) $('#accountAuditCsvBtn').disabled=true;
      return;
    }
    const t=report.totals;
    const metric=(name,value,note)=>`<article class="ql260-metric"><small>${esc(name)}</small><strong>${esc(money(value))}</strong>${note?`<small>${esc(note)}</small>`:''}</article>`;
    const accountHtml=report.accounts.map(a=>`<article class="ql260-row"><div><strong>${esc(a.name)}</strong><small>${esc(a.id)}</small></div><div><strong>${esc(money(a.replayed))}</strong><small>${a.difference===0?'Matches ledger engine':`Difference ${esc(money(a.difference||0))}`}</small></div></article>`).join('');
    const issueHtml=report.issues.slice(0,100).map(i=>`<article class="ql260-issue ${esc(i.severity)}"><strong>${esc(i.code)} • ${esc(i.id)}</strong><small>${esc(i.detail)}</small></article>`).join('');
    output.innerHTML=`<p class="ql260-note">${esc(report.period.label)} • ${report.activeCount} active records reviewed • ${report.effectiveCount} effective after reversals. This report does not change or upload any records.</p>
      <div class="ql260-grid">
        ${metric('Booked work revenue',t.bookedSales,'Sales are not the same as cash received')}
        ${metric('Booked profit',t.bookedProfit,'Before other income/expenses')}
        ${metric('Net profit',t.netProfit,'Booked profit + other income − expenses')}
        ${metric('Net cash movement',t.netCash,'Includes non-income transfers, dues & owner funds')}
        ${metric('Customer due collected',t.customerCollections,'Not counted as a new sale')}
        ${metric('Supplier paid',t.supplierPayments,'Not counted as business expense')}
        ${metric('Other business expenses',t.businessExpenses,'Excludes stock purchases')}
        ${metric('Stock purchased',t.stockPurchases,'Inventory movement, not an immediate profit charge')}
      </div>
      <div class="ql260-row"><div><strong>Account history total</strong><small>All-time opening balances plus recorded cash impacts</small></div><strong>${esc(money(report.accountHistoryTotal))}</strong></div>
      <div class="ql260-row"><div><strong>Account ledger total</strong><small>Balance shown by app's accounting engine</small></div><strong>${esc(money(report.accountEngineTotal))}</strong></div>
      <div class="ql260-row"><div><strong>Open customer due / supplier due</strong><small>From current ledger, not a new transaction</small></div><strong>${esc(money(currentReceivable()))} / ${esc(money(currentPayable()))}</strong></div>
      <p class="ql260-note">${report.errorCount?`${report.errorCount} mismatch(es) to review`: '<span class="ql260-pass">No account mismatch detected</span>'} • ${report.warningCount} other review flag(s). Actual cash drawer still requires a physical count.</p>
      <details><summary>Account-by-account (${report.accounts.length})</summary>${accountHtml||'<p>No active payment accounts</p>'}</details>
      <details ${report.issues.length?'open':''}><summary>Transactions requiring review (${report.issues.length})</summary>${issueHtml||'<p class="ql260-pass">No flagged entries in this review.</p>'}${report.issues.length>100?'<p>Only first 100 flags shown. Export CSV for all.</p>':''}</details>`;
    if ($('#accountAuditCsvBtn')) $('#accountAuditCsvBtn').disabled=false;
  }
  function exportAccountingAuditCsv() {
    if (!lastAccountingAudit || lastAccountingAuditRevision !== dataRevision) return toast('Run a fresh audit before exporting','bad');
    const csv='\\ufeff'+ACCOUNT_AUDIT.issuesCsv(lastAccountingAudit);
    const name='YAMAN_Accounting_Audit_'+lastAccountingAudit.period.from.replace(/[^0-9]/g,'')+'.csv';
    if (window.YamanAndroid?.saveTextFile) window.YamanAndroid.saveTextFile(name,csv,'text/csv');
    else {const blob=new Blob([csv],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(url);a.remove();},500);}
    toast('Local read-only accounting report exported','good');
  }

'''
s=once(s,'  function dataHealthReplay(mode = \'full\') {',ui+'  function dataHealthReplay(mode = \'full\') {','audit functions')
s=once(s, "    $('#healthFullCheckBtn')?.addEventListener('click',()=>runDataHealthCheck('full'));", "    $('#healthFullCheckBtn')?.addEventListener('click',()=>runDataHealthCheck('full'));\n    const invalidateAccountingAudit=()=>{lastAccountingAudit=null;lastAccountingAuditRevision=-1;if($('#accountAuditCsvBtn'))$('#accountAuditCsvBtn').disabled=true;renderAccountingAudit();};\n    $('#accountAuditPeriod')?.addEventListener('change',invalidateAccountingAudit);\n    $('#accountAuditMonth')?.addEventListener('change',invalidateAccountingAudit);\n    $('#accountAuditRunBtn')?.addEventListener('click',runAccountingAudit);\n    $('#accountAuditCsvBtn')?.addEventListener('click',exportAccountingAuditCsv);", 'audit event hooks')
# Existing app label/version alignment. Main script is used for Android 10 transpilation.
s=s.replace("version: '2.59.0'","version: '2.60.0'").replace("RECOVERY.VERSION !== '2.59.0'","RECOVERY.VERSION !== '2.60.0'")
main.write_text(s)
h=html.read_text()
audit='''          <section id="accountAuditPanel" class="ql260-audit" aria-label="Accounting Accuracy Audit">
            <div class="ql260-head"><div><h3>Accounting Accuracy Audit</h3><p>Read-only · Check actual ledger history; no automatic fixes</p></div><span class="speed-badge">v2.60</span></div>
            <div class="ql260-controls">
              <select id="accountAuditPeriod" aria-label="Audit period"><option value="month">Selected month</option><option value="today">Today</option><option value="all">All time</option></select>
              <input id="accountAuditMonth" type="month" aria-label="Audit month" />
              <button type="button" id="accountAuditRunBtn" class="primary-btn">Run Read-Only Audit</button>
              <button type="button" id="accountAuditCsvBtn" class="secondary-btn" disabled>Export Issues CSV</button>
            </div>
            <div id="accountAuditResults" role="status" aria-live="polite" class="ql260-note">Press Run Read-Only Audit. No balances will be changed.</div>
          </section>
'''
h=once(h,'          <div id="healthMetrics" class="health-metrics"></div>','          <div id="healthMetrics" class="health-metrics"></div>\n'+audit,'audit panel')
h=once(h,'  <link rel="stylesheet" href="studio-259.css?v=2.59.0" />','  <link rel="stylesheet" href="studio-259.css?v=2.59.0" />\n  <link rel="stylesheet" href="studio-260.css?v=2.60.0" />','audit CSS')
h=once(h,'  <script src="daily-register-259.js?v=2.59.0"></script>', '  <script src="daily-register-259.js?v=2.59.0"></script>\n  <script src="accounting-audit-260.js?v=2.60.0"></script>', 'audit script')
h=h.replace('2.59.0','2.60.0')
html.write_text(h)
# Preserve all legacy database storage identifiers, user data and signing key. Update only version and presentation assets.
for p in assets.iterdir():
    if not p.is_file() or p.name in ['main.js','index.html','main.legacy.js','accounting-audit-260.js','studio-260.css']:
        continue
    if p.suffix not in ['.js','.css','.webmanifest']:
        continue
    old=p.read_text();new=old.replace('2.59.0','2.60.0')
    if new!=old:p.write_text(new)
for p in [root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'app/build.gradle.kts',root/'package.json',root/'package-lock.json',root/'README.md']:
    if p.exists():
        s=p.read_text().replace('2.59.0','2.60.0')
        if p.name=='build.gradle.kts':s=s.replace('versionCode = 25900','versionCode = 26000')
        p.write_text(s)
(root/'CHANGELOG-v2600.md').write_text('''# YAMAN Quick Ledger v2.60.0 — Accounting Accuracy Audit

- Added read-only Accounting Accuracy Audit in Settings > Data Health.
- Month / today / all-time summaries for sales, booked profit, expenses, customer collections, supplier payments, cash movements and stock purchases.
- Independent history replay of active account impacts compared with the app ledger engine.
- Flags orphan account impacts, invalid amounts, non-zero-sum transfers, duplicate IDs, suspicious revenue classifications and profit calculation differences.
- Reversal-aware accounting: original plus reversal affects cash history; reversed earnings do not double-count in P&L.
- Redacted local CSV of review flags; no automatic financial correction, cloud write, sync cursor change, schema migration or deletion.
- Existing storage keys, native package and Android 10 legacy WebView compatibility retained.
- Current counts and test results are validated by CI; physical cash and device-to-device data remain separately verifiable.
''')
print('v2.60.0 read-only Accounting Accuracy Audit patch applied (financial saves unchanged).')