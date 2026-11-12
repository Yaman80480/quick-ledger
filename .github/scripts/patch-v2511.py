#!/usr/bin/env python3
"""Non-destructive Quick Ledger 2.51.1 UI + sync observability patch.
Run on extracted, signing-key-free v2.51.0 source; do not alter ledger records.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else 'project')
assets=root/'app/src/main/assets'

def put(file, needle, new):
    p=assets/file
    s=p.read_text()
    if s.count(needle)!=1: raise SystemExit('Unexpected source layout: '+file+' '+needle[:50])
    p.write_text(s.replace(needle,new))

put('index.html','        <button type="button" class="dash-search"', '''        <details class="ql-fund-details" id="dashAccountDetails">
          <summary><span>Account balance breakdown</span><small id="dashBalanceSummary">View signed accounts</small></summary>
          <div id="dashAccountBreakdown" class="ql-balance-breakdown"></div>
        </details>
        <div id="dashPendingSync" class="ql-dash-sync-warning hidden" role="status">
          <span><strong id="dashPendingSyncCount">Pending cloud rows</strong><small>Local entries safe; cloud verification pending.</small></span>
          <button type="button" data-go="sync">Review Sync</button>
        </div>
        <button type="button" class="dash-search"''')
put('index.html','          <div class="connection-card"><span>This Device</span><strong id="syncHealthDevice">—</strong><small id="syncHealthDetail">Local mode</small></div>', '''          <div class="connection-card"><span>This Device</span><strong id="syncHealthDevice">—</strong><small id="syncHealthDetail">Local mode</small></div>
          <div class="ql-sync-breakdown" id="syncPendingBreakdown" aria-live="polite"></div>''')
put('main.js','    const liquidAfterSupplierDue', '''    const detail=$('#dashAccountBreakdown');
    if(detail){
      detail.innerHTML=balances.map(a=>'<div class="ql-balance-line"><span>'+esc(a.name)+'</span><strong class="'+(a.balance<0?'negative':'')+'">'+esc(money(a.balance))+'</strong></div>').join('')+
        '<div class="ql-balance-line ql-balance-total"><span>Total from '+balances.length+' accounts</span><strong>'+esc(money(total))+'</strong></div>';
      const summary=$('#dashBalanceSummary');if(summary)summary.textContent=balances.length+' accounts • '+money(total);
    }
    const notice=$('#dashPendingSync');
    if(notice){const h=syncHealthSummary(),show=h.hasWorkspace&&h.pending>0;notice.classList.toggle('hidden',!show);const n=$('#dashPendingSyncCount');if(show&&n)n.textContent=h.pending+' cloud row(s) pending';}
    const liquidAfterSupplierDue''')
put('main.js','Set Actual Balance se current amount correct karein.','Ledger aur physical cash check kiye baghair Correct mat karein.')
put('main.js','  function pendingCloudRowCount(){', '''  function pendingCloudBreakdown(){
    hydrateCloudIndexFromState();
    const dirty=new Set((state.transactions||[]).filter(t=>t.localDirtyAt).map(t=>String(t.id)));
    if(!state.cloud.membership?.shop_id)return {total:dirty.size,types:dirty.size?{ledgerTransactions:dirty.size}:{},dirtyTransactions:dirty.size};
    try{
      const types={};let total=0;
      cloudRows(false).forEach(row=>{
        if(row.record_type==='syncClients')return;
        const key=row.record_type+'\\u0000'+row.record_id,remote=cloudRecordIndex.get(key);
        const pending=(row.record_type==='ledgerTransactions'&&dirty.has(String(row.record_id)))||!remote||new Date(row.updated_at||0).getTime()>new Date(remote.updated_at||0).getTime();
        if(pending){total++;types[row.record_type]=(types[row.record_type]||0)+1;}
      });
      return {total,types,dirtyTransactions:dirty.size};
    }catch(error){return {total:dirty.size,types:{ledgerTransactions:dirty.size},dirtyTransactions:dirty.size};}
  }
  function pendingCloudRowCount(){''')
put('main.js',"    if($('#syncHealthPending'))$('#syncHealthPending').textContent=String(h.pending);", '''    if($('#syncHealthPending'))$('#syncHealthPending').textContent=String(h.pending);
    const details=$('#syncPendingBreakdown');
    if(details){
      const b=pendingCloudBreakdown(),groups=Object.keys(b.types).sort((x,y)=>b.types[y]-b.types[x]);
      details.textContent=b.total?'Pending by type: '+groups.map(type=>type+': '+b.types[type]).join(' • ')+'. Unsynced ledger edits: '+b.dirtyTransactions+'. Run Sync Now then verify last sync. Do not clear local data.':'No pending rows currently detected.';
    }''')
put('main.js','      topSync.title=h.lastMs?', '''      if(syncBusy){topSync.textContent='Syncing…';topSync.className='top-sync-status warning';}
      topSync.title=h.lastMs?''')
css='''
/* v2.51.1 mobile safe area and read-only balance/sync diagnostics */
@media(max-width:959px){.app{padding-bottom:calc(120px + env(safe-area-inset-bottom))!important}.app main{padding-bottom:calc(110px + env(safe-area-inset-bottom))!important}.view.active{padding-bottom:calc(105px + env(safe-area-inset-bottom))!important}.sticky-save{bottom:calc(94px + env(safe-area-inset-bottom))!important}}
.ql-fund-details{margin:-3px 0 14px;border:1px solid #cbdcf6;background:rgba(255,255,255,.91);border-radius:17px;overflow:hidden}
.ql-fund-details summary{cursor:pointer;display:flex;justify-content:space-between;gap:7px;padding:11px 14px;font-size:12px;font-weight:800;color:#185da9}
.ql-fund-details summary small{font-size:10px;color:#667e9b}.ql-balance-breakdown{padding:0 13px 10px}
.ql-balance-line{display:flex;justify-content:space-between;gap:10px;padding:8px 3px;border-top:1px solid #e6eefb;font-size:12px;color:#30435e}.ql-balance-line strong{font-size:13px;color:#172b4b}.ql-balance-line .negative{color:#c02d33}.ql-balance-total{font-weight:900}
.ql-dash-sync-warning{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:13px;padding:10px 12px;border-radius:15px;background:#fff8e7;border:1px solid #f1d18f;color:#834d0b}.ql-dash-sync-warning strong,.ql-dash-sync-warning small{display:block}.ql-dash-sync-warning strong{font-size:12px}.ql-dash-sync-warning small{font-size:10px}.ql-dash-sync-warning button{border:0;border-radius:10px;padding:10px;background:#ffe9b6;color:#854d08;font-size:11px;font-weight:900;white-space:nowrap}
.ql-sync-breakdown{font-size:11px;line-height:1.65;padding:12px 14px;margin:10px 0;border:1px solid #d6e3f5;border-radius:14px;background:#f4f8ff;color:#294e7d;overflow-wrap:anywhere}
@media(max-width:390px){.ql-fund-details summary,.ql-dash-sync-warning{flex-wrap:wrap}}
@media(prefers-color-scheme:dark){.ql-fund-details{background:#1b2a40;border-color:#345077}.ql-fund-details summary,.ql-balance-line{color:#e1edfd}.ql-balance-line{border-color:#354761}.ql-balance-line strong{color:#fff}.ql-dash-sync-warning{background:#3a2a16;border-color:#6e5128;color:#ffe2a5}.ql-sync-breakdown{background:#1c3049;border-color:#375777;color:#d7e8ff}}
'''
p=assets/'premium-ui.css';p.write_text(p.read_text()+css)
paths=[assets/x for x in ('main.js','ledger-safety-core.js','index.html','compat-loader.js','service-worker.js','manifest.webmanifest','premium-ui.js','premium-ui.css','animations.js','animations.css')]
paths += [root/'app/build.gradle.kts',root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'package.json',root/'package-lock.json',root/'tests/v2_51_0_premium_ui_smoke.js']
for p in paths:
    if not p.exists():continue
    t=p.read_text().replace('2.51.0','2.51.1').replace('2-51-0','2-51-1')
    if p.name in ('build.gradle.kts','v2_51_0_premium_ui_smoke.js'):t=t.replace('25100','25101')
    p.write_text(t)
print('Applied read-only v2.51.1 safety patch; financial records and storage keys unchanged')
