import React from 'react';
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
} from 'chart.js';
import { Doughnut } from 'react-chartjs-2';

ChartJS.register(ArcElement, Tooltip, Legend);

const CATEGORY_COLORS = {
  'Rent/Housing': '#ef4444',
  'Food/Groceries': '#f59e0b',
  'Transport': '#06b6d4',
  'Utilities': '#8b5cf6',
  'Entertainment': '#ec4899',
  'Healthcare': '#14b8a6',
  'Insurance': '#6366f1',
  'Shopping': '#f97316',
  'Investments': '#10b981',
  'Loan/EMI': '#e11d48',
  'Transfers': '#64748b',
  'Other': '#475569',
  'Salary/Income': '#22c55e',
  'Other Income': '#34d399',
};

function CategoryPie({ breakdown }) {
  if (!breakdown || breakdown.length === 0) {
    return (
      <div className="card chart-container">
        <div className="empty-state">
          <div className="empty-state-icon">🥧</div>
          <div className="empty-state-title">No expense data</div>
        </div>
      </div>
    );
  }

  const colors = breakdown.map(b => CATEGORY_COLORS[b.category] || '#475569');

  const data = {
    labels: breakdown.map(b => b.category),
    datasets: [
      {
        data: breakdown.map(b => b.amount),
        backgroundColor: colors.map(c => c + 'cc'),
        borderColor: colors,
        borderWidth: 2,
        hoverBorderWidth: 3,
        hoverOffset: 8,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: '65%',
    plugins: {
      legend: {
        position: 'right',
        labels: {
          color: '#94a3b8',
          padding: 10,
          font: { family: 'Inter', size: 11 },
          usePointStyle: true,
          pointStyle: 'circle',
        },
      },
      tooltip: {
        backgroundColor: 'rgba(15, 23, 42, 0.95)',
        titleColor: '#f1f5f9',
        bodyColor: '#94a3b8',
        borderColor: 'rgba(71, 85, 105, 0.3)',
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8,
        titleFont: { family: 'Inter', weight: '600' },
        bodyFont: { family: 'Inter' },
        callbacks: {
          label: (ctx) => {
            const total = ctx.dataset.data.reduce((a, b) => a + b, 0);
            const pct = ((ctx.parsed / total) * 100).toFixed(1);
            return `$${ctx.parsed.toLocaleString('en-CA')} (${pct}%)`;
          },
        },
      },
    },
  };

  return (
    <div className="card chart-container">
      <div className="card-header">
        <span className="card-title">Expense Breakdown</span>
      </div>
      <div className="card-body" style={{ height: '280px' }}>
        <Doughnut data={data} options={options} />
      </div>
    </div>
  );
}

export default CategoryPie;
