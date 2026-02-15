import React from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Bar } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale, LinearScale, BarElement, LineElement,
  PointElement, Title, Tooltip, Legend, Filler
);

function TrendChart({ summary }) {
  if (!summary || summary.length === 0) {
    return (
      <div className="card chart-container">
        <div className="empty-state">
          <div className="empty-state-icon">📉</div>
          <div className="empty-state-title">No trend data yet</div>
        </div>
      </div>
    );
  }

  const labels = summary.map(s => {
    const monthNames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    return `${monthNames[parseInt(s.month) - 1]} ${s.year}`;
  });

  const data = {
    labels,
    datasets: [
      {
        label: 'Income',
        data: summary.map(s => s.total_income),
        backgroundColor: 'rgba(16, 185, 129, 0.7)',
        borderColor: '#10b981',
        borderWidth: 1,
        borderRadius: 6,
        borderSkipped: false,
      },
      {
        label: 'Expenses',
        data: summary.map(s => s.total_expenses),
        backgroundColor: 'rgba(239, 68, 68, 0.6)',
        borderColor: '#ef4444',
        borderWidth: 1,
        borderRadius: 6,
        borderSkipped: false,
      },
      {
        label: 'Net Income',
        data: summary.map(s => s.net_income),
        backgroundColor: summary.map(s =>
          s.net_income >= 0 ? 'rgba(59, 130, 246, 0.6)' : 'rgba(245, 158, 11, 0.6)'
        ),
        borderColor: summary.map(s =>
          s.net_income >= 0 ? '#3b82f6' : '#f59e0b'
        ),
        borderWidth: 1,
        borderRadius: 6,
        borderSkipped: false,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false,
    },
    plugins: {
      legend: {
        position: 'top',
        labels: {
          color: '#94a3b8',
          padding: 16,
          font: { family: 'Inter', size: 12 },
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
          label: (ctx) => `${ctx.dataset.label}: $${ctx.parsed.y?.toLocaleString('en-CA')}`,
        },
      },
    },
    scales: {
      x: {
        grid: { color: 'rgba(71, 85, 105, 0.15)' },
        ticks: { color: '#64748b', font: { family: 'Inter', size: 11 } },
      },
      y: {
        grid: { color: 'rgba(71, 85, 105, 0.15)' },
        ticks: {
          color: '#64748b',
          font: { family: 'Inter', size: 11 },
          callback: (v) => '$' + (v / 1000).toFixed(0) + 'k',
        },
      },
    },
  };

  return (
    <div className="card chart-container">
      <div className="card-header">
        <span className="card-title">Monthly Trends</span>
      </div>
      <div className="card-body" style={{ height: '280px' }}>
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}

export default TrendChart;
