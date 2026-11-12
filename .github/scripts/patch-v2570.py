from pathlib import Path
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
assets=base/'app/src/main/assets'

def sub(file,a,b):
 p=assets/file;s=p.read_text();n=s.count(a)
 if n!=1:raise Exception(f'{file}: needle match {n} expected 1 : {a[:75]}')
 p.write_text(s.replace(a,b))

# Integrate extra module before compatibility bootstraps main.js.
sub('index.html','  <script src="recovery-256.js?v=2.56.0"></script>','  <script src="recovery-256.js?v=2.57.0"></script>\n  <script src="recovery-257.js?v=2.57.0"></script>')
sub('index.html','  <link rel="stylesheet" href="studio-255.css?v=2.56.0" />','  <link rel="stylesheet" href="studio-255.css?v=2.57.0" />\n  <link rel="stylesheet" href="studio-257.css?v=2.57.0" />')
sub('index.html','              <div id="recoveryDrillResult" class="ql255-audit-result" role="status" aria-live="polite">No recovery drill run yet.</div>', '''              <div id="recoveryDrillResult" class="ql255-audit-result" role="status" aria-live="polite">No recovery drill run yet.</div>
              <details id="recoveryConflictDetails" class="ql257-review hidden">
                <summary>Collection-by-collection review <span aria-hidden="true">⌄</span></summary>
                <div class="ql257-review-body"><div id="recoveryConflictBreakdown"></div><p class="ql257-tip">A review candidate is not proof of a lost transaction. A matching timestamp is not proof that record values match. Nothing is automatically merged or deleted.</p></div>
              </details>
              <button type="button" id="recoveryConflictExportBtn" class="secondary-btn hidden" disabled>Export Read-Only CSV Report</button>''')
# Version revisions everywhere except a hard-coded record schema marker, unnecessary to alter.
sub('main.js', "  // Recovery Drill is strictly read-only. No saveState, restore or REST calls.\n  async function runRecoveryDrill(event){", '''  // A read-only CSV report is held in memory only; no sync or ledger state is written.
  let currentRecoveryReview = null;
  function renderRecoveryBreakdown(review){
    const box=$('#recoveryConflictBreakdown');if(!box)return;
    const categories=['onlyInBackup','onlyOnDevice','backupNewer','deviceNewer','sameTimeDifferentPayload','unknownTimeDifferentPayload','deletedStateMismatch','missingIds'];
    const labels=RECOVERY.reviewLabels;
    const shown=Object.keys(review.byType).filter(type=>categories.some(k=>review.byType[type][k]));
    box.replaceChildren();
    const table=document.createElement('table'),head=document.createElement('thead'),hr=document.createElement('tr');
    ['Collection','Review candidates','Most important reason'].forEach(s=>{const th=document.createElement('th');th.textContent=s;hr.appendChild(th);});head.appendChild(hr);table.appendChild(head);
    const body=document.createElement('tbody');
    shown.forEach(type=>{
      const counts=review.byType[type],tr=document.createElement('tr');
      const populated=categories.filter(k=>counts[k]);
      [type,String(populated.reduce((sum,key)=>sum+counts[key],0)),populated.slice(0,2).map(key=>labels[key]+': '+counts[key]).join(' · ')].forEach((val,i)=>{const td=document.createElement('td');td.textContent=val;if(i===2&&(counts.deletedStateMismatch||counts.sameTimeDifferentPayload))td.className='ql257-risk';tr.appendChild(td);});
      body.appendChild(tr);
    });
    if(!shown.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=3;td.textContent='No record-level review candidates detected';tr.appendChild(td);body.appendChild(tr);}
    table.appendChild(body);box.appendChild(table);
  }
  async function exportRecoveryReview(){
    if(!currentRecoveryReview)return toast('Run and verify a Recovery Drill first','bad');
    try{
      const csv=RECOVERY.reportCsv(currentRecoveryReview),name='Quick_Ledger_Recovery_Review_'+new Date().toISOString().slice(0,10)+'.csv';
      if(window.YamanAndroid?.saveTextFile)window.YamanAndroid.saveTextFile(name,csv,'text/csv');
      else{const blob=new Blob([csv],{type:'text/csv;charset=utf-8'}),url=URL.createObjectURL(blob),link=document.createElement('a');link.href=url;link.download=name;document.body.appendChild(link);link.click();setTimeout(()=>{URL.revokeObjectURL(url);link.remove();},500);}
      toast('Read-only recovery report export requested','good');
    }catch(error){toast('Recovery report export: '+String(error.message||error).slice(0,140),'bad');}
  }
  // Recovery Drill is strictly read-only. No saveState, restore or REST calls.
  async function runRecoveryDrill(event){''')
sub('main.js',"    out.className='ql255-audit-result';out.textContent='Verifying file and comparing record IDs…';", "    currentRecoveryReview=null;const reportDetails=$('#recoveryConflictDetails'),reportBtn=$('#recoveryConflictExportBtn');if(reportDetails)reportDetails.classList.add('hidden');if(reportBtn){reportBtn.disabled=true;reportBtn.classList.add('hidden');}\n    out.className='ql255-audit-result';out.textContent='Verifying file and comparing record IDs…';")
sub('main.js',"      const t=result.totals;\n      out.className='ql255-audit-result ql255-audit-pass';", "      const t=result.totals;\n      currentRecoveryReview=RECOVERY.compareDetailed(workspaceSnapshot(),verified.snapshot);renderRecoveryBreakdown(currentRecoveryReview);if(reportDetails)reportDetails.classList.remove('hidden');if(reportBtn){reportBtn.disabled=false;reportBtn.classList.remove('hidden');}\n      out.className='ql255-audit-result ql255-audit-pass';")
sub('main.js',"+' No records were modified. Timestamp comparison cannot prove accounting equivalence.';", "+' No records were modified. Timestamp comparison cannot prove accounting equivalence. Review record-level candidates below; Export CSV is read-only.';")
sub('main.js', "    $('#recoveryDrillInput')?.addEventListener('change',runRecoveryDrill);", "    $('#recoveryDrillInput')?.addEventListener('change',runRecoveryDrill);\n    $('#recoveryConflictExportBtn')?.addEventListener('click',exportRecoveryReview);")
# Align release version text in current assets; preserve other schema/keys.
for file in ['main.js','ledger-safety-core.js','recovery-256.js','manifest.webmanifest','compat-loader.js','premium-ui.js','studio-252.js','studio-253.js','index.html']:
 p=assets/file
 if p.exists():p.write_text(p.read_text().replace('2.56.0','2.57.0'))
act=base/'app/src/main/java/com/yamangsm/qledger/app/MainActivity.java'
act.write_text(act.read_text().replace('2.56.0','2.57.0'))
g=base/'app/build.gradle.kts';s=g.read_text();assert 'versionCode = 25600' in s and 'versionName = "2.56.0"' in s
s=s.replace('versionCode = 25600','versionCode = 25700').replace('versionName = "2.56.0"','versionName = "2.57.0"');g.write_text(s)
p=base/'package.json';s=p.read_text().replace('"version": "2.56.0"','"version": "2.57.0"');p.write_text(s)
p=base/'README.md';p.write_text(p.read_text()+'''\n\n## v2.57.0 — Read-only Recovery Conflict Report\nVerified Recovery Drill now reviews same-timestamp content differences, deletion-state mismatches and missing IDs across 11 collections, without modifying data. A CSV of record IDs and difference categories can be exported locally (no amounts, names, or backups included). Review candidates are not proof of financial divergence; verify before any restoration.\n''')
print('v2.57.0 source patch applied — original storage keys, accounting and sync APIs unchanged')