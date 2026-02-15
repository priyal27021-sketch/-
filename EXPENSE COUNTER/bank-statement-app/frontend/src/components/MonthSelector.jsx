import React from 'react';

function MonthSelector({ months, selected, onChange }) {
  if (!months || months.length === 0) {
    return null;
  }

  const getMonthLabel = (m) => {
    const monthNames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    return `${monthNames[parseInt(m.month) - 1]} ${m.year}`;
  };

  // Show last 8 months max for space
  const displayMonths = months.slice(0, 8);

  return (
    <div className="month-selector">
      {displayMonths.map((m) => {
        const key = `${m.year}-${m.month}`;
        const isActive = selected === key;
        return (
          <button
            key={key}
            className={`month-pill ${isActive ? 'active' : ''}`}
            onClick={() => onChange(m.month, m.year)}
          >
            {getMonthLabel(m)}
          </button>
        );
      })}
    </div>
  );
}

export default MonthSelector;
