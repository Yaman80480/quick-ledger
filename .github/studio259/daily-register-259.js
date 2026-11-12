/* YAMAN Quick Ledger v2.59.0 — read-only daily register calculations.
   No writes, persistence, cloud operations or accounting entries. */
(function (root) {
  'use strict';
  function number(value) { var n = Number(value); return isFinite(n) ? n : 0; }
  function round(value) { return Math.round((number(value) + (number(value) < 0 ? -1 : 1) * 1e-9) * 100) / 100; }
  function datePart(value) { return /^\d{4}-\d{2}-\d{2}$/.test(String(value || '').slice(0, 10)) ? String(value).slice(0, 10) : ''; }
  function dateLocal(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function daysBack(today, amount) {
    var valid = datePart(today), d = valid ? new Date(Number(valid.slice(0,4)), Number(valid.slice(5,7))-1, Number(valid.slice(8,10)), 12) : new Date();
    d.setDate(d.getDate() - amount);
    return dateLocal(d);
  }
  function range(scope, today, custom) {
    var t = datePart(today) || dateLocal(new Date()), c = datePart(custom) || t;
    if (scope === 'all') return { from:'0000-01-01', to:'9999-12-31', label:'All history' };
    if (scope === 'yesterday') return { from:daysBack(t,1), to:daysBack(t,1), label:'Yesterday' };
    if (scope === 'week') return { from:daysBack(t,6), to:t, label:'Last 7 days' };
    if (scope === 'month') return { from:t.slice(0,7)+'-01', to:t, label:'This month' };
    if (scope === 'custom') return { from:c, to:c, label:'Selected date' };
    return { from:t, to:t, label:'Today' };
  }
  function inRange(transaction, r) {
    var date = datePart(transaction && transaction.date);
    return !!date && date >= r.from && date <= r.to;
  }
  function summarize(transactions, isReversed) {
    var total = { count:0, counted:0, reversed:0, billed:0, received:0, cost:0, profit:0, expenses:0, dueReceived:0, supplierPaid:0, repairs:0, sales:0 };
    (transactions || []).forEach(function(t) {
      if (!t || t.deletedAt) return;
      total.count++;
      if (t.kind === 'REVERSAL' || (isReversed && isReversed(t))) { total.reversed++; return; }
      total.counted++;
      if (t.kind === 'REPAIR' || t.kind === 'SALE') {
        total.billed += number(t.revenue);
        total.received += number(t.cashReceived);
        total.cost += t.kind === 'REPAIR' ? number(t.partsCost) + number(t.consumablesCost) + number(t.otherJobCost) : number(t.saleCost);
        total.profit += number(t.profit);
        if (t.kind === 'REPAIR') total.repairs++; else total.sales++;
      } else if (t.kind === 'EXPENSE') total.expenses += number(t.businessExpense != null ? t.businessExpense : t.amount);
      else if (t.kind === 'RECEIVABLE_COLLECTION') total.dueReceived += number(t.amount);
      else if (t.kind === 'PAYABLE_PAYMENT') total.supplierPaid += number(t.amount);
    });
    ['billed','received','cost','profit','expenses','dueReceived','supplierPaid'].forEach(function(k){ total[k] = round(total[k]); });
    return total;
  }
  var api = Object.freeze({ VERSION:'2.59.0', range:range, daysBack:daysBack, inRange:inRange, summarize:summarize });
  root.QuickLedgerDailyRegister = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);