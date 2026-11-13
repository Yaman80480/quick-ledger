'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const AUDIT=require('../app/src/main/assets/accounting-audit-260.js');
const root=path.resolve(__dirname,'..');let checks=0;
function test(name,cb){cb();checks++;console.log('PASS '+name);}
function tx(id,kind,date,props){return {id,kind,date,createdAt:date,impacts:[],revenue:0,profit:0,otherIncome:0,businessExpense:0,...props};}
const accounts=[{id:'cash',name:'Shop Cash',openingBalance:1000},{id:'bank',name:'Bank',openingBalance:250}];
const sample=[
 tx('r1','REPAIR','2026-11-13',{revenue:3000,profit:2000,cashReceived:2500,partsCost:700,consumablesCost:200,otherJobCost:100,receivableDelta:500,impacts:[{accountId:'cash',amount:2500}]}),
 tx('c1','RECEIVABLE_COLLECTION','2026-11-13',{amount:500,receivableDelta:-500,impacts:[{accountId:'bank',amount:500}]}),
 tx('s1','STOCK_PURCHASE','2026-11-13',{amount:1500,stockAssetIn:1500,payableDelta:1500,impacts:[]}),
 tx('p1','PAYABLE_PAYMENT','2026-11-13',{amount:400,payableDelta:-400,impacts:[{accountId:'cash',amount:-400}]}),
 tx('e1','EXPENSE','2026-11-13',{amount:300,businessExpense:300,impacts:[{accountId:'cash',amount:-300}]}),
 tx('t1','TRANSFER','2026-11-13',{amount:700,impacts:[{accountId:'cash',amount:-700},{accountId:'bank',amount:700}]}),
 tx('o1','OWNER_WITHDRAWAL','2026-11-13',{amount:150,ownerWithdrawal:150,impacts:[{accountId:'cash',amount:-150}]}),
 tx('s2','SALE','2026-10-09',{revenue:1500,profit:600,saleCost:900,impacts:[{accountId:'cash',amount:1500}]}),
];
const workspace={accounts,transactions:sample};
const snapshot=JSON.stringify(workspace);
const testCurrent=()=>AUDIT.check(workspace,{scope:'today',today:'2026-11-13',accountBalances:{cash:1950,bank:1450}});
const result=testCurrent();
test('VERSION v2.61.0',()=>assert.equal(AUDIT.VERSION,'2.61.0'));
test('today period has exact start and end',()=>assert.deepEqual(AUDIT.periodRange('today','2026-11-13'),{from:'2026-11-13',to:'2026-11-13',label:'Today'}));
test('month period bounds',()=>assert.deepEqual(AUDIT.periodRange('month','2026-11-13','2026-09'),{from:'2026-09-01',to:'2026-09-31',label:'2026-09'}));
test('all-time period includes older years',()=>assert.equal(AUDIT.periodRange('all','2026-11-13').from,'0000-01-01'));
test('date key 13 Nov in period',()=>assert.equal(AUDIT.inPeriod(sample[0],AUDIT.periodRange('today','2026-11-13')),true));
test('previous month excluded',()=>assert.equal(AUDIT.inPeriod(sample[7],AUDIT.periodRange('today','2026-11-13')),false));
test('malformed date excluded',()=>assert.equal(AUDIT.inPeriod({date:'invalid'},AUDIT.periodRange('today','2026-11-13')),false));
test('today includes exactly 7 effective entries',()=>assert.equal(result.totals.transactionCount,7));
test('work revenue only 3000',()=>assert.equal(result.totals.bookedSales,3000));
test('repair job cost 1000',()=>assert.equal(result.totals.workCost,1000));
test('booked work profit only 2000',()=>assert.equal(result.totals.bookedProfit,2000));
test('net profit excludes supplier payment',()=>assert.equal(result.totals.netProfit,1700));
test('credit collection tracked separately',()=>assert.equal(result.totals.customerCollections,500));
test('supplier payment tracked separately',()=>assert.equal(result.totals.supplierPayments,400));
test('supplier stock purchase is not expense',()=>assert.equal(result.totals.businessExpenses,300));
test('stock purchase tracked as stock asset',()=>assert.equal(result.totals.stockPurchases,1500));
test('owner withdrawal excluded from profit',()=>assert.equal(result.totals.ownerWithdrawals,150));
test('cash in includes collection and transfers',()=>assert.equal(result.totals.cashIn,3700));
test('cash out includes payments and transfers',()=>assert.equal(result.totals.cashOut,1550));
test('cash net movement computed including internal transfer',()=>assert.equal(result.totals.netCash,2150));
test('account opening balance and impacts replayed all time',()=>assert.deepEqual(result.accounts.map(x=>x.replayed),[3450,1450]));
test('account history total includes previous-month sale',()=>assert.equal(result.accountHistoryTotal,4900));
test('booked sales is not same as money movement',()=>assert.notEqual(result.totals.bookedSales,result.totals.netCash));
test('no account engine mismatch on matching ledger map',()=>assert.equal(result.accounts[1].difference,0));
test('mismatched cash balance creates review finding',()=>assert.ok(result.issues.some(x=>x.code==='ACCOUNT_ENGINE_DIFFERENCE')));
test('no source data mutation',()=>assert.equal(JSON.stringify(workspace),snapshot));
test('all time includes previous sale profit',()=>assert.equal(AUDIT.check(workspace,{scope:'all',today:'2026-11-13'}).totals.bookedProfit,2600));
test('previous month included in October only',()=>assert.equal(AUDIT.check(workspace,{scope:'month',month:'2026-10',today:'2026-11-13'}).totals.bookedSales,1500));
test('non-revenue customer collection not counted as profit',()=>assert.equal(AUDIT.check({accounts,transactions:[sample[1]]},{scope:'all',today:'2026-11-13'}).totals.netProfit,0));
test('transfer with equal impacts has no unbalanced flag',()=>assert.equal(AUDIT.check({accounts,transactions:[sample[5]]},{scope:'all',today:'2026-11-13'}).issues.filter(x=>x.code==='UNBALANCED_TRANSFER').length,0));
test('transfer missing other side flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[tx('bad','TRANSFER','2026-11-13',{impacts:[{accountId:'cash',amount:-700}]})]},{scope:'all',today:'2026-11-13'}).issues.some(x=>x.code==='UNBALANCED_TRANSFER')));
test('orphan account impact flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[tx('orphan','EXPENSE','2026-11-13',{impacts:[{accountId:'missing',amount:-100}]})]},{scope:'all',today:'2026-11-13'}).issues.some(x=>x.code==='ORPHAN_ACCOUNT_IMPACT')));
test('invalid numeric impact flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[tx('invalid','EXPENSE','2026-11-13',{impacts:[{accountId:'cash',amount:'NaN'}]})]},{scope:'all',today:'2026-11-13'}).issues.some(x=>x.code==='INVALID_IMPACT_AMOUNT')));
test('duplicate stable transaction ID flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[sample[0],sample[0]]},{scope:'all',today:'2026-11-13'}).issues.some(x=>x.code==='DUPLICATE_TRANSACTION_ID')));
test('collection improperly carrying revenue flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[{...sample[1],revenue:400}]},{scope:'today',today:'2026-11-13'}).issues.some(x=>x.code==='NON_REVENUE_CLASSIFICATION')));
test('supplier payment improperly carrying expense flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[{...sample[3],businessExpense:400}]},{scope:'today',today:'2026-11-13'}).issues.some(x=>x.code==='NON_REVENUE_CLASSIFICATION')));
test('job profit disagreement flagged',()=>assert.ok(AUDIT.check({accounts,transactions:[{...sample[0],profit:1200}]},{scope:'today',today:'2026-11-13'}).issues.some(x=>x.code==='PROFIT_REVIEW')));
test('accurate job profit not flagged',()=>assert.equal(AUDIT.check({accounts,transactions:[sample[0]]},{scope:'today',today:'2026-11-13'}).issues.filter(x=>x.code==='PROFIT_REVIEW').length,0));
test('deleted transaction excludes all cash movements',()=>assert.equal(AUDIT.check({accounts,transactions:[{...sample[0],deletedAt:'2026-11-13'}]},{scope:'today',today:'2026-11-13'}).totals.cashIn,0));
test('reversed income neutralizes booked sales',()=>{const orig=sample[0],rev=tx('undo','REVERSAL','2026-11-13',{reversalOf:orig.id,impacts:[{accountId:'cash',amount:-2500}]});const out=AUDIT.check({accounts,transactions:[orig,rev]},{scope:'today',today:'2026-11-13'});assert.equal(out.totals.bookedSales,0);assert.equal(out.totals.netCash,0)});
test('reversed transaction original excluded from effective',()=>assert.equal(AUDIT.effectiveTransactions([sample[0],tx('undo','REVERSAL','2026-11-13',{reversalOf:'r1'})]).length,0));
test('reversal does not delete original ledger object',()=>{const a=sample[0];AUDIT.effectiveTransactions([a,tx('undo','REVERSAL','2026-11-13',{reversalOf:'r1'})]);assert.equal(a.kind,'REPAIR')});
test('account without engine value remains informational',()=>assert.equal(AUDIT.check(workspace,{scope:'today',today:'2026-11-13'}).accounts[0].difference,null));
test('account replay mismatches shown without auto fixing',()=>{const a={id:'m',name:'Safe',openingBalance:100};const out=AUDIT.check({accounts:[a],transactions:[]},{scope:'all',accountBalances:{m:80},today:'2026-11-13'});assert.equal(a.openingBalance,100);assert.equal(out.errorCount,1)});
test('issue CSV header includes no customer names',()=>assert.equal(AUDIT.issuesCsv(result).split('\r\n')[0],'section,code,record_id,severity,detail'));
test('issue CSV redacts invoice amounts by default',()=>assert.ok(!AUDIT.issuesCsv(result).includes('3000')));
test('CSV formula content escaped',()=>assert.ok(AUDIT.issuesCsv({issues:[{code:'=HYPERLINK',id:'@bad',severity:'warning',detail:'-evil'}]}).includes('"_HYPERLINK"')));
test('source main.js must contain audit function and handlers',()=>{const s=fs.readFileSync(path.join(root,'app/src/main/assets/main.js'),'utf8');assert.ok(s.includes('function runAccountingAudit()'));assert.ok(s.includes('ACCOUNT_AUDIT.check('));assert.ok(s.includes('accountAuditRunBtn'))});
test('source must not alter baseline app package',()=>{const s=fs.readFileSync(path.join(root,'app/build.gradle.kts'),'utf8');assert.ok(s.includes('versionCode = 26100'));assert.ok(s.includes('com.yamangsm.qledger.app'))});
test('source must keep original storage key',()=>assert.ok(fs.readFileSync(path.join(root,'app/src/main/assets/main.js'),'utf8').includes("storageKey: 'yaman.quickledger.v1'")));
test('UI has read-only audit panel and CSV export',()=>{const s=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');assert.ok(s.includes('id="accountAuditPanel"'));assert.ok(s.includes('id="accountAuditCsvBtn"'));assert.ok(s.includes('accounting-audit-260.js?v=2.61.0'))});
test('new audit module explicitly has no persistence',()=>{const s=fs.readFileSync(path.join(root,'app/src/main/assets/accounting-audit-260.js'),'utf8');assert.ok(!/localStorage\.|indexedDB\.|fetch\(|XMLHttpRequest|supabase\./.test(s));});
console.log('PASS v2.61.0 Accounting Audit '+checks+' checks');