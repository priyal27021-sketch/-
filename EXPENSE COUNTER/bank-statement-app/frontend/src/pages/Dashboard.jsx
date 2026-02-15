import React, { useState, useEffect } from 'react';
import KPICards from '../components/KPICards';
import TrendChart from '../components/TrendChart';
import CategoryPie from '../components/CategoryPie';
import TransactionTable from '../components/TransactionTable';
import MonthSelector from '../components/MonthSelector';
import { getDashboardData, getDashboardSummary, getMonths } from '../api/client';

function Dashboard() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState(null);
  const [selectedYear, setSelectedYear] = useState(null);
  const [dashData, setDashData] = useState(null);
  const [summary, setSummary] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      const [monthsRes, summaryRes, dashRes] = await Promise.all([
        getMonths(),
        getDashboardSummary(),
        getDashboardData(),
      ]);
      setMonths(monthsRes.months || []);
      setSummary(summaryRes.summary || []);
      setDashData(dashRes);
      if (dashRes.month && dashRes.year) {
        setSelectedMonth(dashRes.month);
        setSelectedYear(dashRes.year);
      }
    } catch (err) {
      console.error('Failed to load dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleMonthChange = async (month, year) => {
    setSelectedMonth(month);
    setSelectedYear(year);
    try {
      const data = await getDashboardData(month, year);
      setDashData(data);
    } catch (err) {
      console.error('Failed to load month data:', err);
    }
  };

  if (loading) {
    return (
      <>
        <div className="page-header">
          <h1>Dashboard</h1>
          <p>Financial overview and analytics</p>
        </div>
        <div className="page-body">
          <div className="loading-container">
            <div className="spinner" />
            <span>Loading dashboard...</span>
          </div>
        </div>
      </>
    );
  }

  const selected = selectedMonth && selectedYear ? `${selectedYear}-${selectedMonth}` : null;

  return (
    <>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Financial overview and analytics</p>
      </div>
      <div className="page-body">
        {months.length > 0 && (
          <div style={{ marginBottom: '24px' }}>
            <MonthSelector months={months} selected={selected} onChange={handleMonthChange} />
          </div>
        )}

        <KPICards data={dashData?.kpis} />

        <div className="charts-grid">
          <TrendChart summary={summary} />
          <CategoryPie breakdown={dashData?.category_breakdown} />
        </div>

        <TransactionTable transactions={dashData?.recent_transactions} />
      </div>
    </>
  );
}

export default Dashboard;
