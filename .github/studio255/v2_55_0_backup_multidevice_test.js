'use strict';
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const fs=require('node:fs');
const vm=require('node:vm');
const p=require('node:path');
const root=p.resolve(__dirname,'..');
const main=fs.readFileSync(p.join(root,'app/src/main/assets/main.js'),'utf8');
const html=fs.readFileSync(p.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle=fs.readFileSync(p.join(root,'app/build.gradle.kts'),'utf8');
const safety=fs.readFileSync(p.join(root,'app/src/main/assets/ledger-safety-core.js'),'utf8');
let assertions=0;
function check(v,m){assert.ok(v,m);console.log('PASS',m);assertions++;}
check(gradle.includes('versionCode = 25500')&&gradle.includes('versionName = "2.55.0"'),'Monotonic Android version code 25500');
check(main.includes("version: '2.55.0'")&&safety.includes("VERSION = '2.55.0'"),'All JS cores have version 2.55.0');
check(main.includes("storageKey: 'yaman.quickledger.v1'"),'Original storage key unchanged');
check(gradle.includes('applicationId = "com.yamangsm.qledger.app"'),'Original package remains unchanged');
check(html.includes('id="backupInspectInput"')&&html.includes('id="backupInspectResult"'),'Backup inspector UI available');
check(html.includes('id="deviceConsistencyStatus"')&&html.includes('id="ql255SyncErrorHistory"'),'Device and sync history available');
check(main.includes("$('#backupInspectInput')?.addEventListener('change',inspectExistingBackupFile)"),'Read-only file inspector bound');
check(main.includes('recordCounts: {transactions:activeTransactions().length'),'Device count metadata added');
check(main.includes('state.cloud.syncErrorHistory=[{at:state.cloud.lastSyncErrorAt'),'Bounded local sync error log added');
check(main.includes('.slice(0,12);'),'Bounded sync error history');
check(main.includes('renderDeviceConsistencyInfo(rows);'),'Device comparisons rendered');
check(!main.includes('state.transactions.length=0'),'No destructive ledger reset added');
check(html.includes('studio-255.css?v=2.55.0'),'New styling loaded');
const start=main.indexOf('  async function inspectExistingBackupFile(event){');
const end=main.indexOf('  function backupFreshnessInfo(){',start);
check(start>0&&end>start,'Backup file inspector found');
const checkerSource=main.slice(start,end);
for(const token of ['saveState(', 'syncNow(', 'applyRestorePreview(', 'state.transactions=','rest('])check(!checkerSource.includes(token),'Read-only checker omits '+token);
const box={className:'',textContent:''};
const $=id=>id==='#backupInspectResult'?box:null;
function counts(work){return Object.fromEntries(['transactions','accounts','suppliers','customers','cashClosings','inventoryItems','historicalSummaries','purchaseReminders','mobileDevices','stickerTemplates','auditArchive'].map(key=>[key,(work[key]||[]).filter(x=>!x.deletedAt).length]));}
function recordCount(work){return Object.values(work).filter(Array.isArray).reduce((total,items)=>total+items.length,0);}
function fallback(text){let h=2166136261;for(const c of String(text)){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return 'fallback-'+(h>>>0).toString(16);}
const context={ $,
 hashText:async data=>crypto.createHash('sha256').update(data).digest('hex'),
 legacyBackupHash:fallback,
 recordCount, workspaceRecordCounts:counts,
 Number,JSON,String,Error,Math,Object,Array,Date,console
};
const inspect=vm.runInNewContext(checkerSource+'\ninspectExistingBackupFile;',context);
const data={transactions:[{id:'tx-1',amount:200}],accounts:[{id:'a-1'}],suppliers:[],customers:[]};
const envelope={app:'Quick Ledger',version:'2.55.0',schemaVersion:9,exportedAt:'2026-11-12T00:00:00.000Z',recordCount:recordCount(data),recordCounts:counts(data),secretsIncluded:false,integrity:{algorithm:'SHA-256',value:crypto.createHash('sha256').update(JSON.stringify(data)).digest('hex')},data};
const setFile=(payload)=>({target:{files:[{name:'test.json',size:1000,text:async()=>JSON.stringify(payload)}],value:'picked'}});
(async()=>{
 const original=JSON.parse(JSON.stringify(envelope));
 let event=setFile(original);await inspect(event);
 check(box.textContent.includes('VERIFIED FILE')&&box.className.includes('pass'),'Valid local JSON backup cryptographically verifies');
 check(event.target.value==='', 'File picker resets after inspecting');
 const tampered=JSON.parse(JSON.stringify(envelope));tampered.data.transactions[0].amount=99999;
 await inspect(setFile(tampered));
 check(box.textContent.includes('NOT VERIFIED')&&box.textContent.includes('Checksum mismatch'),'Tampered amount rejected');
 const wrongCount=JSON.parse(JSON.stringify(envelope));wrongCount.recordCount=0;
 await inspect(setFile(wrongCount));
 check(box.textContent.includes('Record-count mismatch'),'Incorrect record totals rejected');
 const unsigned=JSON.parse(JSON.stringify(envelope));delete unsigned.integrity;
 await inspect(setFile(unsigned));
 check(box.textContent.includes('no integrity hash'),'Unverifiable old backup not falsely approved');
 console.log('PASS '+assertions+' v2.55.0 integrity, safety and UI assertions');
})().catch(e=>{console.error(e);process.exit(1)});