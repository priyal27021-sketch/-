import React from 'react';

function formatCurrency(value) {
  if (value === undefined || value === null) return '$0';
  const prefix = value < 0 ? '-$' : '$';
  return prefix + Math.abs(value).toLocaleString('en-CA', { maximumFractionDigits: 0 });
}

function TransactionTable({ transactions }) {
  if (!transactions || transactions.length === 0) {
    return (
      <div className="card">
        <div className="empty-state">
          <div className="empty-state-icon">📋</div>
          <div className="empty-state-title">No transactions to display</div>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-title">Recent Transactions</span>
        <span style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
          {transactions.length} shown
        </span>
      </div>
      <div className="card-body">
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Description</th>
                <th>Category</th>
                <th style={{ textAlign: 'right' }}>Withdrawal</th>
                <th style={{ textAlign: 'right' }}>Deposit</th>
                <th style={{ textAlign: 'right' }}>Balance</th>
              </tr>
            </thead>
            <tbody>
              {transactions.map((txn, i) => (
                <tr key={i}>
                  <td style={{ whiteSpace: 'nowrap' }}>{txn.date}</td>
                  <td style={{ maxWidth: '250px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {txn.description}
                  </td>
                  <td><span className="category-badge">{txn.category}</span></td>
                  <td style={{ textAlign: 'right' }}>
                    {txn.withdrawal > 0 ? <span className="amount-withdrawal">{formatCurrency(txn.withdrawal)}</span> : '—'}
                  </td>
                  <td style={{ textAlign: 'right' }}>
                    {txn.deposit > 0 ? <span className="amount-deposit">{formatCurrency(txn.deposit)}</span> : '—'}
                  </td>
                  <td style={{ textAlign: 'right', fontVariantNumeric: 'tabular-nums' }}>
                    {txn.balance ? formatCurrency(txn.balance) : '—'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default TransactionTable;
