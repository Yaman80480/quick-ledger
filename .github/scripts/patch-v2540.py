#!/usr/bin/env python3
"""Quick Ledger v2.54.0: conservative sync audit and cursor safety.

No writes to any user ledger record; metadata-only sync status behavior.
"""
from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
assets=root/'app/src/main/assets'
p=assets/'main.js'
s=p.read_text()

def once(old,new):
 global s
 n=s.count(old)
 if n!=1: raise RuntimeError(f'Expected 1, found {n} for '+old[:100])
 s=s.replace(old,new)

# The v2.53 verification flag wrongly trusted any past sync and cached index as proof.
once('const indexVerified=Boolean(state.cloud.membership?.shop_id && state.cloud.recordIndexShopId===state.cloud.membership.shop_id && cloudRecordIndex.size && (state.cloud.lastSyncAt||state.cloud.lastIndexRepairAt));',
"const indexVerified=Boolean(state.cloud.membership?.shop_id && state.cloud.recordIndexShopId===state.cloud.membership.shop_id && state.cloud.lastVerifiedIndexShopId===state.cloud.membership.shop_id && state.cloud.lastVerifiedIndexAt && Number(state.cloud.lastVerifiedIndexRows)===cloudRecordIndex.size && cloudRecordIndex.size>0);")

# Label candidate local differences as estimates, not confirmed failed uploads.
once("label=!online?'Offline':!indexVerified?'Verify Cloud':pending?'Pending Sync':'Sync Stale';",
"label=!online?'Offline':!indexVerified?'Verify Cloud':state.cloud.forceFullSyncAfterIndexCheck?'Full Sync Needed':pending?'Review Local Changes':'Sync Stale';")
once("else if(!online||!indexVerified||pending||!lastMs||ageHours>24)",
"else if(!online||!indexVerified||state.cloud.forceFullSyncAfterIndexCheck||pending||!lastMs||ageHours>24)")
once('h.pending?`${h.pending} Pending`', 'h.pending?`Review ${h.pending}`')
once("if(show&&n)n.textContent=h.indexVerified?`${h.pending} row(s) need verification`:`${h.pending} unverified local row(s)`;",
"if(show&&n)n.textContent=h.indexVerified?`${h.pending} local change candidate(s) — not confirmed failed uploads`:`${h.pending} unverified local comparison(s)`;")
once("if($('#syncHealthPending'))$('#syncHealthPending').textContent=h.indexVerified?String(h.pending):'Unverified';",
"if($('#syncHealthPending'))$('#syncHealthPending').textContent=h.indexVerified?`${h.pending} review`:'Not verified';")
old="details.textContent=!breakdown.indexVerified?`Cloud index needs verification. ${breakdown.total} locally estimated row(s) are NOT confirmed failed uploads. ${breakdown.dirtyTransactions} dirty ledger edit(s). Tap Verify Cloud Index first, then Sync Now if necessary. Keep backups.`:breakdown.total?`Cloud index comparison: ${breakdown.total} row(s) need upload/verification (${groups.map(type=>`${type}: ${breakdown.types[type]}`).join(' • ')}). Dirty ledger edits: ${breakdown.dirtyTransactions}. Last sync: ${state.cloud.lastMessage||'not available'}. Do not clear local data.`:`Cloud index matches this device. Last verification: ${h.lastMs?new Date(h.lastMs).toLocaleString():'Not yet'}. No pending local rows detected.`;"
new="details.textContent=!breakdown.indexVerified?`Cloud index NOT verified. ${breakdown.total} estimated local differences are NOT confirmed failed uploads. ${breakdown.dirtyTransactions} dirty ledger edit(s). Verify Cloud Index first; never clear your local data.`:breakdown.total?`Cloud index verified: ${state.cloud.lastVerifiedIndexRows} server rows as of ${new Date(state.cloud.lastVerifiedIndexAt).toLocaleString()}. ${breakdown.total} local change candidates (${groups.map(type=>`${type}: ${breakdown.types[type]}`).join(' • ')}); these are NOT automatically confirmed failures. ${breakdown.dirtyTransactions} ledger edit(s) explicitly dirty.${state.cloud.forceFullSyncAfterIndexCheck?' A full safe merge is required after read-only verification.':''}`:`Cloud index checked: ${state.cloud.lastVerifiedIndexRows} server rows as of ${new Date(state.cloud.lastVerifiedIndexAt).toLocaleString()}. ${breakdown.dirtyTransactions} dirty ledger edits. No locally newer candidates found.`;"
once(old,new)
once("qlDiagVerification: h.indexVerified?'Verified against this workspace':'Not verified against cloud',",
"qlDiagVerification: h.indexVerified?`${state.cloud.lastVerifiedIndexRows} server rows • ${new Date(state.cloud.lastVerifiedIndexAt).toLocaleString()}`:'Not verified against live cloud',")
once("qlDiagPending: h.indexVerified?String(h.pending):'Unverified (local estimate: '+h.pending+')',",
"qlDiagPending: `${h.pending} estimated local change candidates (not confirmed failed uploads)`,")
once("if($('#syncHealthDetail'))$('#syncHealthDetail').textContent=h.revoked?'Owner ne device ka cloud access revoke kiya hai.':!h.indexVerified?'Local index has not been verified against the current shop.':h.pending?`${h.pending} row(s) need upload/verification. Local records untouched.`:(state.cloud.lastMessage||'Local mode');",
"if($('#syncHealthDetail'))$('#syncHealthDetail').textContent=h.revoked?'Owner ne device ka cloud access revoke kiya hai.':!h.indexVerified?'Cloud index has not been verified against this shop.':state.cloud.forceFullSyncAfterIndexCheck?'Index checked; run full Sync Now to reconcile this device safely.':h.pending?`${h.pending} estimated differences require review; not confirmed failed uploads.`:(state.cloud.lastMessage||'Local mode');")

# Critical safety: read-only Verify Cloud Index must not advance pull cursor! Doing so can skip remote entries later.
old='const expected=num(remote?.totalRows);if(expected&&(rows||[]).length!==expected)throw new Error(`Remote count mismatch ${rows.length}/${expected}; index not replaced`);'
new="const expected=Number(remote?.totalRows);if(!Number.isSafeInteger(expected)||expected<0)throw new Error('Cloud manifest unavailable; index verification not recorded');if((rows||[]).length!==expected)throw new Error(`Remote count mismatch ${rows.length}/${expected}; index not replaced`);"
once(old,new)
old='state.cloud.lastIndexRepairAt=nowIso();advancePullCursor(rows||[]);persistCloudIndex();saveState();renderSync();toast(`Sync index rebuilt • ${rows.length} cloud row(s)`,\'good\');'
new="state.cloud.lastIndexRepairAt=nowIso();state.cloud.lastVerifiedIndexAt=state.cloud.lastIndexRepairAt;state.cloud.lastVerifiedIndexShopId=state.cloud.membership.shop_id;state.cloud.lastVerifiedIndexRows=rows.length;state.cloud.forceFullSyncAfterIndexCheck=true;persistCloudIndex();saveState();renderSync();toast(`Verified ${rows.length} cloud rows (read-only). Run full Sync Now to merge.`, 'good');"
once(old,new)

# Keep verification provenance tied to an actual full cloud download, not a stale cache.
start=s.index('  async function fetchCloudRecords(')
end=s.index('  // v2.50.0: delta pull',start)
section=s[start:end]
old='    advancePullCursor(rows || []);\n    persistCloudIndex();\n    return rows || [];'
new='''    advancePullCursor(rows || []);
    state.cloud.lastVerifiedIndexAt=nowIso();
    state.cloud.lastVerifiedIndexShopId=state.cloud.membership?.shop_id||'';
    state.cloud.lastVerifiedIndexRows=cloudRecordIndex.size;
    persistCloudIndex();
    return rows || [];'''
assert section.count(old)==1
s=s[:start]+section.replace(old,new)+s[end:]

# After a read-only refresh, never run an incremental sync: it may skip yet-unmerged cloud records.
once('deltaMode = Boolean(quiet && hasBase && !backupDue);',
'deltaMode = Boolean(quiet && hasBase && !backupDue && !state.cloud.forceFullSyncAfterIndexCheck);')
once('      state.cloud.lastSyncAt = syncedAt;\n      state.cloud.lastSyncErrorAt',
'      state.cloud.lastSyncAt = syncedAt;\n      state.cloud.forceFullSyncAfterIndexCheck=false;\n      state.cloud.lastSyncErrorAt')
once('state.cloud.recordIndex = null; state.cloud.pullCursor = null; cloudRecordIndex = new Map(); cloudIndexHydrated = true;',
"state.cloud.recordIndex = null; state.cloud.pullCursor = null; state.cloud.lastVerifiedIndexAt=''; state.cloud.lastVerifiedIndexRows=0; cloudRecordIndex = new Map(); cloudIndexHydrated = true;")

p.write_text(s)

# Report read-only live manifest next to local estimates: never count cached data as fresh server proof.
html=assets/'index.html'
h=html.read_text()
marker='<div class="ql-sync-breakdown" id="syncPendingBreakdown" aria-live="polite"></div>'
assert h.count(marker)==1
h=h.replace(marker,marker+'\n          <p class="ql-sync-manifest-note">Cloud record count is checked read-only against the server manifest. Local differences and confirmed failed uploads are not the same.</p>')
html.write_text(h)

# Bump only current product version; keep schema, app ID, offline keys, and financial data intact.
for p in list(assets.iterdir())+[root/'app/build.gradle.kts',root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'package.json',root/'package-lock.json']:
 if not p.is_file() or p.suffix not in ('.js','.css','.html','.json','.webmanifest','.kts','.java'):
  continue
 t=p.read_text()
 t=t.replace('2.53.2','2.54.0')
 if p.name=='build.gradle.kts':
  assert 'versionCode = 25302' in t
  t=t.replace('versionCode = 25302','versionCode = 25400')
 p.write_text(t)
print('v2.54.0 Cloud Sync Audit UI and safe pull-cursor patch applied; financial records untouched.')