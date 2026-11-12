from pathlib import Path
import re, sys
root=Path(sys.argv[1]).resolve()
assets=root/'app/src/main/assets'
assert (assets/'main.js').exists(), root

def replace_one(path,old,new):
    p=assets/path
    s=p.read_text()
    count=s.count(old)
    if count!=1: raise RuntimeError(f'{path}: expected 1 occurrence got {count}: {old[:75]}')
    p.write_text(s.replace(old,new))

# Single modal layer: park the ledger while opening the transaction action sheet.
replace_one('main.js',
    '    function openTxActionSheet(summary) {',
    '''    let txSheetReturnLedger = null;
    let txSheetSelectedAction = false;
    function openTxActionSheet(summary) {''')
replace_one('main.js',
    "        btn.addEventListener('click', () => { sheet.close(); source.click(); });",
    "        btn.addEventListener('click', () => { txSheetSelectedAction = true; sheet.close(); source.click(); });")
replace_one('main.js',
    "      if (!added) return false;\n      if (!sheet.open) sheet.showModal();",
    '''      if (!added) return false;
      // Avoid stacking two modal backdrops on Android WebView. Closing the
      // parent does not remove the ledger's delegated action handlers.
      const parentLedger = item.closest('#customerLedgerDialog, #supplierLedgerDialog');
      txSheetReturnLedger = parentLedger && parentLedger.open ? parentLedger : null;
      txSheetSelectedAction = false;
      if (txSheetReturnLedger) txSheetReturnLedger.close();
      if (!sheet.open) sheet.showModal();''')
replace_one('main.js',
    "    $('#txSheetCancel')?.addEventListener('click', () => $('#txActionSheet')?.close());",
    '''    $('#txActionSheet')?.addEventListener('close', () => {
      // Only a dismissal returns to the ledger; a chosen action may open
      // another dialog or navigate to a form and must never stack modals.
      const restore = !txSheetSelectedAction ? txSheetReturnLedger : null;
      txSheetReturnLedger = null;
      txSheetSelectedAction = false;
      if (restore && !restore.open && !document.querySelector('dialog[open]')) restore.showModal();
    });
    $('#txSheetCancel')?.addEventListener('click', () => $('#txActionSheet')?.close());''')

# Lightweight read-only app diagnostics, no cloud upload or writes.
replace_one('index.html',
    '          <div class="ql-sync-breakdown" id="syncPendingBreakdown" aria-live="polite"></div>',
    '''          <div class="ql-sync-breakdown" id="syncPendingBreakdown" aria-live="polite"></div>
          <details class="ql-app-diagnostics" id="qlAppDiagnostics">
            <summary>App Diagnostics <span>Version, sync &amp; backup</span></summary>
            <dl>
              <div><dt>Application version</dt><dd id="qlDiagVersion">—</dd></div>
              <div><dt>Cloud index</dt><dd id="qlDiagVerification">Not checked</dd></div>
              <div><dt>Pending rows</dt><dd id="qlDiagPending">Unverified</dd></div>
              <div><dt>Dirty ledger edits</dt><dd id="qlDiagDirty">0</dd></div>
              <div><dt>Last successful sync</dt><dd id="qlDiagLastSync">Never</dd></div>
              <div><dt>Backup status</dt><dd id="qlDiagBackup">Not verified</dd></div>
              <div><dt>Local records</dt><dd id="qlDiagLocal">—</dd></div>
              <div><dt>Sync health</dt><dd id="qlDiagState">Local only</dd></div>
            </dl>
            <p>Read-only device snapshot. Pending count alone does not prove a failed upload. Use Verify Cloud Index above before retrying.</p>
          </details>''')
replace_one('main.js',
    "    if($('#syncHealthNetwork'))$('#syncHealthNetwork').textContent=h.online?'Online':'Offline';",
    '''    const readOnlyDiagnostics = {
      qlDiagVersion: CFG.version,
      qlDiagVerification: h.indexVerified?'Verified against this workspace':'Not verified against cloud',
      qlDiagPending: h.indexVerified?String(h.pending):'Unverified (local estimate: '+h.pending+')',
      qlDiagDirty: String(h.breakdown.dirtyTransactions),
      qlDiagLastSync: h.lastMs?new Date(h.lastMs).toLocaleString():'Never',
      qlDiagBackup: state.settings.lastBackupVerified?'Local backup verified':'Local backup not verified',
      qlDiagLocal: (state.transactions||[]).length+' transactions • '+(state.customers||[]).length+' customers • '+(state.suppliers||[]).length+' suppliers',
      qlDiagState: h.label
    };
    Object.keys(readOnlyDiagnostics).forEach(id=>{const el=document.getElementById(id);if(el)el.textContent=readOnlyDiagnostics[id];});
    if($('#syncHealthNetwork'))$('#syncHealthNetwork').textContent=h.online?'Online':'Offline';''')

# Use the same source handlers but reduce party action sheet to 2 primary actions + ledger + more.
party=assets/'studio-253.js'
s=party.read_text()
start=s.index('    var actions=src.querySelectorAll(\'button\');')
end=s.index('    if(sheet.showModal)',start)
s=s[:start]+'''    var actions=src.querySelectorAll('button');
    var primary=document.createElement('div');primary.className='ql-2532-party-primary';
    var rest=document.createElement('details');rest.className='ql-2532-party-more';
    var summary=document.createElement('summary');summary.textContent='Other actions';rest.appendChild(summary);
    var extra=document.createElement('div');extra.className='ql-2532-party-extra';rest.appendChild(extra);
    var kind=String(trigger.getAttribute('data-party-actions')||'');
    for(var i=0;i<actions.length;i++){
      (function(source){
        var label=(source.textContent||'').trim();
        var option=document.createElement('button');option.type='button';option.textContent=label;option.disabled=Boolean(source.disabled);
        if(/adjust|return|refund|reverse|trash/i.test(label))option.className='ql-party-caution';
        var important=(kind==='customer'&&(/repair/i.test(label)||/^receive$/i.test(label)||/^ledger$/i.test(label))) ||
                      (kind==='supplier'&&(/purchase/i.test(label)||/^pay$/i.test(label)||/^ledger$/i.test(label)));
        option.onclick=function(){sheet.close();source.click();};
        (important?primary:extra).appendChild(option);
      })(actions[i]);
    }
    body.appendChild(primary);if(extra.children.length)body.appendChild(rest);
    if(!primary.children.length&&!extra.children.length)return;
''' + s[end:]
party.write_text(s)

css='''/* STUDIO v2.53.2 - single-layer actions + compact navigation + diagnostics */
#txActionSheet::backdrop{background:rgba(7,23,23,.48)!important;backdrop-filter:none!important}
#txActionSheet .tx-sheet-body{max-height:calc(78vh - env(safe-area-inset-bottom));overflow-y:auto;overscroll-behavior:contain!important}
#txActionSheet #txSheetTitle{font-size:18px!important;line-height:1.35!important;margin-bottom:4px!important;overflow-wrap:anywhere}
#txActionSheet #txSheetActions .tx-sheet-btn{min-height:43px!important}
#qlPartyActionSheet{max-height:64vh!important;padding-top:14px!important}
#qlPartyActionSheet .ql-party-sheet-grid{display:block!important}
#qlPartyActionSheet .ql-2532-party-primary{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}
#qlPartyActionSheet .ql-2532-party-primary button{min-height:50px;border-color:#b8dfd2;background:#e7f6ef;color:#066d58;font-weight:850}
#qlPartyActionSheet .ql-2532-party-primary button:last-child:nth-child(odd){grid-column:1/-1;min-height:43px;background:#fff}
#qlPartyActionSheet .ql-2532-party-more{margin-top:12px;border:1px solid #dfe7e2;background:#fff;border-radius:12px;overflow:hidden}
#qlPartyActionSheet .ql-2532-party-more summary{padding:14px;font-size:13px;font-weight:800;color:#234a41;cursor:pointer;list-style:none}
#qlPartyActionSheet .ql-2532-party-more summary:after{content:'⌄';float:right;font-size:19px;line-height:13px}
#qlPartyActionSheet .ql-2532-party-extra{padding:0 9px 11px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
#qlPartyActionSheet .ql-2532-party-extra button{min-height:42px}
/* Prevent legacy oversized nested padding from creating empty scrolling space */
@media(max-width:959px){
  .app{padding-bottom:0!important}
  .app main{padding-bottom:calc(78px + env(safe-area-inset-bottom))!important;scroll-padding-bottom:82px!important}
  .view.active{padding-bottom:12px!important}
  .bottom-nav{height:calc(58px + env(safe-area-inset-bottom))!important;padding:4px 7px calc(4px + env(safe-area-inset-bottom))!important}
  .bottom-nav button{min-height:42px!important}
  .sticky-save{bottom:calc(67px + env(safe-area-inset-bottom))!important}
}
#view-credit .filter-row input,#view-suppliers .filter-row input{min-width:0!important;text-overflow:ellipsis}
.ql-app-diagnostics{margin:12px 0;border:1px solid #d4e7dd;border-radius:13px;background:#f7fcf9;overflow:hidden}
.ql-app-diagnostics summary{padding:13px 14px;font-size:13px;color:#0b705d;font-weight:850;cursor:pointer;list-style:none}
.ql-app-diagnostics summary span{display:block;font-size:10px;font-weight:500;color:#678276;margin-top:4px}
.ql-app-diagnostics[open] summary{border-bottom:1px solid #e0ebe5}
.ql-app-diagnostics dl{margin:0;padding:5px 13px;display:grid;gap:0}
.ql-app-diagnostics dl>div{display:flex;align-items:baseline;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid #e9f0ed;font-size:12px}
.ql-app-diagnostics dl>div:last-child{border-bottom:0}
.ql-app-diagnostics dt{color:#667b72;flex-shrink:0}
.ql-app-diagnostics dd{margin:0;font-weight:750;color:#1b4539;text-align:right;overflow-wrap:anywhere}
.ql-app-diagnostics p{font-size:11px;line-height:1.5;color:#6d7d77;margin:2px 13px 13px}
@media(max-width:375px){.ql-app-diagnostics dl>div{display:block}.ql-app-diagnostics dd{text-align:left;margin-top:2px}}
@media(prefers-reduced-motion:reduce){#qlPartyActionSheet{animation:none!important}}
'''
(assets/'studio-2532.css').write_text(css)
# Add last visual override with immutable versioned URL.
replace_one('index.html',
    '  <link rel="stylesheet" href="studio-2531.css?v=2.53.1" />',
    '  <link rel="stylesheet" href="studio-2531.css?v=2.53.1" />\n  <link rel="stylesheet" href="studio-2532.css?v=2.53.2" />')

# Monotonic release identity: preserve appId, storage version and signing config.
gradle=root/'app/build.gradle.kts';t=gradle.read_text()
assert 'versionCode = 25301' in t and 'versionName = "2.53.1"' in t
gradle.write_text(t.replace('versionCode = 25301','versionCode = 25302').replace('versionName = "2.53.1"','versionName = "2.53.2"'))
for p in list(assets.rglob('*')) + list((root/'tests').glob('*.js')) + [root/'package.json']:
    if not p.is_file():continue
    if p.suffix not in ('.html','.css','.js','.json','.webmanifest'):continue
    try:s=p.read_text()
    except UnicodeDecodeError:continue
    if '2.53.1' in s:p.write_text(s.replace('2.53.1','2.53.2'))
# Backend-independent build version, safety module and native bridge must agree.
main=assets/'main.js'; t=main.read_text();assert "version: '2.53.0'" in t
main.write_text(t.replace("version: '2.53.0'", "version: '2.53.2'", 1))
core=assets/'ledger-safety-core.js'; t=core.read_text();assert "var VERSION = '2.53.0';" in t
core.write_text(t.replace("var VERSION = '2.53.0';", "var VERSION = '2.53.2';", 1))
# MainActivity handles the native displayed version via BuildConfig, but
# any legacy literal display version is kept coherent too.
activity=root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java'
if activity.exists():activity.write_text(activity.read_text().replace('2.53.0','2.53.2').replace('2.53.1','2.53.2'))
# main.legacy.js must be rebuilt from main.js; never do a blind string patch to the transpilation.
print('Applied UI-only v2.53.2 patch: modal layer, actions, diagnostics, nav. Financial records untouched.')