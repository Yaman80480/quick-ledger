(function(root){
  'use strict';
  // Pure, read-only validation for the compact Khata payment sheet.
  // Actual transactions MUST go through the existing audited receiveForm/payForm.
  var VERSION='2.61.0';
  function roundMoney(x){var v=Number(x);return Number.isFinite(v)?Math.round((v+Number.EPSILON)*100)/100:NaN;}
  function due(balance){var v=roundMoney(balance);return Number.isFinite(v)&&v>0?v:0;}
  function validate(kind,balance,amount){
    if(kind!=='customer'&&kind!=='supplier')return {ok:false,reason:'Unknown khata type'};
    var current=due(balance),paid=roundMoney(amount);
    if(!current)return {ok:false,reason:'This khata has no positive due',due:0,after:0};
    if(!Number.isFinite(paid)||paid<=0)return {ok:false,reason:'Enter an amount greater than zero',due:current,after:current};
    if(paid>current)return {ok:false,reason:'Payment exceeds current due',due:current,after:current};
    return {ok:true,due:current,amount:paid,after:roundMoney(current-paid),kind:kind};
  }
  function position(kind,balance){
    var v=roundMoney(balance);v=Number.isFinite(v)?v:0;
    if(kind==='supplier')return v>0?'Dena hai':v<0?'Supplier se lena hai':'Clear';
    return v>0?'Customer se lena hai':v<0?'Customer advance':'Clear';
  }
  root.QuickLedgerKhata=Object.freeze({VERSION:VERSION,due:due,validate:validate,position:position});
})(typeof globalThis!=='undefined'?globalThis:this);