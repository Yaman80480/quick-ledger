#!/usr/bin/env python3
"""Non-destructive UX and sync-observability patch for original YAMAN Quick Ledger.
Does not modify persistent schema, key names, transaction history, cloud rows, permissions.
"""
from pathlib import Path
import sys, shutil
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
assets=root/'app/src/main/assets'
src=Path(__file__).resolve().parent.parent/'studio253'

def replace_one(path,old,new):
    p=root/path
    txt=p.read_text()
    count=txt.count(old)
    if count!=1:
        raise RuntimeError('%s expected once, found %d: %s'%(path,count,old[:90]))
    p.write_text(txt.replace(old,new))

main='app/src/main/assets/main.js'
# Convert the huge per-person action grids to a single primary action + actions sheet.
replace_one(main,
'        <div class="supplier-card-actions supplier-actions-extended"><button data-supplier-purchase="${esc(s.id)}">+ Purchase</button>',
'        <div class="ql-party-quick"><button type="button" data-supplier-pay="${esc(s.id)}">Pay</button><button type="button" data-party-actions="supplier" aria-label="More actions for ${esc(s.name)}">⋯</button></div>\n        <div class="supplier-card-actions supplier-actions-extended ql-party-hidden-actions" hidden><button data-supplier-purchase="${esc(s.id)}">+ Purchase</button>')
replace_one(main,
'        <div class="customer-card-actions"><button data-customer-repair="${esc(c.id)}">+ Repair</button>',
'        <div class="ql-party-quick"><button type="button" data-customer-receive="${esc(c.id)}">Receive</button><button type="button" data-party-actions="customer" aria-label="More actions for ${esc(c.name)}">⋯</button></div>\n        <div class="customer-card-actions ql-party-hidden-actions" hidden><button data-customer-repair="${esc(c.id)}">+ Repair</button>')
# The old 'Synced' status was based on a timestamp and cached index. New status distinguishes unverified vs confirmed.
replace_one(main,
'  function pendingCloudBreakdown(){\n    hydrateCloudIndexFromState();',
'''  function pendingCloudBreakdown(){
    hydrateCloudIndexFromState();
    const indexVerified=Boolean(state.cloud.membership?.shop_id && state.cloud.recordIndexShopId===state.cloud.membership.shop_id && cloudRecordIndex.size && (state.cloud.lastSyncAt||state.cloud.lastIndexRepairAt));
''')
replace_one(main,
'    if(!state.cloud.membership?.shop_id)return {total:dirty.size,types:dirty.size?{ledgerTransactions:dirty.size}:{},dirtyTransactions:dirty.size};',
'    if(!state.cloud.membership?.shop_id)return {total:dirty.size,types:dirty.size?{ledgerTransactions:dirty.size}:{},dirtyTransactions:dirty.size,indexVerified:false};')
replace_one(main,
'      return {total,types,dirtyTransactions:dirty.size};\n    }catch(error){return {total:dirty.size,types:{ledgerTransactions:dirty.size},dirtyTransactions:dirty.size};}',
'      return {total,types,dirtyTransactions:dirty.size,indexVerified};\n    }catch{return {total:dirty.size,types:{ledgerTransactions:dirty.size},dirtyTransactions:dirty.size,indexVerified:false};}')
old="""    const hasSession=Boolean(state.cloud.session?.access_token),hasWorkspace=Boolean(state.cloud.membership?.shop_id),pending=pendingCloudRowCount(),conflicts=syncConflicts.length+(activeSyncConflict?1:0),revoked=isSyncDeviceRevoked(),lastMs=new Date(state.cloud.lastSyncAt||0).getTime(),ageHours=lastMs?Math.max(0,(Date.now()-lastMs)/3600000):null,lastMessage=String(state.cloud.lastMessage||''),error=/sync issue|failed|blocked/i.test(lastMessage),online=navigator.onLine!==false;
    let status='local',label='Local Only';
    if(hasSession&&hasWorkspace){status='healthy';label='Healthy';if(revoked||error){status='error';label=revoked?'Device Revoked':'Error';}else if(conflicts){status='error';label='Conflict';}else if(!online||pending||!lastMs||ageHours>24){status='warning';label=!online?'Offline Queue':pending?'Pending Sync':'Sync Stale';}}
    return{hasSession,hasWorkspace,pending,conflicts,revoked,lastMs,ageHours,lastMessage,error,online,status,label};"""
new="""    const breakdown=pendingCloudBreakdown();
    const hasSession=Boolean(state.cloud.session?.access_token),hasWorkspace=Boolean(state.cloud.membership?.shop_id),pending=breakdown.total,indexVerified=breakdown.indexVerified,conflicts=syncConflicts.length+(activeSyncConflict?1:0),revoked=isSyncDeviceRevoked(),lastMs=new Date(state.cloud.lastSyncAt||0).getTime(),ageHours=lastMs?Math.max(0,(Date.now()-lastMs)/3600000):null,lastMessage=String(state.cloud.lastMessage||''),error=/sync issue|failed|blocked/i.test(lastMessage)||Boolean(state.cloud.lastSyncErrorAt&&(!lastMs||new Date(state.cloud.lastSyncErrorAt).getTime()>lastMs)),online=navigator.onLine!==false;
    let status='local',label='Local Only';
    if(hasSession&&hasWorkspace){status='healthy';label='Healthy';if(revoked||error){status='error';label=revoked?'Device Revoked':'Sync Error';}else if(conflicts){status='error';label='Conflict';}else if(!online||!indexVerified||pending||!lastMs||ageHours>24){status='warning';label=!online?'Offline':!indexVerified?'Verify Cloud':pending?'Pending Sync':'Sync Stale';}}
    return{hasSession,hasWorkspace,pending,indexVerified,breakdown,conflicts,revoked,lastMs,ageHours,lastMessage,error,online,status,label};"""
replace_one(main,old,new)
replace_one(main,
"      topSync.textContent=h.status==='healthy'?'Synced':h.status==='warning'?(h.online?`${h.pending||''} Pending`.trim():'Offline'):h.status==='error'?(h.conflicts?'Conflict':'Sync Error'):'Local';",
"      topSync.textContent=syncBusy?'Syncing…':h.status==='healthy'?'Synced':h.status==='warning'?(!h.online?'Offline':!h.indexVerified?'Verify Cloud':h.pending?`${h.pending} Pending`:'Sync Stale'):h.status==='error'?(h.conflicts?'Conflict':'Sync Error'):'Local';")
replace_one(main,
"      const b=pendingCloudBreakdown(),groups=Object.keys(b.types).sort((x,y)=>b.types[y]-b.types[x]);\n      details.textContent=b.total?'Pending by type: '+groups.map(type=>type+': '+b.types[type]).join(' • ')+'. Unsynced ledger edits: '+b.dirtyTransactions+'. Run Sync Now then verify last sync. Do not clear local data.':'No pending rows currently detected.';",
"      const breakdown=pendingCloudBreakdown(),groups=Object.keys(breakdown.types).sort((x,y)=>breakdown.types[y]-breakdown.types[x]);\n      details.textContent=!breakdown.indexVerified?`Cloud index needs verification. ${breakdown.total} locally estimated row(s) are NOT confirmed failed uploads. ${breakdown.dirtyTransactions} dirty ledger edit(s). Tap Verify Cloud Index first, then Sync Now if necessary. Keep backups.`:breakdown.total?`Cloud index comparison: ${breakdown.total} row(s) need upload/verification (${groups.map(type=>`${type}: ${breakdown.types[type]}`).join(' • ')}). Dirty ledger edits: ${breakdown.dirtyTransactions}. Last sync: ${state.cloud.lastMessage||'not available'}. Do not clear local data.`:`Cloud index matches this device. Last verification: ${h.lastMs?new Date(h.lastMs).toLocaleString():'Not yet'}. No pending local rows detected.`;")
replace_one(main,
"    if($('#syncHealthPending'))$('#syncHealthPending').textContent=String(h.pending);",
"    if($('#syncHealthPending'))$('#syncHealthPending').textContent=h.indexVerified?String(h.pending):'Unverified';")
replace_one(main,
"    if($('#syncHealthDetail'))$('#syncHealthDetail').textContent=h.revoked?'Owner ne is device ka cloud access revoke kiya hai. Local data safe hai.':h.pending?`${h.pending} row(s) offline/pending queue mein hain. Internet aate hi sync retry hoga.`:(state.cloud.lastMessage||'Local mode');",
"    if($('#syncHealthDetail'))$('#syncHealthDetail').textContent=h.revoked?'Owner ne device ka cloud access revoke kiya hai.':!h.indexVerified?'Local index has not been verified against the current shop.':h.pending?`${h.pending} row(s) need upload/verification. Local records untouched.`:(state.cloud.lastMessage||'Local mode');")
# Make Repair Sync Index a true verified read-only fetch, protecting against truncated cloud responses.
replace_one(main,
"const rows=await pullCloudRowsFresh();cloudRecordIndex=new Map((rows||[]).map(row=>[`${row.record_type}\\u0000${row.record_id}`,row]));",
"const rows=await pullCloudRowsFresh();const remote=await cloudSyncStatus();const expected=num(remote?.totalRows);if(expected&&(rows||[]).length!==expected)throw new Error(`Remote count mismatch ${rows.length}/${expected}; index not replaced`);cloudRecordIndex=new Map((rows||[]).map(row=>[`${row.record_type}\\u0000${row.record_id}`,row]));")
# Patch dashboard warning count wording (there are two render paths: do not modify count calculations).
replace_one(main,
"if(notice){const h=syncHealthSummary(),show=h.hasWorkspace&&h.pending>0;notice.classList.toggle('hidden',!show);const n=$('#dashPendingSyncCount');if(show&&n)n.textContent=h.pending+' cloud row(s) pending';}",
"if(notice){const h=syncHealthSummary(),show=h.hasWorkspace&&h.pending>0;notice.classList.toggle('hidden',!show);const n=$('#dashPendingSyncCount');if(show&&n)n.textContent=h.indexVerified?`${h.pending} row(s) need verification`:`${h.pending} unverified local row(s)`;}")
# Insert safe diagnostics action buttons and modal; no ledger mutation or automatic edit.
html='app/src/main/assets/index.html'
replace_one(html,
'          <div class="form-grid two"><button id="scanDuplicatesBtn" class="secondary-btn" type="button">Scan Duplicate Entries</button><button id="repairSyncIndexBtn" class="secondary-btn" type="button">Repair Sync Index</button></div>',
'''          <div class="ql-cloud-tools">
            <button id="repairSyncIndexBtn" class="secondary-btn" type="button">Verify Cloud Index (read-only)</button>
            <button id="syncNowSecondaryBtn" class="primary-btn" type="button">Retry Safe Sync</button>
            <button id="scanDuplicatesBtn" class="secondary-btn" type="button">Scan Duplicate Entries</button>
          </div>
          <p class="ql-sync-safety-note">Verification fetches cloud metadata without changing your transactions. Sync never deletes unverified local entries. Export backup before restoring on another device.</p>''')
replace_one(main,
"    $('#repairSyncIndexBtn')?.addEventListener('click',repairSyncIndex);",
"    $('#repairSyncIndexBtn')?.addEventListener('click',repairSyncIndex);\n    $('#syncNowSecondaryBtn')?.addEventListener('click',()=>syncNow(false));")
# Ledger: reduce overwhelming actions; existing button IDs and event listeners remain stable.
replace_one(html,
'        <button id="customerReceiveItemBtn" class="secondary-btn" type="button">Receive Item / Stock</button>',
'        <details class="ql-ledger-options"><summary>Other customer actions</summary><div class="ql-ledger-options-grid"><button id="customerReceiveItemBtn" class="secondary-btn" type="button">Receive Item / Stock</button>')
replace_one(html,
'        <button id="customerEditBtn" class="secondary-btn" type="button">Edit</button>\n      </div>\n      <div class="section-head"><h2>Complete Ledger History</h2></div>',
'        <button id="customerEditBtn" class="secondary-btn" type="button">Edit</button></div></details>\n      </div>\n      <div class="section-head"><h2>Complete Ledger History</h2></div>')
# Version update exactly; do not alter persistence identifiers or schema. 
files=['app/build.gradle.kts','package.json','package-lock.json',
       'app/src/main/assets/main.js','app/src/main/assets/index.html',
       'app/src/main/assets/ledger-safety-core.js','app/src/main/assets/compat-loader.js',
       'app/src/main/assets/manifest.webmanifest','app/src/main/assets/service-worker.js',
       'app/src/main/assets/premium-ui.js','app/src/main/assets/premium-ui.css',
       'app/src/main/assets/studio-252.js','app/src/main/assets/studio-252.css',
       'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java']
for f in files:
    p=root/f
    txt=p.read_text().replace('2.52.0','2.53.0')
    if f.endswith('build.gradle.kts'):
        txt=txt.replace('versionCode = 25200','versionCode = 25300')
        assert 'versionCode = 25300' in txt
    if f.endswith('service-worker.js'):
        txt=txt.replace('quick-ledger-v2-52-0-studio','quick-ledger-v2-53-0-studio')
        txt=txt.replace('"./studio-252.js",','"./studio-252.js", "./studio-253.js", "./studio-253.css",')
    p.write_text(txt)
# Additional compatibility, small-screen UI and protected action sheet.
for name in ['studio-253.css','studio-253.js']:
    shutil.copyfile(src/name,assets/name)
replace_one(html,
'<link rel="stylesheet" href="studio-252.css?v=2.53.0" />',
'<link rel="stylesheet" href="studio-252.css?v=2.53.0" />\n  <link rel="stylesheet" href="studio-253.css?v=2.53.0" />')
replace_one(html,
'<script src="studio-252.js?v=2.53.0"></script>',
'<script src="studio-252.js?v=2.53.0"></script>\n  <script src="studio-253.js?v=2.53.0"></script>')
# Exact version badge not hardcoded on every screen; old native version still gets new metadata.
replace_one(html,'STUDIO v2.53.0','STUDIO PRO v2.53.0')
for test in ['v2_53_0_ui_smoke.js','v2_53_0_party_action_ui.js']:
    shutil.copyfile(src/test,root/'tests'/test)
print('v2.53.0 UI/sync patch applied; no ledger record or storage-key modification')