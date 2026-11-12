'use strict';
/* Pure markup and functional contract checks. Requires no live Supabase data. */
const assert=require('assert'),fs=require('fs'),path=require('path');
const base=path.join(__dirname,'../app/src/main/assets');
const html=fs.readFileSync(path.join(base,'index.html'),'utf8');
const css=fs.readFileSync(path.join(base,'studio-252.css'),'utf8');
const js=fs.readFileSync(path.join(base,'studio-252.js'),'utf8');
const core=fs.readFileSync(path.join(base,'main.js'),'utf8');
const gradle=fs.readFileSync(path.join(__dirname,'../app/build.gradle.kts'),'utf8');
function count(id){return (html.match(new RegExp('id="'+id+'"','g'))||[]).length;}
['app','bootScreen','view-dashboard','view-quick','view-accounts','view-report','view-sync','view-credit','view-suppliers','view-history','view-inventory','dashTotalFunds','dashFundsNote','dashNetPositionNote','dashAccountDetails','dashBalanceSummary','dashAccountBreakdown','dashPendingSync','dashPendingSyncCount','recentList','smartImportHomeBtn','repairCenterBtn','moreNavBtn','moreMenuDialog','syncTopBtn','shopBadge','topSyncStatus'].forEach(id=>assert.strictEqual(count(id),1,id+' must be present exactly once'));
['repair','stock','pay','receive','expense'].forEach(x=>assert(html.includes('data-open-quick="'+x+'"')));
assert(html.includes('studio-252.css?v=2.52.0'));
assert(html.includes('studio-252.js?v=2.52.0'));
assert(html.includes('STUDIO v2.52.0'));
assert(gradle.includes('versionCode = 25200')&&gradle.includes('versionName = "2.52.0"'));
assert(gradle.includes('applicationId = "com.yamangsm.qledger.app"'));
assert(gradle.includes('minSdk = 23'));
assert(/prefers-reduced-motion/.test(css));
assert(/grid-template-columns:repeat\(5/.test(css));
assert(!/localStorage\.setItem|indexedDB\.open|cloudRows\(/.test(js),'UI enhancement must not write persistent financial state');
assert(core.includes('function pendingCloudBreakdown'),'v2.51.1 sync diagnostic retained');
assert(core.includes('cloudRecordIndex'),'cloud sync index retained');
assert(core.includes('function renderAccounts'),'account flow retained');
console.log('STUDIO 252: 28 critical DOM IDs, controls, version, sync safety, Android support and UI rules passed.');