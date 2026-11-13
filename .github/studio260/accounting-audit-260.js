/* YAMAN Quick Ledger v2.60.0 — read-only accounting accuracy review.
   No storage, mutation, cloud network or ledger write behavior. ES5-compatible. */
(function (root) {
  'use strict';
  var VERSION = '2.60.0';
  var EARNED = {REPAIR:1,SALE:1,MOBILE_SALE:1,CUSTOMER_RETURN:1,SALE_RETURN:1,MOBILE_RETURN:1,LEGACY_REFUND:1};
  var CUSTOMER_CASH = {RECEIVABLE_COLLECTION:1,CUSTOMER_STOCK_RECEIVED:1};
  var NON_EARNED = {RECEIVABLE_COLLECTION:1,PAYABLE_PAYMENT:1,TRANSFER:1,OWNER_CAPITAL:1,OWNER_WITHDRAWAL:1,BORROW:1,LEND:1,CUSTOMER_ADVANCE:1};
  function n(v){var x=Number(v);return isFinite(x)?x:0;}
  function r(v){return Math.round((n(v)+(n(v)<0?-1:1)*1e-9)*100)/100;}
  function validNum(v){return v===undefined||v===null||v===''||(typeof v!=='boolean'&&isFinite(Number(v)));}
  function rows(x){return Array.isArray(x)?x:[];}
  function dateKey(x){var d=String(x||'').slice(0,10);return /^\d{4}-\d{2}-\d{2}$/.test(d)?d:'';}
  function periodRange(scope,today,selectedMonth){var day=dateKey(today)||'2026-01-01',month=/^\d{4}-\d{2}$/.test(String(selectedMonth||''))?String(selectedMonth):day.slice(0,7);
    if(scope==='all')return {from:'0000-01-01',to:'9999-12-31',label:'All records'};
    if(scope==='today')return {from:day,to:day,label:'Today'};
    return {from:month+'-01',to:month+'-31',label:month};
  }
  function inPeriod(t,p){var d=dateKey(t&&t.date);return !!d&&d>=p.from&&d<=p.to;}
  function effectiveTransactions(all){var active=rows(all).filter(function(t){return t&&!t.deletedAt;});var reversed={};
    active.forEach(function(t){if(t.kind==='REVERSAL'&&t.reversalOf)reversed[String(t.reversalOf)]=true;});
    return active.filter(function(t){return t.kind!=='REVERSAL'&&!reversed[String(t.id||'')];});
  }
  function check(workspace,options){
    var w=workspace||{},opts=options||{},p=periodRange(opts.scope||'month',opts.today,opts.month);
    var accounts=rows(w.accounts).filter(function(a){return a&&!a.deletedAt;});
    var active=rows(w.transactions).filter(function(t){return t&&!t.deletedAt;});
    var effective=effectiveTransactions(active);
    var ids={},balances={},accountIds={},findings=[],perTx={};
    var totals={period:p,transactionCount:0,workCount:0,bookedSales:0,workCost:0,bookedProfit:0,otherIncome:0,businessExpenses:0,netProfit:0,
      cashIn:0,cashOut:0,netCash:0,customerCollections:0,supplierPayments:0,receivableChange:0,payableChange:0,ownerWithdrawals:0,stockPurchases:0};
    function issue(level,code,id,detail){findings.push({severity:level,code:code,id:String(id||''),detail:String(detail||'')});}
    accounts.forEach(function(a){var id=String(a.id||'');if(!id){issue('error','ACCOUNT_MISSING_ID','','Account has no ID');return;}
      if(accountIds[id])issue('error','ACCOUNT_DUPLICATE_ID',id,'Multiple active accounts have the same ID');
      accountIds[id]=true;balances[id]=r(a.openingBalance);
      if(!validNum(a.openingBalance))issue('error','INVALID_OPENING_BALANCE',id,'Opening balance is not numeric');
    });
    var seenTx={};
    active.forEach(function(t){
      var id=String(t.id||'');
      if(!id)issue('error','MISSING_TRANSACTION_ID','','Active transaction without ID');
      else if(seenTx[id])issue('error','DUPLICATE_TRANSACTION_ID',id,'Active transaction ID appears more than once');
      else seenTx[id]=true;
      var impacts=rows(t.impacts),impactNet=0;
      impacts.forEach(function(i){
        var aid=String(i&&i.accountId||'');
        if(!validNum(i&&i.amount)){issue('error','INVALID_IMPACT_AMOUNT',id,'Non-numeric cash impact');return;}
        var amount=n(i.amount);impactNet+=amount;
        if(!aid||!accountIds[aid])issue('error','ORPHAN_ACCOUNT_IMPACT',id,'Cash movement references missing account '+(aid||'(blank)'));
        else balances[aid]=r(balances[aid]+amount);
        if(inPeriod(t,p)){if(amount>0)totals.cashIn+=amount;else totals.cashOut+=-amount;}
      });
      if(t.kind==='TRANSFER'&&Math.abs(r(impactNet))>0.01)issue('error','UNBALANCED_TRANSFER',id,'Internal account transfer does not net to Rs 0');
      if(inPeriod(t,p)){
        totals.receivableChange+=n(t.receivableDelta);
        totals.payableChange+=n(t.payableDelta);
      }
      if(!dateKey(t.date)&&!['INVENTORY_METADATA'].includes(t.kind))issue('warning','MISSING_VALID_DATE',id,'Missing or malformed entry date');
      perTx[id]=t;
    });
    effective.forEach(function(t){if(!inPeriod(t,p))return;
      var id=String(t.id||'');totals.transactionCount++;
      if(EARNED[t.kind]){
        totals.bookedSales+=n(t.revenue);totals.bookedProfit+=n(t.profit);
        if(t.kind==='REPAIR')totals.workCost+=n(t.partsCost)+n(t.consumablesCost)+n(t.otherJobCost);
        else totals.workCost+=n(t.saleCost||t.restockedCost);
        if(t.kind==='REPAIR'||t.kind==='SALE'||t.kind==='MOBILE_SALE')totals.workCount++;
        if((t.kind==='REPAIR'||t.kind==='SALE'||t.kind==='MOBILE_SALE')&&validNum(t.revenue)&&validNum(t.profit)&&Math.abs(r(n(t.revenue)-(t.kind==='REPAIR'?(n(t.partsCost)+n(t.consumablesCost)+n(t.otherJobCost)):n(t.saleCost))-n(t.profit)))>0.02)
          issue('warning','PROFIT_REVIEW',id,'Saved job profit differs from revenue minus its recorded work cost');
      }
      totals.otherIncome+=n(t.otherIncome);totals.businessExpenses+=n(t.businessExpense);
      totals.ownerWithdrawals+=n(t.ownerWithdrawal);
      if(t.kind==='STOCK_PURCHASE'||t.kind==='SUPPLIER_RETURN')totals.stockPurchases+=n(t.stockAssetIn);
      if(CUSTOMER_CASH[t.kind]&&n(t.receivableDelta)<0)totals.customerCollections+=-n(t.receivableDelta);
      if(t.kind==='PAYABLE_PAYMENT'&&n(t.payableDelta)<0)totals.supplierPayments+=-n(t.payableDelta);
      if(NON_EARNED[t.kind]&&(Math.abs(n(t.revenue))>0.01||Math.abs(n(t.profit))>0.01||Math.abs(n(t.businessExpense))>0.01||Math.abs(n(t.otherIncome))>0.01))
        issue('warning','NON_REVENUE_CLASSIFICATION',id,'Payment/transfer/owner movement carries a profit or revenue field; inspect before changing anything');
      if(!validNum(t.revenue)||!validNum(t.profit)||!validNum(t.businessExpense)||!validNum(t.otherIncome))
        issue('error','INVALID_PROFIT_COMPONENT',id,'Financial category has invalid numeric data');
    });
    Object.keys(totals).forEach(function(k){if(typeof totals[k]==='number')totals[k]=r(totals[k]);});
    totals.netProfit=r(totals.bookedProfit+totals.otherIncome-totals.businessExpenses);
    totals.netCash=r(totals.cashIn-totals.cashOut);
    var accountRows=accounts.map(function(a){var id=String(a.id||''),book=r(balances[id]),visible=opts.accountBalances&&opts.accountBalances[id];
      var hasEngine=visible!==undefined&&visible!==null,diff=hasEngine?r(n(visible)-book):null;
      if(hasEngine&&diff!==0)issue('error','ACCOUNT_ENGINE_DIFFERENCE',id,'Account balance differs from independent history replay');
      return {id:id,name:String(a.name||id),replayed:book,engine:hasEngine?r(visible):null,difference:diff};
    });
    var independentlyReplayedNet=r(accountRows.reduce(function(sum,a){return sum+n(a.replayed);},0));
    var engineNet=r(accountRows.reduce(function(sum,a){return sum+n(a.engine===null?a.replayed:a.engine);},0));
    findings.sort(function(a,b){return (a.severity==='error'?-1:1)-(b.severity==='error'?-1:1)||a.code.localeCompare(b.code);});
    return {version:VERSION,period:p,totals:totals,accounts:accountRows,issues:findings,errorCount:findings.filter(function(x){return x.severity==='error';}).length,
      warningCount:findings.filter(function(x){return x.severity==='warning';}).length,accountHistoryTotal:independentlyReplayedNet,accountEngineTotal:engineNet,
      activeCount:active.length,effectiveCount:effective.length};
  }
  function csv(result){var lines=['section,code,record_id,severity,detail'];function quote(v){return '"'+String(v==null?'':v).replace(/\r|\n/g,' ').replace(/"/g,'""').replace(/^[=+@\-\t]/,'_')+'"';}
    (result&&result.issues||[]).forEach(function(i){lines.push(['issue',i.code,i.id,i.severity,i.detail].map(quote).join(','));});
    return lines.join('\r\n')+'\r\n';
  }
  var api=Object.freeze({VERSION:VERSION,periodRange:periodRange,inPeriod:inPeriod,effectiveTransactions:effectiveTransactions,check:check,issuesCsv:csv});
  root.QuickLedgerAccountingAudit=api;
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);