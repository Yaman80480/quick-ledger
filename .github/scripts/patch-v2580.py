from pathlib import Path
import re, sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
assets=root/'app/src/main/assets'
html=assets/'index.html'
main=assets/'main.js'
def replace_once(s,a,b,where):
    n=s.count(a)
    if n!=1:raise RuntimeError(f'{where}: expected 1 anchor, found {n}: {a[:90]!r}')
    return s.replace(a,b)
h=html.read_text()
h=replace_once(h,'<form id="repairForm" class="panel form-card active compact-form" data-quick-panel="repair">','<form id="repairForm" class="panel form-card active compact-form ql258-fast" data-quick-panel="repair">','repair form')
h=replace_once(h,'<div class="compact-title"><div><h2>Quick Repair</h2><p>Required fields first — optional details below</p></div><span class="speed-badge">FAST</span></div>', '''<div class="compact-title"><div><h2>Daily Quick Entry</h2><p>Kaam complete hone ke baad record save karein</p></div><span class="speed-badge">FAST</span></div>
          <div class="ql258-modebar"><div><strong id="ql258ModeTitle">Fully paid · Quick mode</strong><small>Customer / IMEI / warranty ki zaroorat nahi</small></div><button type="button" id="ql258ModeToggle" aria-expanded="false" aria-controls="repairForm">More details / Credit</button></div>
          <div class="ql258-suggestion-row ql258-only-fast"><div id="ql258ServicePresets" class="ql258-preset-line" role="group" aria-label="Popular services"></div><button type="button" id="ql258RepeatLast" class="secondary-btn small" disabled>↻ Repeat Last</button></div>
          <p class="ql258-receipt-note ql258-only-fast">Received amount = total automatically. Credit, split payment, inventory aur extra cost ke liye More details kholein.</p>''','repair title')
h=replace_once(h,'<label>Mobile / Repair<input name="device" placeholder="Samsung A12 display" required autofocus /></label>', '<label class="ql258-field-label">Kaam / Service<input name="device" placeholder="LCD Change, Charging, Software..." required autofocus /></label>', 'work input')
h=replace_once(h,'<div class="form-grid two">\n            <label>Customer Total<input name="total"', '<div class="form-grid two ql258-first-row">\n            <label>Received / Bill Total<input name="total"', 'first grid')
h=replace_once(h,'<label><span id="repairPrimaryPaymentLabel">Payment Received</span><input name="received"', '<label class="ql258-hide-fast"><span id="repairPrimaryPaymentLabel">Payment Received</span><input name="received"', 'received label')
h=replace_once(h,'<div class="form-grid two">\n            <label>Other / Manual Part Cost<input name="partsCost"', '<div class="form-grid two ql258-cost-row">\n            <label>Cost (if any)<input name="partsCost"', 'cost grid')
h=replace_once(h,'<label>Gum / Extra Cost<input name="consumables"','<label class="ql258-hide-fast">Gum / Extra Cost<input name="consumables"','gum')
h=replace_once(h,'<button class="primary-btn sticky-save" type="submit">Save Repair</button>', '<button class="primary-btn sticky-save" type="submit">Save Entry</button>', 'save label')
h=replace_once(h,'<button class="active" data-panel="repair">Repair</button>', '<button class="active" data-panel="repair">Quick Work</button>', 'quick tab label')
h=h.replace('Warranty, part quality etc.','Extra note (optional)')
h=replace_once(h,'<script src="ledger-safety-core.js?v=2.57.0"></script>', '<script src="ledger-safety-core.js?v=2.58.0"></script>\n  <script src="ultra-quick-258.js?v=2.58.0"></script>', 'core module')
h=replace_once(h,'<link rel="stylesheet" href="studio-257.css?v=2.57.0" />','<link rel="stylesheet" href="studio-257.css?v=2.58.0" />\n  <link rel="stylesheet" href="studio-258.css?v=2.58.0" />','stylesheet')
h=h.replace('2.57.0','2.58.0')
html.write_text(h)
s=main.read_text()
s=replace_once(s,"const RECOVERY = globalThis.QuickLedgerRecovery;", "const RECOVERY = globalThis.QuickLedgerRecovery;\n  const ULTRA = globalThis.QuickLedgerUltraQuick;\n  if (!ULTRA || ULTRA.VERSION !== CFG.version) throw new Error('Ultra Quick validation module missing');", 'quick validator ref')
# Mode methods only hide optional fields; same validated finance transaction endpoint.
fast_funcs='''
  // v2.58.0: quick is a presentation of the EXISTING audited repair form.
  // No alternative financial save path, storage key or cloud sync procedure.
  function setUltraQuickAdvanced(enabled) {
    const form = $('#repairForm'); if(!form)return;
    form.classList.toggle('ql258-advanced', !!enabled);
    form.classList.toggle('ql258-fast', !enabled);
    const toggle=$('#ql258ModeToggle'),title=$('#ql258ModeTitle');
    if(toggle){toggle.textContent=enabled?'Return to Quick':'More details / Credit';toggle.setAttribute('aria-expanded',String(!!enabled));}
    if(title)title.textContent=enabled?'Detailed / credit entry':'Fully paid · Quick mode';
    updateRepairPreview();
  }

  function renderUltraQuickPresets() {
    const box=$('#ql258ServicePresets');if(!box)return;
    const labels=['LCD Change','Charging','Software','CPU Work'];
    const histogram=new Map();
    activeTransactions().filter(t=>t.kind==='REPAIR'&&!t.deletedAt).forEach(t=>{
      const label=String(t.service||'').trim();
      if(label && label!=='Repair / Service' && label.length<=35)histogram.set(label,(histogram.get(label)||0)+1);
    });
    [...histogram.entries()].sort((a,b)=>b[1]-a[1]).slice(0,2).forEach(([label])=>{if(!labels.includes(label))labels.push(label);});
    box.textContent='';
    labels.forEach(label=>{const btn=document.createElement('button');btn.type='button';btn.textContent=label;btn.dataset.ql258Service=label;box.appendChild(btn);});
    const last=activeTransactions().filter(t=>t.kind==='REPAIR'&&t.quickEntryMode==='fast'&&!t.deletedAt).sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||'')))[0];
    const repeat=$('#ql258RepeatLast'); if(repeat)repeat.disabled=!last;
  }

  function bindUltraQuickEntry() {
    const f=$('#repairForm'), toggle=$('#ql258ModeToggle'), chips=$('#ql258ServicePresets');if(!f||!toggle||!chips)return;
    toggle.addEventListener('click',()=>{
      const advanced=f.classList.contains('ql258-advanced');
      if(!advanced){setUltraQuickAdvanced(true);return;}
      const hasExtra=!!(valueOf(f,'customerId')||valueOf(f,'customer')||valueOf(f,'phone')||valueOf(f,'note')||valueOf(f,'otherCost')||valueOf(f,'consumables')||valueOf(f,'barterValue')||valueOf(f,'received2')||repairInventoryParts.length || num(valueOf(f,'received'))!==num(valueOf(f,'total')));
      if(hasExtra && !window.confirm('Quick mode mein fully-paid entry hogi. Customer, credit aur additional details clear honge. Continue?'))return;
      const keep={device:valueOf(f,'device'),total:valueOf(f,'total'),partsCost:valueOf(f,'partsCost'),accountId:valueOf(f,'accountId')};
      f.reset();clearRepairInventoryParts();delete f.elements.received.dataset.manual;delete f.elements.received2.dataset.manual;setSplitPaymentVisible(false);setDefaultDates();setSelectDefault(f);
      Object.keys(keep).forEach(k=>setFormValue(f,k,keep[k]));setFormValue(f,'received',keep.total);
      setUltraQuickAdvanced(false);
    });
    chips.addEventListener('click',e=>{
      const button=e.target.closest('[data-ql258-service]');if(!button)return;
      const value=button.dataset.ql258Service;
      setFormValue(f,'device',value);setFormValue(f,'service',value);
      f.elements.device.dispatchEvent(new Event('input',{bubbles:true}));
      f.elements.total.focus();
    });
    $('#ql258RepeatLast')?.addEventListener('click',()=>{
      const last=activeTransactions().filter(t=>t.kind==='REPAIR'&&t.quickEntryMode==='fast'&&!t.deletedAt).sort((a,b)=>String(b.createdAt||'').localeCompare(String(a.createdAt||'')))[0];
      if(!last)return toast('No previous quick entry found','bad');
      setFormValue(f,'device',last.device||last.service||'');setFormValue(f,'service',last.service||last.device||'');
      setFormValue(f,'total',last.revenue||last.amount||'');
      setFormValue(f,'partsCost',last.manualPartsCost||'');
      const accountId=last.paymentBreakdown?.[0]?.accountId;
      if(accountId && accountById(accountId))setFormValue(f,'accountId',accountId);
      f.elements.total.dispatchEvent(new Event('input',{bubbles:true}));
      toast('Last entry prefilled. Review amount before Save.','good');
    });
    setUltraQuickAdvanced(false);
    renderUltraQuickPresets();
  }

'''
anchor='  function showQuickPanel(name, options = {}) {'
s=replace_once(s,anchor,fast_funcs+anchor,'insert quick funcs')
s=replace_once(s,'    showEditingBanner(t, panel);','    showEditingBanner(t, panel);\n    if(panel===\'repair\')setUltraQuickAdvanced(true);','edit advanced')
s=replace_once(s,"    showView('quick'); showQuickPanel(panel);\n    const form = panel === 'repair'", "    showView('quick'); showQuickPanel(panel);\n    if(panel==='repair')setUltraQuickAdvanced(true);\n    const form = panel === 'repair'", 'customer route advanced')
s=replace_once(s,"showQuickPanel('repair');addRepairInventoryPart(inventoryUse.dataset.inventoryUse)","showQuickPanel('repair');setUltraQuickAdvanced(true);addRepairInventoryPart(inventoryUse.dataset.inventoryUse)", 'inventory advanced')
s=replace_once(s,"      const f = e.currentTarget;\n      const total = round(valueOf(f, 'total'));", """      const f = e.currentTarget;
      if(f.classList.contains('ql258-fast')){
        const draft=ULTRA.normalize({work:valueOf(f,'device'),total:valueOf(f,'total'),cost:valueOf(f,'partsCost'),accountId:valueOf(f,'accountId')});
        if(!draft.ok)return toast(draft.error,'bad');
        setFormValue(f,'device',draft.work);setFormValue(f,'service',draft.work);
        setFormValue(f,'total',draft.total);setFormValue(f,'received',draft.received);
        setFormValue(f,'partsCost',draft.cost);setFormValue(f,'received2','');
        // Fast-only rows are fully-paid, no supplier/customer credit or inventory movement.
      }
      const total = round(valueOf(f, 'total'));""",'repair submit preflight')
s=replace_once(s,"kind: 'REPAIR', repairId:state.transactions", "kind: 'REPAIR', quickEntryMode:f.classList.contains('ql258-fast')?'fast':'detailed', repairId:state.transactions", 'mark quick transaction')
s=replace_once(s,":'pending', imei:valueOf(f,'imei').trim()",":(f.classList.contains('ql258-fast')?'collected':'pending'), imei:valueOf(f,'imei').trim()",'fast entry already completed')
s=replace_once(s,"updateRepairPreview(); finishQuickWorkflow('repair');", "updateRepairPreview(); renderUltraQuickPresets(); finishQuickWorkflow('repair');", 'post save')
s=replace_once(s,'bindUi(); bindForms(); bindV29SafetyFeatures();','bindUi(); bindForms(); bindUltraQuickEntry(); bindV29SafetyFeatures();','bind quick')
s=s.replace("version: '2.57.0'", "version: '2.58.0'")
s=s.replace("RECOVERY.VERSION !== '2.57.0'", "RECOVERY.VERSION !== '2.58.0'")
main.write_text(s)
# existing app source versions including safety module and recovery core must match.
for path in [assets/'ledger-safety-core.js',assets/'recovery-256.js',assets/'recovery-257.js',assets/'compat-loader.js',assets/'manifest.webmanifest',assets/'service-worker.js',root/'package.json',root/'README.md',root/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java']:
    if path.exists():path.write_text(path.read_text().replace('2.57.0','2.58.0'))
gradle=root/'app/build.gradle.kts';g=gradle.read_text();g=replace_once(g,'versionCode = 25700','versionCode = 25800','gradle version');g=g.replace('versionName = "2.57.0"','versionName = "2.58.0"');gradle.write_text(g)
print('Applied Ultra Quick v2.58.0: original ledger save, optional details and storage keys preserved')