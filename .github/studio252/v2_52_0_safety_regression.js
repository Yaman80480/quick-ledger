/* Static, no-wallet-mutation safeguards — v2.52.0 */
const fs=require('node:fs'),assert=require('node:assert/strict');
const read=(x)=>fs.readFileSync(x,'utf8');
const main=read('app/src/main/assets/main.js'),old=read('app/src/main/assets/main.legacy.js');
const html=read('app/src/main/assets/index.html'),css=read('app/src/main/assets/premium-ui.css');
assert(main.includes("storageKey: 'yaman.quickledger.v1'"));
assert(main.includes("version: '2.52.0'"));
assert(old.includes("version: '2.52.0'"));
assert(main.includes('const total = balances.reduce((s, a) => s + a.balance, 0)'));
assert(main.includes('const balanceRows = $(\'#dashAccountBreakdown\')'));
assert(main.includes('function pendingCloudBreakdown()'));
assert(main.includes('function pendingCloudRowCount(){return pendingCloudBreakdown().total;}'));
assert(main.includes('syncBusy?\'Syncing…\''));
assert(main.includes('verifyUploadedCloudRows(rows,verifyRows)'));
assert(html.includes('id="dashAccountDetails"')&&html.includes('id="dashPendingSync"')&&html.includes('id="syncPendingBreakdown"'));
assert(css.includes('.view.active{padding-bottom:calc(105px + env(safe-area-inset-bottom))!important}'));
assert(read('app/build.gradle.kts').includes('versionCode = 25200'));
assert(read('app/src/main/java/com/yamangsm/qledger/app/MainActivity.java').includes('index.html?v=2.52.0'));
console.log('PASS v2.52.0: signed balance readout, pending diagnostics, nav clearance, version integrity; ledger unchanged');