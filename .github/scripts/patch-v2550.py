#!/usr/bin/env python3
"""Apply v2.55.0 non-destructive backup inspection + multi-device observability.
No database writes; no ledger/schema/storage-key changes; signing keys never exported.
"""
from pathlib import Path
import sys, json
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
assets=root/'app/src/main/assets'
main=assets/'main.js'; index=assets/'index.html'
s=main.read_text(); h=index.read_text()

def replace_once(text, needle, replacement, label):
    if text.count(needle)!=1: raise RuntimeError(f'{label}: expected one occurrence, found {text.count(needle)}')
    return text.replace(needle,replacement,1)

# One compact, clearly scoped read-only diagnostics surface.
h=replace_once(h,
'''          <button class="secondary-btn" id="backupBtn">Export Verified JSON Backup</button>''',
'''          <button class="secondary-btn" id="backupBtn">Export Verified JSON Backup</button>
          <div class="ql255-backup-audit">
            <strong>Check an existing backup (read-only)</strong>
            <p>Backup file ka SHA-256, structure aur record count verify karein. Existing ledger ko touch nahi karega.</p>
            <label class="file-btn">Choose JSON to Verify<input id="backupInspectInput" type="file" accept=".json,application/json" /></label>
            <div id="backupInspectResult" role="status" aria-live="polite" class="ql255-audit-result">No file checked.</div>
          </div>
          <div id="backupFreshnessWarning" class="ql255-audit-note" role="status"></div>''','backup file checker')
h=replace_once(h,
'''          <div id="syncDeviceList" class="sync-device-list"></div>''',
'''          <div id="deviceConsistencyStatus" class="ql255-audit-note" role="status">Device counts are last-reported snapshots, not a proof of identical records.</div>
          <div id="syncDeviceList" class="sync-device-list"></div>
          <details class="ql255-sync-history"><summary>Sync error history <span>(this device only)</span></summary>
            <div id="ql255SyncErrorHistory" role="status">No recorded sync errors.</div>
          </details>''','device status')

# Read-only file checksum verification; never calls any restore/edit function.
needle='''  async function performExportBackup(options = {}) {'''
addition='''  async function inspectExistingBackupFile(event){
    const input=event.target, file=input.files?.[0], out=$('#backupInspectResult');
    if(!file||!out)return;
    out.className='ql255-audit-result';out.textContent='Checking JSON backup integrity…';
    try{
      if(file.size>50*1024*1024)throw new Error('File larger than 50MB — inspect on a trusted computer');
      const envelope=JSON.parse(await file.text());
      if(envelope.app!=='Quick Ledger'||!envelope.data)throw new Error('Not a supported Quick Ledger export envelope');
      if(envelope.secretsIncluded!==false)throw new Error('Backup secret-exclusion flag missing');
      const snapshot=envelope.data;
      if(!Array.isArray(snapshot.transactions)||!Array.isArray(snapshot.accounts)||!Array.isArray(snapshot.suppliers)||!Array.isArray(snapshot.customers))throw new Error('Required ledger collections missing');
      const expected=String(envelope.integrity?.value||'');
      if(!expected)throw new Error('This file has no integrity hash: cannot verify automatically');
      if(!/^[a-f0-9]{64}$/i.test(expected)&&!/^fallback-[a-f0-9]+$/i.test(expected))throw new Error('Unknown backup hash format');
      const computed=expected.startsWith('fallback-')?legacyBackupHash(JSON.stringify(snapshot)):await hashText(JSON.stringify(snapshot));
      if(computed!==expected)throw new Error('Checksum mismatch — backup may be incomplete or altered');
      const count=recordCount(snapshot);
      if(!Number.isSafeInteger(envelope.recordCount)||envelope.recordCount!==count)throw new Error('Record-count mismatch');
      const counted=workspaceRecordCounts(snapshot);
      if(envelope.recordCounts&&Object.keys(counted).some(k=>Number(envelope.recordCounts[k])!==counted[k]))throw new Error('Collection-count mismatch');
      out.className='ql255-audit-result ql255-audit-pass';
      out.textContent='VERIFIED FILE • '+count+' records • Exported '+String(envelope.exportedAt||'unknown')+' • '+String(file.name||'backup.json')+'. Inspection does not restore data or prove it includes newer edits.';
    }catch(error){out.className='ql255-audit-result ql255-audit-fail';out.textContent='NOT VERIFIED • '+String(error?.message||error).slice(0,250);}
    finally{input.value='';}
  }
  function backupFreshnessInfo(){
    const saved=String(state.settings.lastBackupAt||''),at=new Date(saved).getTime();
    if(!state.settings.lastBackupVerified||!at)return 'No locally verified backup recorded. Export one before changing devices.';
    const ageHours=Math.max(0,(Date.now()-at)/3600000);
    const dataKeys=['transactions','accounts','suppliers','customers','inventoryItems','cashClosings','mobileDevices'];
    const changed=dataKeys.some(key=>(state[key]||[]).some(row=>new Date(row.updatedAt||row.createdAt||0).getTime()>at));
    if(changed)return 'Backup was verified when exported, but some records changed afterward. Export a new backup.';
    if(ageHours>24)return 'Backup verified '+Math.floor(ageHours/24)+' day(s) ago. Consider exporting a fresh backup.';
    return 'Last backup saved with read-back verification. It is not a guarantee of cloud-device consistency.';
  }
'''
s=replace_once(s,needle,addition+needle,'backup inspector functions')
s=replace_once(s,
'''    $('#backupBtn').addEventListener('click', exportBackup);''',
'''    $('#backupBtn').addEventListener('click', exportBackup);
    $('#backupInspectInput')?.addEventListener('change',inspectExistingBackupFile);''','backup inspector binding')
s=replace_once(s,
'''    $('#lastBackupDetail').textContent = state.settings.lastBackupAt ? `${state.settings.lastBackupStatus || 'Verified'} • ${num(state.settings.lastBackupRecords)} records` : 'No verified backup exported yet';''',
'''    $('#lastBackupDetail').textContent = state.settings.lastBackupAt ? `${state.settings.lastBackupStatus || 'Verified'} • ${num(state.settings.lastBackupRecords)} records` : 'No verified backup exported yet';
    if($('#backupFreshnessWarning'))$('#backupFreshnessWarning').textContent=backupFreshnessInfo();''','backup freshness render')

# Track last-reported per-device data counts (non-sensitive, non-authoritative). No merge logic change.
s=replace_once(s,
'''    add('syncClients', syncDeviceId(), { id: syncDeviceId(), appVersion: CFG.version, deviceLabel: syncDeviceLabel(), actor: currentActor(), role: normalizeRole(state.cloud.membership?.role), userAgent: String(navigator.userAgent || '').slice(0, 500), lastSeenAt: deviceStamp, updatedAt: deviceStamp });''',
'''    add('syncClients', syncDeviceId(), { id: syncDeviceId(), appVersion: CFG.version, deviceLabel: syncDeviceLabel(), actor: currentActor(), role: normalizeRole(state.cloud.membership?.role), userAgent: String(navigator.userAgent || '').slice(0, 500), lastSeenAt: deviceStamp, updatedAt: deviceStamp,
      recordCounts: {transactions:activeTransactions().length, customers:activeCustomers().length, suppliers:activeSuppliers().length, inventory:activeInventoryItems().length} });''','sync client metadata')

needle='''  function renderDeviceManagement(){'''
addition='''  function deviceCountLabel(info){
    const c=info?.recordCounts;
    return c&&['transactions','customers','suppliers','inventory'].every(k=>Number.isSafeInteger(c[k])&&c[k]>=0)
      ? [c.transactions+' tx',c.customers+' customers',c.suppliers+' suppliers',c.inventory+' stock'].join(' • '):'No last-reported counts (older app)';
  }
  function renderDeviceConsistencyInfo(rows){
    const status=$('#deviceConsistencyStatus');if(!status)return;
    const others=rows.filter(d=>String(d.id)!==String(syncDeviceId())&&d.recordCounts);
    const current={recordCounts:{transactions:activeTransactions().length,customers:activeCustomers().length,suppliers:activeSuppliers().length,inventory:activeInventoryItems().length}};
    const mismatches=others.filter(d=>['transactions','customers','suppliers','inventory'].some(k=>d.recordCounts?.[k]!==current.recordCounts[k]));
    status.textContent=!others.length?'Other devices have not reported comparable counts. Run Sync Now on each device.':mismatches.length?mismatches.length+' device(s) have different last-reported counts. Sync each device and compare again; no records have been modified.':'Last-reported counts match on '+others.length+' other device(s). This does NOT prove row-level equality; compare after both devices sync.';
  }
  function renderSyncErrorHistory(){
    const box=$('#ql255SyncErrorHistory');if(!box)return;
    const rows=Array.isArray(state.cloud.syncErrorHistory)?state.cloud.syncErrorHistory:[];
    const lastOk=new Date(state.cloud.lastSyncAt||0).getTime();
    box.innerHTML=rows.length?rows.slice(0,10).map(row=>'<p><strong>'+esc(new Date(row.at).toLocaleString())+'</strong> · '+esc(String(row.message||'unknown').slice(0,220))+(lastOk>new Date(row.at).getTime()?' <small>(later sync succeeded)</small>':'')+'</p>').join(''):'<p>No sync errors recorded on this device.</p>';
  }
'''
s=replace_once(s,needle,addition+needle,'device helper functions')
s=replace_once(s,
'''    box.innerHTML=rows.length?rows.map(d=>{const id=String(d.id||''),isCurrent=id===String(current),isRevoked=revoked.has(id),canManage=normalizeRole(state.cloud.membership?.role)==='owner'&&!isCurrent;return `<article class="device-row ${isRevoked?'revoked-device':''}"><div><strong>${esc(d.deviceLabel||'Connected device')} ${isCurrent?'<span class="tx-status synced">THIS DEVICE</span>':''}</strong><small>${esc([d.actor||'',d.role||'',d.appVersion?`v${d.appVersion}`:'',d.lastSeenAt?`Last seen ${new Date(d.lastSeenAt).toLocaleString()}`:''].filter(Boolean).join(' • '))}</small></div><div>${isRevoked?'<span class="health-badge error">Revoked</span>':'<span class="health-badge healthy">Active</span>'}${canManage?`<button type="button" class="secondary-btn small" data-sync-device-toggle="${esc(id)}" data-revoked="${isRevoked?'1':'0'}">${isRevoked?'Re-enable':'Revoke'}</button>`:''}</div></article>`;}).join(''):emptyHtml('Sync ke baad connected devices yahan show honge.');''',
'''    box.innerHTML=rows.length?rows.map(d=>{const id=String(d.id||''),isCurrent=id===String(current),isRevoked=revoked.has(id),canManage=normalizeRole(state.cloud.membership?.role)==='owner'&&!isCurrent;return `<article class="device-row ${isRevoked?'revoked-device':''}"><div><strong>${esc(d.deviceLabel||'Connected device')} ${isCurrent?'<span class="tx-status synced">THIS DEVICE</span>':''}</strong><small>${esc([d.actor||'',d.role||'',d.appVersion?`v${d.appVersion}`:'',d.lastSeenAt?`Last seen ${new Date(d.lastSeenAt).toLocaleString()}`:''].filter(Boolean).join(' • '))}</small><small class="ql255-device-counts">${esc(isCurrent?deviceCountLabel({recordCounts:{transactions:activeTransactions().length,customers:activeCustomers().length,suppliers:activeSuppliers().length,inventory:activeInventoryItems().length}}):deviceCountLabel(d))}</small></div><div>${isRevoked?'<span class="health-badge error">Revoked</span>':'<span class="health-badge healthy">Active</span>'}${canManage?`<button type="button" class="secondary-btn small" data-sync-device-toggle="${esc(id)}" data-revoked="${isRevoked?'1':'0'}">${isRevoked?'Re-enable':'Revoke'}</button>`:''}</div></article>`;}).join(''):emptyHtml('Sync ke baad connected devices yahan show honge.');
    renderDeviceConsistencyInfo(rows);''','device rendered rows')
# Render log while sync pane renders, no direct DB updates.
s=replace_once(s,
'''    renderSyncHealthDashboard();''',
'''    renderSyncHealthDashboard();renderSyncErrorHistory();''','sync render log')

needle="      state.cloud.lastSyncErrorAt=nowIso(); state.cloud.lastSyncError=String(error.message||error);"
replacement="""      state.cloud.lastSyncErrorAt=nowIso(); state.cloud.lastSyncError=String(error.message||error);
      const logMessage=String(error?.message||error).replace(/Bearer\\s+[^\\s]+/gi,'Bearer [redacted]').replace(/eyJ[A-Za-z0-9_-]{32,}/g,'[redacted token]').slice(0,240);
      state.cloud.syncErrorHistory=[{at:state.cloud.lastSyncErrorAt,message:logMessage},...(Array.isArray(state.cloud.syncErrorHistory)?state.cloud.syncErrorHistory:[])].slice(0,12);"""
s=replace_once(s,needle,replacement,'sync error append')

# New visible status in the existing account diagnostics, no mutation.
s=replace_once(s,
'''      qlDiagBackup: state.settings.lastBackupVerified?'Local backup verified':'Local backup not verified',''',
'''      qlDiagBackup: state.settings.lastBackupVerified?'Backup read-back verified at export • '+(state.settings.lastBackupAt?new Date(state.settings.lastBackupAt).toLocaleString():'unknown'):'Local backup not verified',''','backup diagnostic transparency')

# Version identifiers and cache busting; preserve package and old storage keys.
for p in assets.rglob('*'):
    if p.is_file() and p.suffix in ('.js','.html','.css','.json','.webmanifest') and p.name!='main.legacy.js':
        content=(s if p==main else h if p==index else p.read_text()).replace('2.54.0','2.55.0')
        p.write_text(content)
for p in [root/'app/build.gradle.kts',root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'package.json',root/'package-lock.json']:
    if p.exists():
        v=p.read_text().replace('2.54.0','2.55.0')
        if p.name=='build.gradle.kts':
            if 'versionCode = 25400' not in v:raise RuntimeError('Gradle version code unexpectedly changed')
            v=v.replace('versionCode = 25400','versionCode = 25500')
        p.write_text(v)
css='''
/* v2.55: backed-up-file inspection and last-reported device diagnostics. */
.ql255-backup-audit{padding:14px;margin:12px 0;border:1px solid #ccdfd6;border-radius:14px;background:#f5fbf8;display:grid;gap:8px;color:#174b3d}
.ql255-backup-audit strong{font-size:14px}.ql255-backup-audit p{font-size:12px;margin:0;line-height:1.5;color:#536962}
.ql255-audit-result{padding:10px;border-radius:10px;background:white;border:1px solid #d7e7df;line-height:1.5;font-size:12px;overflow-wrap:anywhere}
.ql255-audit-pass{background:#e7fbf0;color:#116a43;border-color:#b0e0c3}.ql255-audit-fail{background:#fff2f2;color:#9b2b2b;border-color:#e9b6b6}
.ql255-audit-note{padding:10px 12px;border-radius:12px;border:1px solid #d6e3e0;background:#f7faf9;margin:12px 0;font-size:12px;line-height:1.5;color:#365b52}
.ql255-device-counts{display:block;margin-top:5px;font-weight:600;color:#236e5c}
.ql255-sync-history{border:1px solid #d6e3e0;border-radius:13px;background:#fff;margin:13px 0;padding:11px 13px;font-size:12px;overflow-wrap:anywhere}
.ql255-sync-history summary{cursor:pointer;font-weight:750;color:#195745;display:flex;justify-content:space-between;gap:12px}
.ql255-sync-history summary span{font-size:11px;color:#71877e;font-weight:400}
.ql255-sync-history p{padding:8px 0;border-bottom:1px solid #e6eeeb;line-height:1.45;margin:0}
'''
(assets/'studio-255.css').write_text(css)
index.write_text(index.read_text().replace('<link rel="stylesheet" href="studio-2532.css?v=2.55.0" />','<link rel="stylesheet" href="studio-2532.css?v=2.55.0" />\n  <link rel="stylesheet" href="studio-255.css?v=2.55.0" />'))
print('v2.55.0 patch applied: read-only backup inspection, device snapshot counts, bounded local sync errors; no financial writes')