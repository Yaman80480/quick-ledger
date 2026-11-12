'use strict';
const cp=require('node:child_process'),path=require('node:path'),root=path.resolve(__dirname,'..');
const tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_57_0_recovery_conflict_report_test.js'];
let failed=0;for(const t of tests){console.log('\n=== '+t+' ===');const r=cp.spawnSync(process.execPath,[path.join(root,'tests',t)],{stdio:'inherit',cwd:root});if(r.status!==0)failed++;}
if(failed){console.error('FAIL '+failed+' release tests');process.exit(1);}console.log('\nPASS '+tests.length+' v2.57.0 test files');