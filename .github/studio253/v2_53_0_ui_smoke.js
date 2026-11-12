'use strict';
const assert=require('assert'),fs=require('fs'),path=require('path');
const dir=path.resolve(__dirname,'../app/src/main/assets');
const read=(name)=>fs.readFileSync(path.join(dir,name),'utf8');
const html=read('index.html'),main=read('main.js'),js=read('studio-253.js'),css=read('studio-253.css'),legacy=read('main.legacy.js');
const gradle=fs.readFileSync(path.resolve(__dirname,'../app/build.gradle.kts'),'utf8');
const java=fs.readFileSync(path.resolve(__dirname,'../app/src/main/java/com/yamangsm/qledger/app/MainActivity.java'),'utf8');
for(const id of ['customersList','suppliersList','customerSearch','supplierSearch','syncHealthPending','syncPendingBreakdown','repairSyncIndexBtn','syncNowSecondaryBtn','customerLedgerDialog','supplierLedgerDialog']) {
 assert.strictEqual((html.match(new RegExp('id="'+id+'"','g'))||[]).length,1,'Missing/duplicate '+id);
}
assert(html.includes('studio-253.css?v=2.53.0')&&html.includes('studio-253.js?v=2.53.0'));
assert(html.includes('STUDIO PRO v2.53.0'));
assert(main.includes("storageKey: 'yaman.quickledger.v1'"));
assert(main.includes("version: '2.53.0'")&&legacy.includes("version: '2.53.0'"));
assert(main.includes('pendingCloudBreakdown()')&&main.includes('Verify Cloud')&&main.includes('cloudSyncStatus()'));
assert(main.includes('const uploadVerify=verifyUploadedCloudRows(rows,verifyRows)'));
assert(main.includes('if(!uploadVerify.ok)throw new Error('));
assert(main.includes('if(expected&&(rows||[]).length!==expected)throw new Error'));
assert(main.includes('ql-party-hidden-actions')&&main.includes('data-party-actions="supplier"')&&main.includes('data-party-actions="customer"'));
assert(main.includes('data-customer-repair')&&main.includes('data-supplier-purchase')&&main.includes('data-supplier-receive'));
assert(!/indexedDB|localStorage|\.fetch\(|XMLHttpRequest|\.setItem\(/.test(js.replace(/\/\*[\s\S]*?\*\//g,'')),'party action sheet must have no data IO');
assert(/prefers-reduced-motion/.test(css)&&/ql-party-action-sheet/.test(css));
assert(gradle.includes('applicationId = "com.yamangsm.qledger.app"')&&gradle.includes('minSdk = 23'));
assert(gradle.includes('versionCode = 25300')&&gradle.includes('versionName = "2.53.0"'));
assert(java.includes('index.html?v=2.53.0'));
console.log('PASS Studio 253 static: IDs, original data identity, monotonic version, non-destructive UX and full verify guard');