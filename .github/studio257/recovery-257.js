/* YAMAN Quick Ledger v2.57.0 — local-only backup record comparison.
 * Read-only module. It never restores, mutates ledgers, writes storage or sends data.
 * Differences are review candidates, NOT proof of a cloud or accounting conflict.
 */
(function (root, factory) {
  'use strict';
  var base = root && root.QuickLedgerRecovery;
  if (!base && typeof module === 'object' && module.exports) base = require('./recovery-256.js');
  var extension = factory(base);
  if (base) Object.keys(extension).forEach(function (key) { base[key] = extension[key]; });
  if (typeof module === 'object' && module.exports) module.exports = extension;
}(typeof globalThis !== 'undefined' ? globalThis : this, function (base) {
  'use strict';
  if (!base || !Array.isArray(base.KEYS)) throw Error('Recovery safety core is required');
  var LABELS = {
    onlyInBackup: 'Only in backup', onlyOnDevice: 'Only on device',
    backupNewer: 'Backup timestamp newer', deviceNewer: 'Device timestamp newer',
    sameTimeDifferentPayload: 'Same timestamp, content differs',
    unknownTimeDifferentPayload: 'Unclear timestamp, content differs',
    deletedStateMismatch: 'Deleted / active state differs',
    missingIds: 'Rows without a usable ID'
  };
  var KINDS = Object.keys(LABELS);
  function blank() { var v={}; KINDS.forEach(function (key) { v[key]=0; }); return v; }
  function timestamp(row) {
    var date = Date.parse(String((row && (row.updatedAt || row.createdAt)) || ''));
    return Number.isFinite(date) ? date : null;
  }
  function deleted(row) { return Boolean(row && (row.deletedAt || row.deleted_at)); }
  // Sorting keys makes this a stable structural comparison, not an accounting audit.
  function normalize(value) {
    if (Array.isArray(value)) return value.map(normalize);
    if (value && typeof value === 'object') {
      var out={}; Object.keys(value).sort().forEach(function (key) {
        if (['updatedAt','createdAt','cloudUpdatedAt','localDirtyAt','lastSyncedAt'].indexOf(key) >= 0) return;
        if (key === '__proto__' || key === 'constructor' || key === 'prototype') return;
        out[key] = normalize(value[key]);
      }); return out;
    }
    return value;
  }
  function contentSame(a,b) { return JSON.stringify(normalize(a)) === JSON.stringify(normalize(b)); }
  function sanitizedId(value) { return String(value == null ? '' : value).slice(0,160); }
  function asIndex(items) {
    var index = Object.create(null),missing=0;
    (Array.isArray(items)?items:[]).forEach(function (row) {
      if (!row || row.id == null || !String(row.id).trim()) { missing++; return; }
      index['$'+String(row.id)] = row;
    });
    return {index:index,missing:missing};
  }
  function compareDetailed(current, backup, maxDetails) {
    var limit = Number.isSafeInteger(maxDetails) && maxDetails>=0 ? Math.min(10000,maxDetails) : 3000;
    var details=[], byType={}, totals=blank(), detailTruncated=false;
    var keys=base.KEYS.slice();
    keys.forEach(function (type) {
      var device=asIndex(current && current[type]),source=asIndex(backup && backup[type]),counts=blank();
      var missing=device.missing+source.missing;
      counts.missingIds += missing; totals.missingIds += missing;
      function record(id, kind, a, b) {
        counts[kind]++; totals[kind]++;
        if (details.length>=limit) {detailTruncated=true;return;}
        details.push({collection:type, id:sanitizedId(id), status:kind, deviceAt:timestamp(a)===null?'':new Date(timestamp(a)).toISOString(), backupAt:timestamp(b)===null?'':new Date(timestamp(b)).toISOString()});
      }
      Object.keys(source.index).forEach(function (k) {
        var id=k.slice(1), b=source.index[k],a=device.index[k];
        if (!Object.prototype.hasOwnProperty.call(device.index,k)) {record(id,'onlyInBackup',null,b);return;}
        if (deleted(a)!==deleted(b)) {record(id,'deletedStateMismatch',a,b);return;}
        if (contentSame(a,b)) return;
        var at=timestamp(a),bt=timestamp(b);
        if(at!==null&&bt!==null){
          if(bt>at)record(id,'backupNewer',a,b);
          else if(at>bt)record(id,'deviceNewer',a,b);
          else record(id,'sameTimeDifferentPayload',a,b);
        } else record(id,'unknownTimeDifferentPayload',a,b);
      });
      Object.keys(device.index).forEach(function (k){
        if(!Object.prototype.hasOwnProperty.call(source.index,k))record(k.slice(1),'onlyOnDevice',device.index[k],null);
      });
      byType[type]=counts;
    });
    return {version:'2.57.0',totals:totals,byType:byType,details:details,detailTruncated:detailTruncated,readOnly:true,
      warning:'Review candidates only. Timestamp or structural differences do not prove accounting conflicts. No records modified.'};
  }
  function csvCell(value) {
    var s=String(value == null ? '' : value).replace(/[\r\n\u2028\u2029]+/g,' ');
    if (/^[\s]*[=+@\-\t]/.test(s))s="'"+s; // Prevent formula execution in Excel/Sheets.
    return '"'+s.replace(/"/g,'""')+'"';
  }
  function reportCsv(report) {
    if(!report || !report.readOnly || !Array.isArray(report.details)) throw Error('No verified read-only recovery report');
    var rows=[['Collection','Record ID','Review Category','Device Timestamp','Backup Timestamp'].map(csvCell).join(',')];
    report.details.forEach(function (d){rows.push([d.collection,d.id,LABELS[d.status]||d.status,d.deviceAt,d.backupAt].map(csvCell).join(','));});
    if(report.detailTruncated)rows.push(['NOTE','Report is truncated; do not treat it as a complete inventory','','',''].map(csvCell).join(','));
    return '\ufeff'+rows.join('\r\n');
  }
  return {compareDetailed:compareDetailed,reportCsv:reportCsv,reviewLabels:LABELS};
}));