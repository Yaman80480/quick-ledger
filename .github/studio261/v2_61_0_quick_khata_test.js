'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),assets=path.join(root,'app/src/main/assets');
const helper=require(path.join(assets,'khata-261.js'));
const main=fs.readFileSync(path.join(assets,'main.js'),'utf8');
const html=fs.readFileSync(path.join(assets,'index.html'),'utf8');
const css=fs.readFileSync(path.join(assets,'studio-261.css'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle.kts'),'utf8');
let total=0;
function check(label, fn){fn();total++;console.log('PASS '+label);}
function primary(t,b,a,l){const v=helper.primaryAction(t,b);assert.equal(v.action,a);assert.equal(v.label,l);}
check('v2.61.0 version exactly matched',()=>assert.equal(helper.VERSION,'2.61.0'));
check('customer due primary Receive',()=>primary('customer',1000,'customer-receive','Receive'));
check('customer partial due primary Receive',()=>primary('customer',.01,'customer-receive','Receive'));
check('customer advance primary Ledger',()=>primary('customer',-300,'open-customer','Ledger'));
check('customer cleared primary Ledger',()=>primary('customer',0,'open-customer','Ledger'));
check('supplier due primary Pay',()=>primary('supplier',800,'supplier-pay','Pay'));
check('supplier credit primary Receive',()=>primary('supplier',-800,'supplier-receive','Receive'));
check('supplier clear primary Ledger',()=>primary('supplier',0,'open-supplier','Ledger'));
check('supplier negative cent primary Receive',()=>primary('supplier',-.01,'supplier-receive','Receive'));
check('floating noise does not enable action',()=>primary('supplier',1e-5,'open-supplier','Ledger'));
check('customer full due positive',()=>assert.equal(helper.fullAmount('customer-due',102.25),102.25));
check('customer advance is not due',()=>assert.equal(helper.fullAmount('customer-due',-230),0));
check('supplier full due positive',()=>assert.equal(helper.fullAmount('supplier-due',300.55),300.55));
check('supplier credit full receipt positive',()=>assert.equal(helper.fullAmount('supplier-credit',-80.75),80.75));
check('supplier credit positive due not receivable',()=>assert.equal(helper.fullAmount('supplier-credit',30),0));
check('NaN cannot prefill',()=>assert.equal(helper.fullAmount('supplier-due',NaN),0));
check('Infinity cannot prefill',()=>assert.equal(helper.fullAmount('supplier-due',Infinity),0));
check('sub-paisa noise cannot prefill',()=>assert.equal(helper.fullAmount('supplier-due',.001),0));
const rows=[
 {id:'1',title:'LCD Change',subtitle:'Customer Repair',date:'2026-11-12',amount:2500,balanceAfter:1000},
 {id:'2',title:'Payment Given',detail:'Cash • Supplier stock',date:'2026-11-13',amount:-1200,balanceAfter:0},
 {id:'3',title:'CPU repair',subtitle:'Paid 5000',date:'2026-11-13',amount:5000,balanceAfter:0}];
check('empty query returns full copy',()=>{const r=helper.filterRows(rows,'');assert.equal(r.length,3);assert.notStrictEqual(r,rows);});
check('case-insensitive service search',()=>assert.deepEqual(helper.filterRows(rows,'lcd').map(x=>x.id),['1']));
check('multi-term AND search',()=>assert.deepEqual(helper.filterRows(rows,'supplier cash').map(x=>x.id),['2']));
check('date search',()=>assert.equal(helper.filterRows(rows,'2026-11-12').length,1));
check('amount search',()=>assert.equal(helper.filterRows(rows,'2500').length,1));
check('no results safe empty',()=>assert.equal(helper.filterRows(rows,'Not here').length,0));
check('null rows safe empty',()=>assert.deepEqual(helper.filterRows(null,'hi'),[]));
check('rows not mutated by search',()=>{const orig=JSON.stringify(rows);helper.filterRows(rows,'CPU');assert.equal(JSON.stringify(rows),orig);});
check('no direct network/storage/ledger writes in Khata module',()=>{const js=fs.readFileSync(path.join(assets,'khata-261.js'),'utf8');for(const word of ['localStorage','fetch(','saveState(','addTransaction(','syncNow(','supabase','XMLHttpRequest'])assert.ok(!js.includes(word),word);});
check('script loads before main compatibility boot',()=>{const a=html.indexOf('khata-261.js?v=2.61.0'),b=html.indexOf('compat-loader.js?v=2.61.0');assert.ok(a>0&&b>a);});
check('modern runtime requires matching Khata version',()=>assert.match(main,/KHATA\.VERSION !== CFG\.version/));
check('quick buttons use contextual actions',()=>{assert.match(main,/data-\$\{primary\.action\}/);assert.match(main,/KHATA\.primaryAction\('customer',balance\)/);assert.match(main,/KHATA\.primaryAction\('supplier',balance\)/);});
check('ledger search controls available for both parties',()=>{for(const id of ['customerLedgerSearch','supplierLedgerSearch','customerLedgerMatchCount','supplierLedgerMatchCount'])assert.ok(html.includes('id="'+id+'"'),id);});
check('filter applied to existing ledger rows',()=>{assert.match(main,/KHATA\.filterRows\(fullRows/);assert.match(main,/customerLedgerRows\(customer\)/);assert.match(main,/supplierLedgerRows\(s\)/);});
check('existing ledger action menu retained',()=>{for(const id of ['customerDownloadPdfBtn','supplierDownloadPdfBtn','customerAdjustBtn','ledgerAdjustBtn'])assert.ok(html.includes('id="'+id+'"'));});
check('3 explicit prefill buttons are non-submit',()=>{for(const id of ['ql261CustomerFullDue','ql261SupplierFullDue','ql261SupplierFullCredit'])assert.match(html,new RegExp('id="'+id+'" type="button"'));});
check('prefill never calls form submit directly',()=>{const a=main.indexOf('function ql261FillFullBalance'),b=main.indexOf("$('#ql261CustomerFullDue')",a);const fn=main.slice(a,b);assert.match(fn,/\.value=String\(amount\)/);assert.ok(!/\.submit\(|requestSubmit\(|addTransaction\(|saveState\(/.test(fn));});
check('prefill triggers existing validation by input event',()=>assert.match(main,/dispatchEvent\(new Event\('input',\{bubbles:true\}\)\)/));
check('supplier credit ledger opens a single modal',()=>assert.match(main,/\$\('#supplierLedgerDialog'\)\.close\(\);openSupplierReceive\(id\)/));
check('main amount calculations still use existing derived data',()=>{assert.match(main,/function customerBalance\(customerId\)/);assert.match(main,/function supplierBalance\(supplierId\)/);});
check('Khata module avoids migrations and Cloud writes',()=>{const src=fs.readFileSync(path.join(root,'patch-v2610.py'),'utf8');assert.ok(src.includes('no ledger migrations'));assert.ok(!src.includes('ALTER TABLE'));});
check('CSS controls use 38px touch targets',()=>assert.match(css,/min-height:38px/));
check('version code 26100',()=>assert.match(gradle,/versionCode\s*=\s*26100/));
console.log('TOTAL '+total+' v2.61.0 Quick Khata UI checks');