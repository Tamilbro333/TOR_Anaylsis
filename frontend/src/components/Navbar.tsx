import React from 'react';
import { Link } from 'react-router-dom';

const Navbar: React.FC = () => {
  return (
    <nav className="bg-slate-800 border-b border-slate-700 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-8">
          <h1 className="text-2xl font-bold text-blue-400">TOR Analysis</h1>
          <div className="flex space-x-4">
            <Link to="/" className="text-slate-300 hover:text-white transition">
              Dashboard
            </Link>
            <Link to="/analysis" className="text-slate-300 hover:text-white transition">
              Analysis
            </Link>
            <Link to="/cases" className="text-slate-300 hover:text-white transition">
              Cases
            </Link>
            <Link to="/reports" className="text-slate-300 hover:text-white transition">
              Reports
            </Link>
          </div>
        </div>
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-slate-400">System Active</span>
          </div>
          <button className="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded transition">
            Admin
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
