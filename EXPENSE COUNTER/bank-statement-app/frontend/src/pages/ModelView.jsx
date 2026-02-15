import React, { useState, useEffect } from 'react';
import FinancialModel from '../components/FinancialModel';
import MonthSelector from '../components/MonthSelector';
import { getFinancialModel, getMonths } from '../api/client';

function ModelView() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState(null);
  const [selectedYear, setSelectedYear] = useState(null);
  const [model, setModel] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      setLoading(true);
      const [monthsRes, modelRes] = await Promise.all([
        getMonths(),
        getFinancialModel(),
      ]);
      setMonths(monthsRes.months || []);
      setModel(modelRes);
      if (modelRes.month && modelRes.year) {
        setSelectedMonth(modelRes.month);
        setSelectedYear(modelRes.year);
      }
    } catch (err) {
      console.error('Failed to load financial model:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleMonthChange = async (month, year) => {
    setSelectedMonth(month);
    setSelectedYear(year);
    try {
      setLoading(true);
      const data = await getFinancialModel(month, year);
      setModel(data);
    } catch (err) {
      console.error('Failed to load model:', err);
    } finally {
      setLoading(false);
    }
  };

  const selected = selectedMonth && selectedYear ? `${selectedYear}-${selectedMonth}` : null;
  const monthLabel = selectedMonth && selectedYear ? (() => {
    const names = ['January','February','March','April','May','June','July','August','September','October','November','December'];
    return `${names[parseInt(selectedMonth) - 1]} ${selectedYear}`;
  })() : '';

  return (
    <>
      <div className="page-header">
        <h1>3-Statement Financial Model</h1>
        <p>Income Statement • Balance Sheet • Cash Flow Statement{monthLabel ? ` — ${monthLabel}` : ''}</p>
      </div>
      <div className="page-body">
        {months.length > 0 && (
          <div style={{ marginBottom: '24px' }}>
            <MonthSelector months={months} selected={selected} onChange={handleMonthChange} />
          </div>
        )}

        {loading ? (
          <div className="loading-container">
            <div className="spinner" />
            <span>Loading financial model...</span>
          </div>
        ) : (
          <FinancialModel model={model} />
        )}
      </div>
    </>
  );
}

export default ModelView;
