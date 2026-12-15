import React from 'react';

export default function ActivityHeatmap({ days = [] }) {
  // Show 56 days organized as 8 columns x 7 rows (or 7 rows of 8 weeks)
  const grid = days.slice(-56);

  const getColor = (count) => {
    if (!count || count <= 0) return 'bg-[#EDE9FE]';
    if (count === 1) return 'bg-[#C4B5FD]';
    if (count === 2) return 'bg-[#9333EA]';
    return 'bg-[#6D28D9]';
  };

  return (
    <div className="space-y-2">
      <div className="grid grid-cols-14 gap-1.5" style={{ gridTemplateColumns: 'repeat(14, minmax(0, 1fr))' }}>
        {grid.map((item) => (
          <div
            key={item.date}
            title={`${item.date}: ${item.count} activity`}
            className={`aspect-square rounded-[4px] transition-colors ${getColor(item.count)}`}
          />
        ))}
      </div>
      <div className="flex items-center justify-between text-[11px] text-[#756681] pt-1">
        <span>Last 8 weeks</span>
        <div className="flex items-center gap-1">
          <span>Less</span>
          <span className="w-2.5 h-2.5 rounded-[2px] bg-[#EDE9FE]" />
          <span className="w-2.5 h-2.5 rounded-[2px] bg-[#C4B5FD]" />
          <span className="w-2.5 h-2.5 rounded-[2px] bg-[#9333EA]" />
          <span className="w-2.5 h-2.5 rounded-[2px] bg-[#6D28D9]" />
          <span>More</span>
        </div>
      </div>
    </div>
  );
}
