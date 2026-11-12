'use strict';
const cp=require('node:child_process');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_56_0_entry_durability.js'];
let failed=0;
for(const test of tests){
 const run=cp.spawnSync(process.execPath,[path.join(root,'tests',test)],{stdio:'inherit',cwd:root});
 if(run.status!==0) failed++;
}
if(failed){console.error('FAIL '+failed+' current-version tests');process.exit(1);}
console.log('PASS current v2.56.0 suite');