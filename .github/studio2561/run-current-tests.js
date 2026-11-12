"use strict";
const cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_56_1_recovery_safety_test.js','v2_56_1_entry_durability.js'];
let failed=0;
for(const file of tests){console.log('\n=== '+file+' ===');const r=cp.spawnSync(process.execPath,[path.join(root,'tests',file)],{cwd:root,stdio:'inherit'});if(r.status!==0)failed++;}
if(failed){console.error('FAIL '+failed+' current-release tests');process.exit(1);}
console.log('PASS all v2.56.1 regression suites');