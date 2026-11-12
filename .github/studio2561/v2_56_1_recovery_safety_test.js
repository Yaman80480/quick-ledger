'use strict';
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const fs=require('node:fs');
const path=require('node:path');
const {verifyEnvelope,compareSnapshots,deviceFreshness,uniqueIdProblems,activeCounts}=require('../app/src/main/assets/recovery-256.js');
const root=path.resolve(__dirname,'..');
const main=fs.readFileSync(path.join(root,'app/src/main/assets/main.js'),'utf8');
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle.kts'),'utf8');
const core=fs.readFileSync(path.join(root,'app/src/main/assets/ledger-safety-core.js'),'utf8');
let pass=0;
function check(v,why){assert.ok(v,why); pass++; console.log('PASS',why);}
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');
const blank=()=>({transactions:[],accounts:[],customers:[],suppliers:[],cashClosings:[],inventoryItems:[],historicalSummaries:[],purchaseReminders:[],mobileDevices:[],stickerTemplates:[],auditArchive:[]});
function envelope(data){return {app:'Quick Ledger',version:'2.55.0',schemaVersion:9,exportedAt:'2026-11-12T10:00:00.000Z',recordCount:Object.keys(data).reduce((n,k)=>n+data[k].length,0),recordCounts:activeCounts(data),secretsIncluded:false,integrity:{algorithm:'SHA-256',value:hash(JSON.stringify(data))},data};}
async function rejected(data,reason){try{await verifyEnvelope(data,async s=>hash(s));assert.fail('Should reject '+reason);}catch(e){if(e.name==='AssertionError')throw e; check(Boolean(e.message),reason);}}
(async()=>{
 check(gradle.includes('versionCode = 25601')&&gradle.includes('versionName = "2.56.1"'),'Android package version incremented');
 check(gradle.includes('applicationId = "com.yamangsm.qledger.app"'),'App ID preserved');
 check(main.includes("storageKey: 'yaman.quickledger.v1'"),'Storage key preserved');
 check(main.includes("version: '2.56.1'")&&core.includes("VERSION = '2.56.1'"),'JavaScript versions aligned');
 check(html.includes('id="recoveryDrillInput"')&&html.includes('recovery-256.js?v=2.56.1'),'Recovery drill and module loaded before app');
 check(main.includes("addEventListener('change',runRecoveryDrill)"),'Recovery drill input is wired');
 check(main.includes('RECOVERY.verifyEnvelope(parsed,hashText)'),'Modern signed restores validate counts and checksum before preview');
 check(main.includes('RECOVERY.uniqueIdProblems(selectedWorkspace)'),'Duplicate backup IDs blocked before restore');
 check(main.includes('RECOVERY.deviceFreshness(rows,syncDeviceId(),Date.now(),24)'),'Stale device snapshots separated from fresh devices');
 let backup=blank();backup.accounts=[{id:'bank'},{id:'cash'}];backup.transactions=[{id:'tx-1',updatedAt:'2026-11-12T09:00:00Z',amount:123},{id:'tx-2',updatedAt:'2026-11-12T11:00:00Z',amount:456}];
 const e=envelope(backup);
 const info=await verifyEnvelope(e,async s=>hash(s));check(info.count===4,'Correct SHA-256 envelope accepted');
 const tampered=structuredClone(e);tampered.data.transactions[0].amount=999;await rejected(tampered,'Altered amount rejected');
 const mismatch=structuredClone(e);mismatch.recordCount--;await rejected(mismatch,'Wrong total count rejected');
 const coll=structuredClone(e);coll.recordCounts.transactions=0;await rejected(coll,'Wrong active transaction count rejected');
 const duplicate=structuredClone(e);duplicate.data.transactions.push({...duplicate.data.transactions[0]});duplicate.recordCount++;duplicate.recordCounts.transactions++;duplicate.integrity.value=hash(JSON.stringify(duplicate.data));await rejected(duplicate,'Duplicate transaction ID rejected even with valid hash');
 const unsigned=structuredClone(e);delete unsigned.integrity;await rejected(unsigned,'Unsigned envelope cannot pass read-only verified drill');
 const current=blank();current.accounts=[{id:'bank'},{id:'cash'}];current.transactions=[{id:'tx-1',updatedAt:'2026-11-12T12:00:00Z',amount:150},{id:'tx-3',updatedAt:'2026-11-12T07:00:00Z',amount:75}];
 const report=compareSnapshots(current,backup);check(report.totals.onlyInBackup===1&&report.totals.onlyOnDevice===1&&report.totals.deviceNewer===1,'No mutation; backup-only/device-only/newer reports correct');
 check(current.transactions[0].amount===150&&backup.transactions[0].amount===123,'Read-only comparison did not mutate ledger');
 const now=Date.parse('2026-11-12T17:00:00Z');
 const devices=deviceFreshness([{id:'here',lastSeenAt:new Date(now).toISOString()},{id:'fresh',lastSeenAt:new Date(now-3600000).toISOString(),recordCounts:{transactions:2,customers:3,suppliers:4,inventory:5}},{id:'stale',lastSeenAt:new Date(now-26*3600000).toISOString(),recordCounts:{transactions:2,customers:3,suppliers:4,inventory:5}},{id:'older'}],'here',now,24);
 check(devices.length===3&&devices[0].fresh&&devices[0].hasCounts&&!devices[1].fresh&&!devices[2].fresh,'Only recently-seen devices are comparable');
 const start=main.indexOf('  async function runRecoveryDrill(event){');const end=main.indexOf('  function backupFreshnessInfo(){',start);
 check(start>0&&end>start,'Read-only recovery drill identifiable');
 const code=main.slice(start,end);for(const bad of ['saveState(', 'syncNow(', 'rest(', 'applyRestorePreview(', 'localStorage.setItem'])check(!code.includes(bad),'Recovery drill does not call '+bad);
 console.log('PASS '+pass+' v2.56.1 recovery and compatibility checks');
})().catch(e=>{console.error(e);process.exit(1)});