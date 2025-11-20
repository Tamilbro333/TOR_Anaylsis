import React, { useState, useEffect } from 'react';
import NetworkGraph from '../components/NetworkGraph';
import StatsCard from '../components/StatsCard';

interface Capture {
  id: string;
  interface: string;
  packets: number;
  duration: string;
  status: string;
}

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState({
    packetsAnalyzed: 125432,
    correlations: 47,
    highConfidence: 12,
    avgTime: 2.3
  });

  const [captures, setCaptures] = useState<Capture[]>([]);
  const [showCaptureModal, setShowCaptureModal] = useState(false);
  const [newCapture, setNewCapture] = useState({
    interface: 'eth0',
    filter: '',
    duration: 300
  });
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchCaptures();
  }, []);

  const fetchCaptures = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/captures');
      const data = await response.json();
      setCaptures(data.captures || []);
    } catch (err) {
      console.error('Failed to fetch captures:', err);
    }
  };

  const startCapture = async () => {
    setStarting(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/v1/capture/start', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(newCapture),
      });

      if (!response.ok) {
        throw new Error('Failed to start capture');
      }

      const data = await response.json();
      await fetchCaptures();
      setShowCaptureModal(false);
      setNewCapture({ interface: 'eth0', filter: '', duration: 300 });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start capture');
    } finally {
      setStarting(false);
    }
  };

  const stopCapture = async (captureId: string) => {
    try {
      await fetch(`http://localhost:8000/api/v1/capture/stop/${captureId}`, {
        method: 'POST',
      });
      fetchCaptures();
    } catch (err) {
      console.error('Failed to stop capture:', err);
    }
  };

  const downloadCapture = (captureId: string) => {
    window.open(`http://localhost:8000/api/v1/capture/download/${captureId}`, '_blank');
  };

  // Sample data for network graph
  const nodes = [
    { id: 'client-1', type: 'client' as const, ip: '192.168.1.100', country: 'IN' },
    { id: 'guard-1', type: 'guard' as const, ip: '103.21.58.66', country: 'IN' },
    { id: 'middle-1', type: 'middle' as const, ip: '185.220.101.32', country: 'DE' },
    { id: 'middle-2', type: 'middle' as const, ip: '178.62.199.226', country: 'NL' },
    { id: 'exit-1', type: 'exit' as const, ip: '185.220.102.8', country: 'SE' }
  ];

  const links = [
    { source: 'client-1', target: 'guard-1', confidence: 0.95 },
    { source: 'guard-1', target: 'middle-1', confidence: 0.87 },
    { source: 'middle-1', target: 'middle-2', confidence: 0.91 },
    { source: 'middle-2', target: 'exit-1', confidence: 0.92 }
  ];

  return (
    <div className="p-6">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">TOR Traffic Analysis Dashboard</h1>
        <p className="text-slate-400">Real-time monitoring and correlation analysis</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatsCard 
          title="Packets Analyzed" 
          value={stats.packetsAnalyzed.toLocaleString()} 
          trend="+12%"
          color="blue"
        />
        <StatsCard 
          title="Correlation Events" 
          value={stats.correlations} 
          trend="+5"
          color="yellow"
        />
        <StatsCard 
          title="High Confidence" 
          value={stats.highConfidence} 
          color="green"
        />
        <StatsCard 
          title="Avg Correlation Time" 
          value={`${stats.avgTime}s`} 
          color="purple"
        />
      </div>

      {/* Network Graph */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <NetworkGraph nodes={nodes} links={links} />
        </div>

        {/* Recent Activity */}
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <h3 className="text-lg font-semibold mb-4">Recent Correlations</h3>
          <div className="space-y-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="border-b border-slate-700 pb-3">
                <div className="flex justify-between items-start mb-1">
                  <span className="text-sm font-medium">Entry-Exit Match</span>
                  <span className="text-xs px-2 py-1 bg-green-900 text-green-300 rounded">
                    {85 + i}%
                  </span>
                </div>
                <p className="text-xs text-slate-400">
                  10.0.{i}.1 → 10.0.{i+3}.1
                </p>
                <p className="text-xs text-slate-500 mt-1">
                  {new Date().toLocaleTimeString()}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Active Captures */}
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold">Active Packet Captures</h3>
          <button 
            onClick={() => setShowCaptureModal(true)}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded transition"
          >
            Start New Capture
          </button>
        </div>

        {/* Capture Modal */}
        {showCaptureModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-slate-800 rounded-lg p-6 w-full max-w-md border border-slate-700">
              <h2 className="text-xl font-bold mb-4">Start New Packet Capture</h2>
              
              {error && (
                <div className="mb-4 p-3 bg-red-900/50 border border-red-700 rounded text-red-200 text-sm">
                  {error}
                </div>
              )}

              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Network Interface</label>
                  <select
                    value={newCapture.interface}
                    onChange={(e) => setNewCapture({ ...newCapture, interface: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                  >
                    <option value="eth0">eth0 (Ethernet)</option>
                    <option value="wlan0">wlan0 (WiFi)</option>
                    <option value="any">any (All Interfaces)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Capture Filter (Optional)</label>
                  <input
                    type="text"
                    value={newCapture.filter}
                    onChange={(e) => setNewCapture({ ...newCapture, filter: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                    placeholder="e.g., port 9001 or tcp"
                  />
                  <p className="text-xs text-slate-400 mt-1">BPF syntax filter</p>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Duration (seconds)</label>
                  <input
                    type="number"
                    value={newCapture.duration}
                    onChange={(e) => setNewCapture({ ...newCapture, duration: parseInt(e.target.value) })}
                    className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
                    min="10"
                    max="3600"
                  />
                </div>
              </div>

              <div className="flex justify-end space-x-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowCaptureModal(false)}
                  className="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded transition"
                  disabled={starting}
                >
                  Cancel
                </button>
                <button
                  onClick={startCapture}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded transition disabled:bg-gray-600"
                  disabled={starting}
                >
                  {starting ? 'Starting...' : 'Start Capture'}
                </button>
              </div>
            </div>
          </div>
        )}

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="border-b border-slate-700">
              <tr className="text-left">
                <th className="pb-3 text-sm font-medium text-slate-400">Capture ID</th>
                <th className="pb-3 text-sm font-medium text-slate-400">Interface</th>
                <th className="pb-3 text-sm font-medium text-slate-400">Packets</th>
                <th className="pb-3 text-sm font-medium text-slate-400">Duration</th>
                <th className="pb-3 text-sm font-medium text-slate-400">Status</th>
                <th className="pb-3 text-sm font-medium text-slate-400">Actions</th>
              </tr>
            </thead>
            <tbody>
              {captures.map((capture) => (
                <tr key={capture.id} className="border-b border-slate-700">
                  <td className="py-3 text-sm">{capture.id}</td>
                  <td className="py-3 text-sm">{capture.interface}</td>
                  <td className="py-3 text-sm">{capture.packets?.toLocaleString() || '0'}</td>
                  <td className="py-3 text-sm">{typeof capture.duration === 'number' ? `${capture.duration}s` : capture.duration}</td>
                  <td className="py-3">
                    <span className={`text-xs px-2 py-1 rounded ${
                      capture.status === 'running' ? 'bg-green-900 text-green-300' :
                      capture.status === 'stopped' ? 'bg-gray-900 text-gray-300' :
                      'bg-yellow-900 text-yellow-300'
                    }`}>
                      {capture.status.toUpperCase()}
                    </span>
                  </td>
                  <td className="py-3">
                    <div className="flex space-x-2">
                      {capture.status === 'running' && (
                        <button 
                          onClick={() => stopCapture(capture.id)}
                          className="text-xs px-3 py-1 bg-red-600 hover:bg-red-700 rounded"
                        >
                          Stop
                        </button>
                      )}
                      {(capture.status === 'stopped' || capture.status === 'completed') && (
                        <button 
                          onClick={() => downloadCapture(capture.id)}
                          className="text-xs px-3 py-1 bg-blue-600 hover:bg-blue-700 rounded"
                        >
                          Download PCAP
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
              {captures.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-8 text-center text-slate-400">
                    No active captures. Click "Start New Capture" to begin.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
