#!/usr/bin/env python3
"""Apply v2.56.0 quick-entry durability + inventory guards to v2.55.0 source.
No ledger storage key, schema, account balance, Supabase payload, or keystore change.
"""
import sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '/mnt/data/ql_v2560_work')
assets=root/'app/src/main/assets'
main=assets/'main.js'; index=assets/'index.html'
s=main.read_text(); h=index.read_text()

def once(src, old, new, label):
    n=src.count(old)
    if n!=1: raise RuntimeError(f'{label} expected 1 match; found {n}')
    return src.replace(old,new,1)

# 1. Never fire side effects during an atomic save. Persist before render/toast/sync.
s=once(s,
    "    saveState(); renderAll(); toast(wasEditing ? 'Entry updated with audit history' : 'Entry saved locally', 'good');",
    "    saveState();\n    if (!atomicOperation) renderAll();",
    'move premature success toast')
s=once(s,
    "    afterAtomicCommit(() => { recentOperationFingerprints.set(operationFingerprint(tx), Date.now());",
    "    afterAtomicCommit(() => { toast(wasEditing ? 'Entry updated with audit history' : 'Entry saved locally', 'good'); recentOperationFingerprints.set(operationFingerprint(tx), Date.now());",
    'commit-gated success toast')
s=once(s,
    "    if (state.cloud.session) syncNow(true);\n    return full;\n  }",
    "    // An atomic form schedules cloud sync only in runAtomicOperation AFTER persistState.\n    // Never upload a transaction which localStorage has not acknowledged.\n    if (state.cloud.session && !atomicOperation) syncNow(true);\n    return full;\n  }",
    'block precommit cloud sync')

# 2. Share input/stock validity logic, loaded for both Android 10 legacy and modern JS.
s=once(s,
    "  const SAFETY = globalThis.QuickLedgerSafety;\n  if (!SAFETY || SAFETY.VERSION !== CFG.version) throw new Error('Quick Ledger safety core missing or version mismatch');",
    "  const SAFETY = globalThis.QuickLedgerSafety;\n  if (!SAFETY || SAFETY.VERSION !== CFG.version) throw new Error('Quick Ledger safety core missing or version mismatch');\n  const ENTRY_GUARD = globalThis.QuickLedgerEntryGuard;\n  if (!ENTRY_GUARD || ENTRY_GUARD.VERSION !== CFG.version) throw new Error('Quick Entry safety module missing or version mismatch');",
    'guard module requirement')

# Prevent silently turning invalid -5, 0, blank, >available, too-fine quantity into positive 0.01 or 1.
old="""  function renderRepairInventoryParts(){const box=$('#repairInventoryParts');if(!box)return;const errors=[];box.innerHTML=repairInventoryParts.length?repairInventoryParts.map((p,idx)=>{const item=inventoryById(p.itemId);if(!item){errors.push('Selected inventory item missing');return '';}const available=inventoryAvailableBeforeEditing(item.id),qty=Math.max(0.01,num(p.qty)||1);if(qty>available)errors.push(`${item.name}: available ${available}, selected ${qty}`);return `<div class="repair-inventory-part-row" data-repair-part-row="${idx}"><div><strong>${esc(item.name)}</strong><small>${item.location?`${esc(item.location)} • `:''}Available ${esc(available)} • Avg ${esc(money(item.avgCost))}</small></div><input type="number" min="0.01" max="${esc(available)}" step="0.01" value="${esc(qty)}" data-repair-part-qty="${idx}" aria-label="Quantity"><button type="button" class="text-danger" data-remove-repair-part="${idx}">×</button></div>`;}).join(''):'<div class="muted">No inventory part selected.</div>';
    const invCost=repairInventoryPartsCost(),manual=Math.max(0,round(valueOf($('#repairForm'),'partsCost')));if($('#repairInventoryPartsCost'))$('#repairInventoryPartsCost').textContent=money(invCost);if($('#repairTotalPartsCost'))$('#repairTotalPartsCost').textContent=money(invCost+manual);setInlineValidation('#repairInventoryValidation',errors);return errors;}"""
new="""  function renderRepairInventoryParts(){const box=$('#repairInventoryParts');if(!box)return[];
    const seen=new Set(), errors=[];
    // Do not destroy a focused quantity input at every keystroke: Android IME loses focus.
    const preserveInputFocus=Boolean(box.contains(document.activeElement)&&document.activeElement?.hasAttribute('data-repair-part-qty'));
    const content=repairInventoryParts.length?repairInventoryParts.map((p,idx)=>{
      const item=inventoryById(p.itemId);if(!item){errors.push('Selected inventory item missing');return '';}
      const id=String(item.id),available=inventoryAvailableBeforeEditing(id);
      if(seen.has(id))errors.push(item.name+': same part selected twice');else seen.add(id);
      const check=ENTRY_GUARD.partQuantity(p.qty,available,item.name);
      if(!check.ok)errors.push(check.error);
      const raw=String(p.qty==null?'':p.qty);
      return `<div class="repair-inventory-part-row" data-repair-part-row="${idx}"><div><strong>${esc(item.name)}</strong><small>${item.location?`${esc(item.location)} • `:''}Available ${esc(available)} • Avg ${esc(money(item.avgCost))}</small></div><input type="number" min="0.001" max="${esc(available)}" step="0.001" value="${esc(raw)}" data-repair-part-qty="${idx}" aria-label="Quantity"><button type="button" class="text-danger" data-remove-repair-part="${idx}">×</button></div>`;
    }).join(''):'<div class="muted">No inventory part selected.</div>';
    if(!preserveInputFocus)box.innerHTML=content;
    const invCost=repairInventoryPartsCost(),manual=Math.max(0,round(valueOf($('#repairForm'),'partsCost')));
    if($('#repairInventoryPartsCost'))$('#repairInventoryPartsCost').textContent=money(invCost);
    if($('#repairTotalPartsCost'))$('#repairTotalPartsCost').textContent=money(invCost+manual);
    setInlineValidation('#repairInventoryValidation',errors);
    return errors;
  }"""
s=once(s,old,new,'repair inventory UI + validation')
s=once(s,
    "else repairInventoryParts.push({itemId:item.id,qty:1});renderRepairInventoryParts();updateRepairPreview();",
    "else repairInventoryParts.push({itemId:item.id,qty:Math.min(1,available)});renderRepairInventoryParts();updateRepairPreview();",
    'respect fractional stock on newly selected part')
s=once(s,
    'function repairInventoryMovements(){return repairInventoryParts.map(p=>{const item=inventoryById(p.itemId);return{itemId:p.itemId,qty:-Math.max(0.01,num(p.qty)),unitCost:Math.max(0,round(item?.avgCost))};});}',
    'function repairInventoryMovements(){return repairInventoryParts.map(p=>{const item=inventoryById(p.itemId);return{itemId:p.itemId,qty:-roundQty(Number(p.qty)),unitCost:Math.max(0,round(item?.avgCost))};});}',
    'inventory exact persisted quantity')
s=once(s,
    'itemId:p.itemId,name:item?.name||\'\',qty:Math.max(0.01,num(p.qty)),unitCost',
    'itemId:p.itemId,name:item?.name||\'\',qty:roundQty(Number(p.qty)),unitCost',
    'audit exact persisted qty')
s=once(s,
    "repairInventoryParts[idx].qty=Math.max(0.01,num(input.value)||1);updateRepairPreview();",
    "repairInventoryParts[idx].qty=input.value;updateRepairPreview();",
    'preserve raw input / validation')
s=once(s,
    "$('#repairDuePreview').textContent=money(due);renderRepairInventoryParts();",
    "$('#repairDuePreview').textContent=money(due);const stockErrors=renderRepairInventoryParts();",
    'collect live stock errors')
s=once(s,
    "if(submit)submit.disabled=errors.length>0||!valueOf(f,'device').trim()||total<=0;",
    "if(submit)submit.disabled=errors.length>0||stockErrors.length>0||!valueOf(f,'device').trim()||total<=0;",
    'block invalid repair submission')

# Read raw form values before conversion; input type=number can still be manually set by browser scripts.
s=once(s,
    "      const f = e.currentTarget;\n      const total = round(valueOf(f, 'total'));",
    "      const f = e.currentTarget;\n      const badInput=ENTRY_GUARD.nonnegativeFields(f,['total','received','received2','partsCost','consumables','otherCost','barterValue']);\n      if(badInput)return toast(badInput,'bad');\n      if(!valueOf(f,'device').trim())return toast('Mobile / Repair description required hai','bad');\n      const total = round(valueOf(f, 'total'));",
    'repair raw input safety')
s=once(s,
    "      e.preventDefault(); if (!requirePermission('sales') || !roleCanWriteTransaction('SALE')) return; const f=e.currentTarget;",
    "      e.preventDefault(); if (!requirePermission('sales') || !roleCanWriteTransaction('SALE')) return; const f=e.currentTarget;\n      const badInput=ENTRY_GUARD.nonnegativeFields(f,['total','received','received2','cost','quantity']);if(badInput)return toast(badInput,'bad');",
    'sale raw input safety')
s=once(s,
    "    $('#expenseForm').addEventListener('submit', atomicForm(e => {\n      e.preventDefault(); const f = e.currentTarget; const amount = round(valueOf(f, 'amount'));",
    "    $('#expenseForm').addEventListener('submit', atomicForm(e => {\n      e.preventDefault(); const f = e.currentTarget; const badInput=ENTRY_GUARD.nonnegativeFields(f,['amount']);if(badInput)return toast(badInput,'bad'); const amount = round(valueOf(f, 'amount'));",
    'expense raw input safety')

# Keep monotonic versioning consistent with Android and legacy WebView cache.
s=s.replace("2.55.0","2.56.0")
main.write_text(s)
h=once(h,'  <script src="ledger-safety-core.js?v=2.55.0"></script>',
       '  <script src="ledger-safety-core.js?v=2.55.0"></script>\n  <script src="quick-entry-guard.js?v=2.55.0"></script>',
       'load entry safety module before compat loader')
h=h.replace('2.55.0','2.56.0')
index.write_text(h)

# version-only updates; no cloud schema, record ids, sync merge logic or storage key changes.
for p in [assets/'ledger-safety-core.js', assets/'compat-loader.js', assets/'service-worker.js', assets/'manifest.webmanifest',root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java',root/'package.json',root/'package-lock.json']:
    if p.exists(): p.write_text(p.read_text().replace('2.55.0','2.56.0'))
gradle=root/'app/build.gradle.kts'; g=gradle.read_text()
assert 'versionCode = 25500' in g and 'versionName = "2.55.0"' in g
gradle.write_text(g.replace('versionCode = 25500','versionCode = 25600').replace('versionName = "2.55.0"','versionName = "2.56.0"'))
(assets/'quick-entry-guard.js').write_text('''/* YAMAN Quick Ledger v2.56.0 — pure input guard, compatible with old WebView */
(function(root,factory){
  var api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;
  if(root)root.QuickLedgerEntryGuard=api;
})(typeof window!=='undefined'?window:(typeof globalThis!=='undefined'?globalThis:null),function(){
  'use strict';
  var VERSION='2.56.0';
  function partQuantity(raw,available,name){
    var title=String(name||'Inventory part');
    var input=String(raw==null?'':raw).trim();
    if(!input)return {ok:false,error:title+': quantity required'};
    var q=Number(input),a=Number(available);
    if(!isFinite(q)||q<=0)return {ok:false,error:title+': positive quantity required'};
    if(!isFinite(a)||a<0)return {ok:false,error:title+': stock unavailable'};
    if(Math.abs(q-Math.round(q*1000)/1000)>0.0000001)return {ok:false,error:title+': maximum 3 decimal places allowed'};
    if(q>a+0.000001)return {ok:false,error:title+': available '+a+', selected '+q};
    return {ok:true,quantity:Math.round(q*1000)/1000};
  }
  function nonnegativeFields(form,names){
    var list=Array.isArray(names)?names:[];
    for(var i=0;i<list.length;i++){
      var k=list[i],el=form&&form.elements&&(form.elements.namedItem?form.elements.namedItem(k):form.elements[k]);
      if(!el||typeof el.value==='undefined')continue;
      var raw=String(el.value).trim();
      if(!raw)continue;
      var v=Number(raw);
      if(!isFinite(v)||v<0)return k+': valid non-negative amount enter karein';
    }
    return '';
  }
  return {VERSION:VERSION,partQuantity:partQuantity,nonnegativeFields:nonnegativeFields};
});
''')
print('Patched v2.56.0 with commit-gated sync and lossless strict repair inventory validation')