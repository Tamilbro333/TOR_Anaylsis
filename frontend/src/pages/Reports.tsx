import React, { useState, useEffect } from 'react';

interface Report {
  id: number;
  case_id: string;
  format: string;
  status: string;
  generated_at: string;
  file_url?: string;
  file_size?: number;
}

const Reports: React.FC = () => {
  const [caseId, setCaseId] = useState('');
  const [format, setFormat] = useState('PDF');
  const [reports, setReports] = useState<Report[]>([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/reports');
      const data = await response.json();
      setReports(data.reports || []);
    } catch (err) {
      console.error('Failed to fetch reports:', err);
    }
  };

  const handleGenerateReport = async () => {
    if (!caseId) {
      setError('Please enter a case ID');
      return;
    }

    setGenerating(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await fetch('http://localhost:8000/api/v1/reports/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          case_id: caseId,
          format: format.toLowerCase()
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate report');
      }

      const data = await response.json();
      setReports([data, ...reports]);
      setSuccess(`Report generated successfully! Report ID: ${data.id}`);
      setCaseId('');
      
      // Auto-download if file_url is provided
      if (data.file_url) {
        setTimeout(() => {
          window.open(data.file_url, '_blank');
        }, 500);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate report');
    } finally {
      setGenerating(false);
    }
  };

  const downloadReport = (report: Report) => {
    if (report.file_url) {
      window.open(report.file_url, '_blank');
    }
  };

  const getStatusColor = (status: string) => {
    const colors: any = {
      completed: 'bg-green-900 text-green-300',
      generating: 'bg-yellow-900 text-yellow-300',
      failed: 'bg-red-900 text-red-300'
    };
    return colors[status] || 'bg-gray-900 text-gray-300';
  };

  const formatFileSize = (bytes?: number) => {
    if (!bytes) return 'N/A';
    const kb = bytes / 1024;
    if (kb < 1024) return `${kb.toFixed(1)} KB`;
    return `${(kb / 1024).toFixed(1)} MB`;
  };
  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Investigation Reports</h1>

      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <h2 className="text-xl font-semibold mb-4">Generate New Report</h2>
        
        {error && (
          <div className="mb-4 p-3 bg-red-900/50 border border-red-700 rounded text-red-200 text-sm">
            {error}
          </div>
        )}
        
        {success && (
          <div className="mb-4 p-3 bg-green-900/50 border border-green-700 rounded text-green-200 text-sm">
            {success}
          </div>
        )}

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Case ID</label>
            <input
              type="text"
              value={caseId}
              onChange={(e) => setCaseId(e.target.value)}
              className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
              placeholder="Enter case ID (e.g., 1, 2, 3)"
              disabled={generating}
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Report Format</label>
            <select 
              value={format}
              onChange={(e) => setFormat(e.target.value)}
              className="w-full px-4 py-2 bg-slate-700 border border-slate-600 rounded focus:outline-none focus:border-blue-500"
              disabled={generating}
            >
              <option>PDF</option>
              <option>JSON</option>
              <option>CSV</option>
            </select>
          </div>
          <button 
            onClick={handleGenerateReport}
            disabled={generating}
            className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 rounded transition"
          >
            {generating ? 'Generating Report...' : 'Generate Report'}
          </button>
        </div>
      </div>

      <div className="mt-6 bg-slate-800 rounded-lg p-6 border border-slate-700">
        <h2 className="text-xl font-semibold mb-4">Recent Reports</h2>
        {reports.length === 0 ? (
          <p className="text-slate-400 text-center py-8">No reports generated yet.</p>
        ) : (
          <div className="space-y-3">
            {reports.map((report) => (
              <div key={report.id} className="bg-slate-700 rounded-lg p-4 flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-3 mb-2">
                    <h3 className="font-semibold">Report #{report.id}</h3>
                    <span className={`text-xs px-2 py-1 rounded ${getStatusColor(report.status)}`}>
                      {report.status.toUpperCase()}
                    </span>
                  </div>
                  <div className="text-sm text-slate-400 space-y-1">
                    <p>Case ID: {report.case_id}</p>
                    <p>Format: {report.format.toUpperCase()}</p>
                    <p>Size: {formatFileSize(report.file_size)}</p>
                    <p>Generated: {new Date(report.generated_at).toLocaleString()}</p>
                  </div>
                </div>
                <button
                  onClick={() => downloadReport(report)}
                  disabled={report.status !== 'completed'}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 rounded transition text-sm"
                >
                  Download
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Reports;
