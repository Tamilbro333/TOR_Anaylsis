import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface StatsCardProps {
  title: string;
  value: string | number;
  trend?: string;
  color?: string;
}

const StatsCard: React.FC<StatsCardProps> = ({ title, value, trend, color = 'blue' }) => {
  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h3 className="text-sm font-medium text-slate-400 mb-2">{title}</h3>
      <div className="flex items-baseline justify-between">
        <p className={`text-3xl font-bold text-${color}-400`}>{value}</p>
        {trend && (
          <span className="text-sm text-green-500">↑ {trend}</span>
        )}
      </div>
    </div>
  );
};

export default StatsCard;
