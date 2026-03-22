import React, { useState, useEffect, useRef } from 'react';
import './index.css';
import Plot from 'react-plotly.js';

const App = () => {
  const [file, setFile] = useState(null);
  const [domain, setDomain] = useState('Healthcare');
  const [format, setFormat] = useState('IEEE');
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [logs, setLogs] = useState(["[System] Ready for data upload..."]);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const consoleRef = useRef(null);

  const domains = ["Healthcare", "Finance", "Energy", "Logistics", "Academia"];
  const formats = ["IEEE", "APA", "Nature", "ACM"];

  useEffect(() => {
    document.body.className = isDarkMode ? '' : 'light';
  }, [isDarkMode]);

  useEffect(() => {
    if (consoleRef.current) {
      consoleRef.current.scrollTop = consoleRef.current.scrollHeight;
    }
  }, [logs]);

  const addLog = (msg) => {
    setLogs(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${msg}`]);
  };

  const handleFileUpload = (e) => {
    const uploadedFile = e.target.files[0];
    if (uploadedFile) {
      setFile(uploadedFile);
      addLog(`File uploaded: ${uploadedFile.name}`);
    }
  };

  const runAnalysis = async () => {
    if (!file) return alert("Please upload a file first.");
    setIsAnalyzing(true);
    addLog("Starting automated analysis...");

    const formData = new FormData();
    formData.append('file', file);
    formData.append('domain', domain);
    formData.append('format', format);

    try {
      addLog("Sending data to analysis engine...");
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (data.status === 'success') {
        setAnalysisResult(data);
        addLog(`Best model: ${data.results.best_fit_model.model_name}`);
        addLog(`Report ready at: ${data.report_url}`);
      } else {
        addLog(`Error: ${data.message}`);
      }
    } catch (err) {
      addLog(`Fetch Error: ${err.message}`);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleDownload = () => {
    if (analysisResult?.report_url) {
      addLog("Downloading report...");
      const link = document.createElement("a");
      link.href = analysisResult.report_url;
      link.setAttribute("download", analysisResult.report_url.split('/').pop());
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  };

  return (
    <div className="container animate-fade-in">
      <header className="header">
        <div>
          <h1 style={{ fontSize: '2.5rem', margin: 0 }}>Model Analyzer & Documentor</h1>
          <p style={{ opacity: 0.7 }}>Automated AutoML and Research Documentation Engine</p>
        </div>
        <button
          className="btn-primary"
          onClick={() => setIsDarkMode(!isDarkMode)}
          style={{ padding: '0.5rem 1rem' }}
          id="theme-toggle"
          name="theme-toggle"
        >
          {isDarkMode ? '🌙 Dark mode' : '☀️ Light mode'}
        </button>
      </header>

      <div className="grid">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <label htmlFor="fileInput" className="glass-card upload-zone">
            <input
              id="fileInput"
              name="fileInput"
              type="file"
              hidden
              onChange={handleFileUpload}
              accept=".csv, .xlsx"
            />
            <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📄</div>
            <h3>{file ? file.name : 'Click to Upload Dataset'}</h3>
            <p>CSV/XLSX supported</p>
          </label>

          <div className="glass-card" style={{ padding: '2rem' }}>
            <h3 style={{ marginBottom: '1.5rem' }}>Configuration</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div>
                <label htmlFor="domainSelect" style={{ display: 'block', marginBottom: '0.5rem' }}>Domain</label>
                <select
                  id="domainSelect"
                  name="domainSelect"
                  value={domain}
                  onChange={(e) => setDomain(e.target.value)}
                  style={{ width: '100%' }}
                >
                  {domains.map(d => <option key={d} value={d}>{d}</option>)}
                </select>
              </div>
              <div>
                <label htmlFor="formatSelect" style={{ display: 'block', marginBottom: '0.5rem' }}>Style</label>
                <select
                  id="formatSelect"
                  name="formatSelect"
                  value={format}
                  onChange={(e) => setFormat(e.target.value)}
                  style={{ width: '100%' }}
                >
                  {formats.map(f => <option key={f} value={f}>{f}</option>)}
                </select>
              </div>
            </div>
            <button
              className="btn-primary"
              style={{ width: '100%', marginTop: '2rem' }}
              onClick={runAnalysis}
              disabled={isAnalyzing}
              id="analyze-btn"
              name="analyze-btn"
            >
              {isAnalyzing ? 'Analyzing...' : 'Generate Analysis & Report'}
            </button>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <div className="glass-card" style={{ padding: '2rem' }}>
            <h3>Progress Log</h3>
            <div className="console" ref={consoleRef}>
              {logs.map((log, i) => <div key={i}>{log}</div>)}
            </div>
          </div>

          {analysisResult?.results && (
            <div className="glass-card animate-fade-in" style={{ padding: '2rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h3>Results: Metric Visualization</h3>
                <span className="badge badge-best">Top Models</span>
              </div>

              <div style={{ marginTop: '1.5rem', width: '100%' }}>
                <Plot
                  data={[
                    {
                      x: analysisResult.results.models?.map(m => m.model_name) || [],
                      y: analysisResult.results.models?.map(m => m.R2) || [],
                      name: 'R² Score',
                      type: 'bar',
                      marker: { color: 'rgba(0, 136, 255, 0.7)' }
                    },
                    {
                      x: analysisResult.results.models?.map(m => m.model_name) || [],
                      y: analysisResult.results.models?.map(m => m.MAE) || [],
                      name: 'MAE',
                      type: 'bar',
                      marker: { color: 'rgba(255, 77, 148, 0.7)' }
                    }
                  ]}
                  layout={{
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    plot_bgcolor: 'rgba(0,0,0,0)',
                    font: { color: isDarkMode ? '#e0e0e0' : '#1a1a1a', family: 'TeX Gyre Termes' },
                    margin: { t: 30, b: 80, l: 40, r: 20 },
                    height: 300,
                    width: 480,
                    showlegend: true,
                    legend: { orientation: 'h', y: -0.5 }
                  }}
                  config={{ displayModeBar: false }}
                />
              </div>

              <div style={{ marginTop: '1rem' }}>
                <p><strong>Winner:</strong> {analysisResult.results.best_fit_model?.model_name || "N/A"}</p>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem' }}>
                  <div className="glass-card" style={{ padding: '0.5rem', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem' }}>R²</div>
                    <div style={{ fontWeight: 700 }}>{analysisResult.results.best_fit_model?.R2 || 0}</div>
                  </div>
                  <div className="glass-card" style={{ padding: '0.5rem', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem' }}>MAE</div>
                    <div style={{ fontWeight: 700 }}>{analysisResult.results.best_fit_model?.MAE || 0}</div>
                  </div>
                  <div className="glass-card" style={{ padding: '0.5rem', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem' }}>MARD</div>
                    <div style={{ fontWeight: 700 }}>{analysisResult.results.best_fit_model?.MARD || 0}</div>
                  </div>
                </div>

                <p style={{ marginTop: '1rem', fontSize: '0.9rem' }}><strong>Suggested Runner-ups:</strong></p>
                <div style={{ fontSize: '0.8rem', opacity: 0.8 }}>
                  {analysisResult.results.runner_ups?.map((m, i) => (
                    <div key={i}>{m.model_name} (R²: {m.R2})</div>
                  )) || <div>No runner-ups found</div>}
                </div>

                <button
                  className="btn-primary"
                  style={{ width: '100%', marginTop: '1.5rem', background: '#4CAF50' }}
                  onClick={handleDownload}
                  id="download-btn"
                  name="download-btn"
                >
                  Download Research Report (PDF)
                </button>
              </div>
            </div>
          )}
        </div>

      </div>
    </div>
  );
};

export default App;


