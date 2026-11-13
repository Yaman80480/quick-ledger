'use strict';
const cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const tests=['ledger_calculation_test.js','workflow_supplier_twoway_regression_test.js','v2_61_0_accounting_audit_regression.js','v2_61_0_one_tap_khata_test.js'];
let failures=0;
for(const t of tests){console.log('\n=== '+t+' ===');const r=cp.spawnSync(process.execPath,[path.join(root,'tests',t)],{stdio:'inherit',cwd:root});if(r.status!==0)failures++;}
if(failures)process.exit(1);
console.log('\nPASS v2.61.0 Quick Khata + Accounting regression suites');
