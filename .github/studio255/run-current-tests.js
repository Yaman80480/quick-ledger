'use strict';
// Current-release regression suite. Historical version-gate tests stay in tests/
// and can be run individually against the matching historical release.
const cp=require('node:child_process');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_55_0_backup_multidevice_test.js'];
let failed=0;
for(const test of tests){
  console.log('\n=== '+test+' ===');
  const r=cp.spawnSync(process.execPath,[path.join(root,'tests',test)],{stdio:'inherit',cwd:root});
  if(r.status!==0)failed++;
}
if(failed){console.error('FAIL '+failed+' current release test(s)');process.exit(1);}
console.log('\nPASS '+tests.length+' current-release test files');