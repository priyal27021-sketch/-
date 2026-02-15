import React, { useState } from 'react';

function formatCurrency(value) {
  if (value === undefined || value === null) return '$0';
  const prefix = value < 0 ? '-$' : '$';
  return prefix + Math.abs(value).toLocaleString('en-CA', { maximumFractionDigits: 0 });
}

function FinancialModel({ model }) {
  const [activeTab, setActiveTab] = useState('income');

  if (!model) {
    return (
      <div className="card">
        <div className="empty-state">
          <div className="empty-state-icon">📑</div>
          <div className="empty-state-title">No financial model data</div>
        </div>
      </div>
    );
  }

  const tabs = [
    { id: 'income', label: 'Income Statement' },
    { id: 'balance', label: 'Balance Sheet' },
    { id: 'cashflow', label: 'Cash Flow' },
  ];

  return (
    <div className="card">
      <div className="card-body">
        <div className="model-tabs">
          {tabs.map(tab => (
            <button
              key={tab.id}
              className={`model-tab ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {activeTab === 'income' && <IncomeStatement data={model.income_statement} />}
        {activeTab === 'balance' && <BalanceSheet data={model.balance_sheet} />}
        {activeTab === 'cashflow' && <CashFlowStatement data={model.cash_flow} />}
      </div>
    </div>
  );
}

function IncomeStatement({ data }) {
  if (!data) return null;

  return (
    <div>
      <div className="model-section">
        <div className="model-section-title">💰 Revenue</div>
        {data.revenue && Object.entries(data.revenue).map(([key, val]) => (
          <div className="model-row" key={key}>
            <span className="model-label">{key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</span>
            <span className="model-value" style={{ color: 'var(--accent-emerald)' }}>{formatCurrency(val)}</span>
          </div>
        ))}
        <div className="model-row total">
          <span className="model-label">Total Revenue</span>
          <span className="model-value">{formatCurrency(data.total_revenue)}</span>
        </div>
      </div>

      <div className="model-section">
        <div className="model-section-title">💸 Expenses</div>
        {data.expenses && Object.entries(data.expenses).map(([key, val]) => (
          <div className="model-row" key={key}>
            <span className="model-label">{key}</span>
            <span className="model-value" style={{ color: 'var(--accent-red-light)' }}>{formatCurrency(val)}</span>
          </div>
        ))}
        <div className="model-row total">
          <span className="model-label">Total Expenses</span>
          <span className="model-value">{formatCurrency(data.total_expenses)}</span>
        </div>
      </div>

      <div className="model-section">
        <div className={`model-row total ${(data.net_income || 0) >= 0 ? 'net-positive' : 'net-negative'}`}>
          <span className="model-label" style={{ fontSize: '16px', fontWeight: 700 }}>📊 Net Position</span>
          <span className="model-value">{formatCurrency(data.net_income)}</span>
        </div>
        {data.savings_rate !== undefined && (
          <div className="model-row">
            <span className="model-label">Savings Rate</span>
            <span className="model-value" style={{ color: 'var(--accent-amber)' }}>{data.savings_rate}%</span>
          </div>
        )}
      </div>
    </div>
  );
}

function BalanceSheet({ data }) {
  if (!data) return null;

  return (
    <div>
      <div className="model-section">
        <div className="model-section-title">🏦 Assets</div>
        {data.assets && Object.entries(data.assets).filter(([k]) => k !== 'total_assets').map(([key, val]) => (
          <div className="model-row" key={key}>
            <span className="model-label">{key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</span>
            <span className="model-value" style={{ color: 'var(--accent-emerald)' }}>{formatCurrency(val)}</span>
          </div>
        ))}
        <div className="model-row total">
          <span className="model-label">Total Assets</span>
          <span className="model-value">{formatCurrency(data.assets?.total_assets)}</span>
        </div>
      </div>

      <div className="model-section">
        <div className="model-section-title">📋 Liabilities</div>
        {data.liabilities && Object.entries(data.liabilities).filter(([k]) => k !== 'total_liabilities').map(([key, val]) => (
          <div className="model-row" key={key}>
            <span className="model-label">{key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}</span>
            <span className="model-value" style={{ color: 'var(--accent-red-light)' }}>{formatCurrency(val)}</span>
          </div>
        ))}
        <div className="model-row total">
          <span className="model-label">Total Liabilities</span>
          <span className="model-value">{formatCurrency(data.liabilities?.total_liabilities)}</span>
        </div>
      </div>

      <div className="model-section">
        <div className="model-section-title">💎 Equity</div>
        <div className={`model-row total ${(data.equity?.net_worth || 0) >= 0 ? 'net-positive' : 'net-negative'}`}>
          <span className="model-label" style={{ fontSize: '16px', fontWeight: 700 }}>Net Worth</span>
          <span className="model-value">{formatCurrency(data.equity?.net_worth)}</span>
        </div>
      </div>
    </div>
  );
}

function CashFlowStatement({ data }) {
  if (!data) return null;

  const sections = [
    { key: 'operating', title: '⚙️ Operating Activities', data: data.operating },
    { key: 'investing', title: '📈 Investing Activities', data: data.investing },
    { key: 'financing', title: '🏛️ Financing Activities', data: data.financing },
  ];

  return (
    <div>
      {sections.map(section => (
        <div className="model-section" key={section.key}>
          <div className="model-section-title">{section.title}</div>
          {section.data && Object.entries(section.data).map(([key, val]) => {
            const isNet = key.startsWith('net_');
            return (
              <div className={`model-row ${isNet ? 'total' : ''}`} key={key}>
                <span className="model-label">
                  {key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                </span>
                <span className="model-value" style={{
                  color: isNet
                    ? (val >= 0 ? 'var(--accent-emerald)' : 'var(--accent-red)')
                    : (val >= 0 ? 'var(--accent-emerald)' : 'var(--accent-red-light)')
                }}>
                  {formatCurrency(val)}
                </span>
              </div>
            );
          })}
        </div>
      ))}

      <div className="model-section">
        <div className={`model-row total ${(data.net_cash_flow || 0) >= 0 ? 'net-positive' : 'net-negative'}`}>
          <span className="model-label" style={{ fontSize: '16px', fontWeight: 700 }}>💵 Net Cash Flow</span>
          <span className="model-value">{formatCurrency(data.net_cash_flow)}</span>
        </div>
      </div>
    </div>
  );
}

export default FinancialModel;
