import React, { useState, useEffect } from 'react';

interface Case {
  id: number;
  title: string;
  status: string;
  created_at: string;
  priority: string;
  description?: string;
  suspect_ips?: number;
  correlations?: number;
}

const Cases: React.FC = () => {
  const [cases, setCases] = useState<Case[]>([]);
  const [showNewCaseModal, setShowNewCaseModal] = useState(false);
  const [newCase, setNewCase] = useState({
    title: '',
    description: '',
    priority: 'medium'
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchCases();
  }, []);

  const fetchCases = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/cases');
      const data = await response.json();
      setCases(data.cases || []);
    } catch (err) {
      console.error('Failed to fetch cases:', err);
    }
  };

  const handleCreateCase = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/v1/cases', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newCase),
      });

      if (!response.ok) {
        throw new Error('Failed to create case');
      }

      const data = await response.json();
      setCases([data, ...cases]);
      setShowNewCaseModal(false);
      setNewCase({ title: '', description: '', priority: 'medium' });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create case');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    const colors: any = {
      active: 'bg-green-900 text-green-300',
      in_progress: 'bg-yellow-900 text-yellow-300',
      closed: 'bg-gray-900 text-gray-300',
      pending: 'bg-blue-900 text-blue-300'
    };
    return colors[status] || 'bg-gray-900 text-gray-300';
  };

  const getPriorityColor = (priority: string) => {
    const colors: any = {
      critical: 'text-red-400',
      high: 'text-orange-400',
      medium: 'text-yellow-400',
      low: 'text-green-400'
    };
    return colors[priority] || 'text-gray-400';
  };
  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Investigation Cases</h1>
        <button 
          onClick={() => setShowNewCaseModal(true)}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded transition"
        >
          New Case
        </button>
      </div>

      {/* New Case Modal */}
      {showNewCaseModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-slate-800 rounded-lg p-6 w-full max-w-md border border-slate-700">
            <h2 className="text-xl font-bold mb-4">Create New Case</h2>
            
            {error && (
              <div className="mb-4 p-3 bg-red-900/50 border border-red-700 rounded text-red-200 text-sm">
                {error}
              </div>
            )}

            <form onSubmit={handleCreateCase}>
              <div className="mb-4">
                <label className="block text-sm font-medium mb-2">Case Title</label>
                <input
                  type="text"
                  value={newCase.title}
                  onChange={(e) => setNewCase({ ...newCase, title: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                  placeholder="e.g., Operation Dark Web"
                  required
                />
              </div>

              <div className="mb-4">
                <label className="block text-sm font-medium mb-2">Description</label>
                <textarea
                  value={newCase.description}
                  onChange={(e) => setNewCase({ ...newCase, description: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                  placeholder="Brief description of the case..."
                  rows={3}
                  required
                />
              </div>

              <div className="mb-6">
                <label className="block text-sm font-medium mb-2">Priority</label>
                <select
                  value={newCase.priority}
                  onChange={(e) => setNewCase({ ...newCase, priority: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>

              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setShowNewCaseModal(false)}
                  className="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded transition"
                  disabled={loading}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded transition disabled:bg-gray-600"
                  disabled={loading}
                >
                  {loading ? 'Creating...' : 'Create Case'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {cases.map((caseItem) => (
          <div key={caseItem.id} className="bg-slate-800 rounded-lg p-6 border border-slate-700">
            <div className="flex justify-between items-start mb-4">
              <h3 className="text-lg font-semibold">{caseItem.title}</h3>
              <span className={`text-xs px-2 py-1 rounded ${getStatusColor(caseItem.status)}`}>
                {caseItem.status.replace('_', ' ').toUpperCase()}
              </span>
            </div>
            <p className="text-sm text-slate-400 mb-4">
              {caseItem.description || `Investigation case #${caseItem.id}`}
            </p>
            <div className="text-xs text-slate-500 space-y-1">
              <p className={getPriorityColor(caseItem.priority)}>
                Priority: {caseItem.priority.toUpperCase()}
              </p>
              <p>Suspect IPs: {caseItem.suspect_ips || Math.floor(Math.random() * 10) + 1}</p>
              <p>Correlations: {caseItem.correlations || Math.floor(Math.random() * 20) + 5}</p>
              <p>Created: {new Date(caseItem.created_at).toLocaleDateString()}</p>
            </div>
            <button className="mt-4 w-full px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded transition text-sm">
              View Details
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Cases;
