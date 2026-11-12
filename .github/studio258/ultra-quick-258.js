/* YAMAN Quick Ledger v2.58.0: pure, legacy-safe validation for fully-paid quick repair entries. */
(function(root, factory){
  var api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;
  if(root)root.QuickLedgerUltraQuick=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  function cents(value) {
    if(value===null||value===undefined||String(value).trim()==='')return NaN;
    var n=Number(value);
    if(!isFinite(n)||n<0||n>100000000000)return NaN;
    return Math.round((n+Number.EPSILON)*100)/100;
  }
  function normalize(input){
    var work=String(input&&input.work||'').trim();
    var total=cents(input&&input.total);
    var cost=(input&&String(input.cost||'').trim()!=='')?cents(input.cost):0;
    var accountId=String(input&&input.accountId||'').trim();
    if(!work)return {ok:false,error:'Kaam / service likhein'};
    if(work.length>240)return {ok:false,error:'Service naam 240 characters se chhota rakhein'};
    if(!isFinite(total)||total<=0)return {ok:false,error:'Received amount 0 se zyada hona chahiye'};
    if(!isFinite(cost))return {ok:false,error:'Cost 0 ya positive amount hona chahiye'};
    if(!accountId)return {ok:false,error:'Payment account select karein'};
    return {ok:true,work:work,total:total,cost:cost,accountId:accountId,received:total,profit:Math.round((total-cost)*100)/100};
  }
  return Object.freeze({VERSION:'2.58.0',normalize:normalize});
});