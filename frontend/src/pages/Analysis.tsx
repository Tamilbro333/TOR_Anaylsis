import React, { useState } from 'react';

const Analysis: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const analyzeFile = async () => {
    if (!file) return;

    setAnalyzing(true);
    setError(null);
    setResults(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/api/v1/analysis/upload-pcap', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze file');
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Traffic Analysis</h1>

      {/* Upload Section */}
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700 mb-6">
        <h2 className="text-xl font-semibold mb-4">Upload PCAP File</h2>
        <div className="border-2 border-dashed border-slate-600 rounded-lg p-8 text-center">
          <input
            type="file"
            accept=".pcap,.pcapng"
            onChange={handleFileUpload}
            className="hidden"
            id="file-upload"
          />
          <label
            htmlFor="file-upload"
            className="cursor-pointer text-blue-400 hover:text-blue-300"
          >
            <div className="mb-4">
              <svg className="w-12 h-12 mx-auto text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
              </svg>
            </div>
            {file ? (
              <p className="text-sm">{file.name}</p>
            ) : (
              <p className="text-sm">Click to upload or drag and drop PCAP file</p>
            )}
          </label>
        </div>
        {file && (
          <button 
            onClick={analyzeFile}
            disabled={analyzing}
            className="mt-4 w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 rounded transition"
          >
            {analyzing ? 'Analyzing...' : 'Analyze Traffic'}
          </button>
        )}
        {error && (
          <div className="mt-4 p-4 bg-red-900/50 border border-red-700 rounded text-red-200">
            {error}
          </div>
        )}
      </div>

      {/* Analysis Results */}
      {results && (
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700 mb-6">
          <h2 className="text-xl font-semibold mb-4">Analysis Results</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="bg-slate-700 p-4 rounded">
              <div className="text-sm text-slate-400">Total Packets</div>
              <div className="text-2xl font-bold">{results.total_packets}</div>
            </div>
            <div className="bg-slate-700 p-4 rounded">
              <div className="text-sm text-slate-400">TOR Traffic</div>
              <div className="text-2xl font-bold text-green-400">{results.tor_packets}</div>
            </div>
            <div className="bg-slate-700 p-4 rounded">
              <div className="text-sm text-slate-400">Confidence</div>
              <div className="text-2xl font-bold text-blue-400">{(results.confidence * 100).toFixed(1)}%</div>
            </div>
          </div>

          {results.circuits && results.circuits.length > 0 && (
            <div className="mb-4">
              <h3 className="text-lg font-semibold mb-2">Detected Circuits</h3>
              <div className="space-y-2">
                {results.circuits.map((circuit: any, idx: number) => (
                  <div key={idx} className="bg-slate-700 p-3 rounded">
                    <div className="flex justify-between items-center">
                      <span className="font-mono text-sm">{circuit.entry} → {circuit.middle} → {circuit.exit}</span>
                      <span className="text-xs bg-blue-600 px-2 py-1 rounded">{(circuit.confidence * 100).toFixed(0)}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {results.statistics && (
            <div>
              <h3 className="text-lg font-semibold mb-2">Traffic Statistics</h3>
              <div className="bg-slate-700 p-4 rounded">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-sm text-slate-400">Avg Packet Size</div>
                    <div className="text-lg">{results.statistics.avg_packet_size} bytes</div>
                  </div>
                  <div>
                    <div className="text-sm text-slate-400">Duration</div>
                    <div className="text-lg">{results.statistics.duration} sec</div>
                  </div>
                  <div>
                    <div className="text-sm text-slate-400">Unique IPs</div>
                    <div className="text-lg">{results.statistics.unique_ips}</div>
                  </div>
                  <div>
                    <div className="text-sm text-slate-400">TOR Probability</div>
                    <div className="text-lg text-green-400">{(results.statistics.tor_probability * 100).toFixed(1)}%</div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Existing Analysis Results */}
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <h2 className="text-xl font-semibold mb-4">Analysis Results</h2>
        <p className="text-slate-400 text-center py-8">
          No analysis results yet. Upload a PCAP file to begin.
        </p>
      </div>
    </div>
  );
};

export default Analysis;
