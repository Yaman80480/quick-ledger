// STUDIO 2.53.2: read-only UI regression tests, no shop data required.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const base=path.resolve(__dirname,'..','app','src','main','assets');
const html=fs.readFileSync(path.join(base,'index.html'),'utf8');
const main=fs.readFileSync(path.join(base,'main.js'),'utf8');
const safety=fs.readFileSync(path.join(base,'ledger-safety-core.js'),'utf8');
const party=fs.readFileSync(path.join(base,'studio-253.js'),'utf8');
const css=fs.readFileSync(path.join(base,'studio-2532.css'),'utf8');
const gradle=fs.readFileSync(path.resolve(base,'../../../build.gradle.kts'),'utf8');
assert.match(html,/STUDIO v2\.53\.2/);
assert.match(html,/studio-2532\.css\?v=2\.53\.2/);
assert.match(html,/id="qlAppDiagnostics"/);
assert.match(gradle,/versionCode = 25302/);
assert.match(gradle,/versionName = "2\.53\.2"/);
assert.match(gradle,/applicationId = "com\.yamangsm\.qledger\.app"/);
assert.match(main,/version: '2\.53\.2'/);
assert.match(safety,/var VERSION = '2\.53\.2'/);
assert.match(main,/txSheetReturnLedger = parentLedger && parentLedger\.open \? parentLedger : null/);
assert.match(main,/if \(txSheetReturnLedger\) txSheetReturnLedger\.close\(\)/);
assert.match(main,/if \(restore && !restore\.open && !document\.querySelector\('dialog\[open\]'\)\) restore\.showModal\(\)/);
assert.match(main,/txSheetSelectedAction = true; sheet\.close\(\); source\.click\(\)/);
for(const id of ['qlDiagVersion','qlDiagVerification','qlDiagPending','qlDiagDirty','qlDiagLastSync','qlDiagBackup','qlDiagLocal','qlDiagState'])assert(html.includes('id="'+id+'"'),id);
assert.match(main,/readOnlyDiagnostics/);
assert.match(party,/ql-2532-party-primary/);
assert.match(party,/ql-2532-party-more/);
assert(css.includes('.app main{padding-bottom:calc(78px'), 'Bottom padding should account for nav');
assert(main.includes("storageKey: 'yaman.quickledger.v1'"),'storage key changed');
assert(!/\.removeItem\(|clear\(\)|deleteDatabase\(/.test(party),'party navigation must be non-destructive');

// Actual primary action clicks still dispatch to ORIGINAL source handlers.
const {JSDOM}=require('jsdom');
const dom=new JSDOM(`<!doctype html><body><article class="supplier-card">
<button class="supplier-main"><h3>Mustafa</h3></button>
<div class="ql-party-hidden-actions" hidden>
<button data-customer-repair>+ Repair</button><button data-customer-stock>Receive Item</button>
<button data-customer-return>Return</button><button data-customer-receive>Receive</button>
<button data-customer-adjust>Adjust</button><button data-customer-ledger>Ledger</button>
</div><button id="open" data-party-actions="customer">⋯</button></article></body>`,{runScripts:'outside-only',pretendToBeVisual:true});
const w=dom.window;
w.HTMLDialogElement.prototype.showModal=function(){this.setAttribute('open','');};
w.HTMLDialogElement.prototype.close=function(){this.removeAttribute('open');};
w.eval(party);
let clicked=0;
w.document.querySelector('[data-customer-repair]').addEventListener('click',()=>clicked++);
w.document.getElementById('open').click();
const sheet=w.document.getElementById('qlPartyActionSheet');
assert.equal(sheet.hasAttribute('open'),true);
assert.equal(w.document.querySelectorAll('.ql-2532-party-primary button').length,3);
assert.equal(w.document.querySelectorAll('.ql-2532-party-extra button').length,3);
assert.equal(w.document.querySelector('.ql-2532-party-more').open,false);
w.document.querySelector('.ql-2532-party-primary button').click();
assert.equal(clicked,1,'Original repair handler not triggered');
assert.equal(sheet.hasAttribute('open'),false,'Action sheet must dismiss on selection');
console.log('PASS v2.53.2: no nested tx backdrop, compact party actions, diagnostics, version and source handlers');