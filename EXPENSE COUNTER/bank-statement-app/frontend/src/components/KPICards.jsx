import React from 'react';

function formatCurrency(value) {
  if (value === undefined || value === null) return '$0';
  return '$' + Math.abs(value).toLocaleString('en-CA', { maximumFractionDigits: 0 });
}

function KPICards({ data }) {
  if (!data) return null;

  const cards = [
    {
      label: 'Total Income',
      value: data.total_income || 0,
      icon: '💰',
      type: 'income',
      sub: `${data.transaction_count || 0} transactions`
    },
    {
      label: 'Total Expenses',
      value: data.total_expenses || 0,
      icon: '💸',
      type: 'expense',
      sub: 'All categories combined'
    },
    {
      label: 'Net Position',
      value: data.net_income || 0,
      icon: '📊',
      type: 'net',
      sub: data.net_income >= 0 ? 'Surplus' : 'Deficit'
    },
    {
      label: 'Opening Assets',
      value: data.opening_assets || 0,
      icon: '🏦',
      type: 'opening',
      sub: 'At period start'
    },
    {
      label: 'Closing Assets',
      value: data.closing_assets || 0,
      icon: '📈',
      type: 'closing',
      sub: 'At period end'
    },
    {
      label: 'Savings Rate',
      value: data.savings_rate || 0,
      icon: '🎯',
      type: 'savings',
      sub: 'Of total income saved',
      isPercent: true
    }
  ];

  return (
    <div className="kpi-grid">
      {cards.map((card, i) => (
        <div key={i} className={`kpi-card ${card.type} animate-in`}>
          <div className="kpi-icon">{card.icon}</div>
          <div className="kpi-label">{card.label}</div>
          <div className="kpi-value">
            {card.isPercent ? `${card.value}%` : formatCurrency(card.value)}
          </div>
          <div className="kpi-sub">{card.sub}</div>
        </div>
      ))}
    </div>
  );
}

export default KPICards;
