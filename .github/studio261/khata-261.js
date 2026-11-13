/* YAMAN Quick Ledger v2.61.0 — pure, read-only Khata UI helpers.
 * No save, cloud, storage, ledger mutation or network operations.
 * ES5 syntax for Android 10 / old WebView compatibility.
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.QuickLedgerKhata = api;
})(typeof window !== 'undefined' ? window : typeof globalThis !== 'undefined' ? globalThis : null, function () {
  'use strict';
  var VERSION = '2.61.0';
  function cents(value) {
    var n = Number(value);
    if (!isFinite(n)) return 0;
    return Math.round(n * 100);
  }
  function primaryAction(type, balance) {
    var b = cents(balance);
    if (type === 'customer') {
      return b > 0 ? { action: 'customer-receive', label: 'Receive' } : { action: 'open-customer', label: 'Ledger' };
    }
    if (type === 'supplier') {
      if (b > 0) return { action: 'supplier-pay', label: 'Pay' };
      if (b < 0) return { action: 'supplier-receive', label: 'Receive' };
      return { action: 'open-supplier', label: 'Ledger' };
    }
    return { action: '', label: 'Ledger' };
  }
  function fullAmount(type, balance) {
    var b = cents(balance);
    if (type === 'customer-due' || type === 'supplier-due') return Math.max(0, b) / 100;
    if (type === 'supplier-credit') return Math.max(0, -b) / 100;
    return 0;
  }
  function searchableRow(row) {
    if (!row) return '';
    return [row.title, row.subtitle, row.detail, row.customerDetail, row.date,
      row.amount === undefined ? '' : String(row.amount),
      row.balanceAfter === undefined ? '' : String(row.balanceAfter)]
      .filter(Boolean).join(' ').toLowerCase();
  }
  function filterRows(rows, query) {
    var list = Array.isArray(rows) ? rows : [];
    var terms = String(query || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) return list.slice();
    return list.filter(function (row) {
      var haystack = searchableRow(row);
      return terms.every(function (term) { return haystack.indexOf(term) !== -1; });
    });
  }
  return Object.freeze({ VERSION: VERSION, primaryAction: primaryAction, fullAmount: fullAmount, filterRows: filterRows });
});