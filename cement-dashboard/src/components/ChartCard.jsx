// components/ChartCard.jsx
import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

// This is the ChartCard component adjusted for a clean, light background
export default function ChartCard({ title, data, dataKey, color, max }) {
  // Custom Tooltip for light theme
  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white/90 p-3 border border-gray-300 shadow-lg rounded-md text-gray-900 text-sm backdrop-blur-sm">
          <p className="font-semibold text-gray-700 mb-1">{`Time: ${label}`}</p>
          <p style={{ color }}>{`${title.split(' ')[0]}: ${payload[0].value.toFixed(2)}`}</p>
        </div>
      );
    }
    return null;
  };

  return (
    // Card uses white background and subtle shadow for the chart area
    <div className="bg-white rounded-lg p-6 shadow-sm h-[350px] flex flex-col">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
      <div className="flex-grow w-full h-full">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
            {/* Grid lines are light gray for a clean look */}
            <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" /> 
            {/* Axis text is dark for readability */}
            <XAxis dataKey="time" stroke="#4b5563" />
            <YAxis 
                domain={[0, max]}
                stroke="#4b5563"
                tickFormatter={(value) => value.toFixed(0)} 
            />
            <Tooltip content={<CustomTooltip />} />
            <Line
              type="monotone"
              dataKey={dataKey}
              stroke={color}
              strokeWidth={3}
              dot={false}
              activeDot={{ r: 6, fill: color, stroke: '#ffffff', strokeWidth: 2 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
// export default ChartCard;