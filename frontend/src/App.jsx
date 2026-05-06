import { useState, useRef } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('idle')
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [dragActive, setDragActive] = useState(false)
  const inputRef = useRef(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const f = e.dataTransfer.files[0]
      if (f.type === 'application/pdf') {
        setFile(f)
        setError(null)
      } else {
        setError('Please upload a PDF file')
      }
    }
  }

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const f = e.target.files[0]
      if (f.type === 'application/pdf') {
        setFile(f)
        setError(null)
      } else {
        setError('Please upload a PDF file')
      }
    }
  }

  const analyzeDocument = async () => {
    if (!file) return
    
    setStatus('processing')
    setResult(null)
    setError(null)
    
    const formData = new FormData()
    formData.append('file', file)
    
    try {
      const response = await axios.post('/api/v1/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000
      })
      setResult(response.data)
      setStatus('completed')
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed')
      setStatus('error')
    }
  }

  const exportPDF = () => {
    if (!result) return
    const content = `
FINANALYSER REPORT
==================
Task ID: ${result.task_id}
Date: ${new Date().toLocaleString()}

AGENT 1: QUANTITATIVE EXTRACTION
---------------------------------
Revenue: ${result.agent_1?.kpis?.revenue || 'N/A'}
EBITDA: ${result.agent_1?.kpis?.ebitda || 'N/A'}
Net Income: ${result.agent_1?.kpis?.net_income || 'N/A'}
Total Assets: ${result.agent_1?.kpis?.total_assets || 'N/A'}
Total Liabilities: ${result.agent_1?.kpis?.total_liabilities || 'N/A'}
Equity: ${result.agent_1?.kpis?.equity || 'N/A'}
Debt-to-Equity: ${result.agent_1?.kpis?.debt_to_equity || 'N/A'}
Current Ratio: ${result.agent_1?.kpis?.current_ratio || 'N/A'}
YoY Growth: ${result.agent_1?.kpis?.yoy_growth || 'N/A'}
Confidence: ${(result.agent_1?.kpis?.confidence * 100).toFixed(0)}%

AGENT 2: QUALITATIVE RISK ASSESSMENT
-------------------------------------
${result.agent_2?.risks?.map(r => `- ${r.category}: ${r.description} (${r.severity})`).join('\n') || 'No risks identified'}

AGENT 3: DECISION SYNTHESIS
----------------------------
Recommendation: ${result.agent_3?.recommendation}
Confidence: ${(result.agent_3?.confidence * 100).toFixed(0)}%
Risk Score: ${(result.agent_3?.risk_score * 100).toFixed(0)}%

Justification:
${result.agent_3?.justification?.map(j => `- ${j.point} (${j.weight})`).join('\n') || 'N/A'}

Processing Time: ${result.total_processing_time.toFixed(2)}s
    `
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'FinAnalyser_Report.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  const reset = () => {
    setFile(null)
    setResult(null)
    setStatus('idle')
    setError(null)
  }

  return (
    <div className="container">
      <header className="header">
        <h1>FinAnalyser</h1>
        <p>Multi-Agent Financial Risk Analyzer</p>
      </header>

      <main className="main">
        {status === 'idle' && (
          <div className="upload-section">
            <div
              className={`dropzone ${dragActive ? 'active' : ''}`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              onClick={() => inputRef.current?.click()}
            >
              <input
                ref={inputRef}
                type="file"
                accept=".pdf"
                onChange={handleChange}
                style={{ display: 'none' }}
              />
              {file ? (
                <div className="file-selected">
                  <span className="file-icon">📄</span>
                  <span>{file.name}</span>
                  <button className="remove-btn" onClick={(e) => { e.stopPropagation(); setFile(null); }}>×</button>
                </div>
              ) : (
                <div className="dropzone-content">
                  <span className="upload-icon">📁</span>
                  <p>Drag & drop your financial document here</p>
                  <span className="subtext">or click to browse (PDF only, max 50MB)</span>
                </div>
              )}
            </div>
            {error && <p className="error">{error}</p>}
            {file && (
              <button className="analyze-btn" onClick={analyzeDocument}>
                Analyze Document
              </button>
            )}
          </div>
        )}

        {status === 'processing' && (
          <div className="processing">
            <div className="spinner"></div>
            <h2>Analyzing Document...</h2>
            <div className="progress-steps">
              <div className="step"><span className="step-num">1</span><span>Extracting Financial Data</span></div>
              <div className="step"><span className="step-num">2</span><span>Identifying Risk Factors</span></div>
              <div className="step"><span className="step-num">3</span><span>Synthesizing Decision</span></div>
            </div>
          </div>
        )}

        {status === 'completed' && result && (
          <div className="results">
            <div className="results-header">
              <h2>Analysis Complete</h2>
              <div className="header-actions">
                <button className="export-btn" onClick={exportPDF}>Export Report</button>
                <button className="reset-btn" onClick={reset}>New Analysis</button>
              </div>
            </div>

            <div className={`recommendation ${result.agent_3?.recommendation?.includes('Approved') ? 'approved' : 'review'}`}>
              <h3>{result.agent_3?.recommendation}</h3>
              <p>Confidence: {(result.agent_3?.confidence * 100).toFixed(0)}% | Risk Score: {(result.agent_3?.risk_score * 100).toFixed(0)}%</p>
            </div>

            <div className="agent-results">
              <div className="agent-card">
                <div className="agent-header">
                  <h3>Agent 1: Financial Metrics</h3>
                  <span className="time">{result.agent_1?.processing_time?.toFixed(2)}s</span>
                </div>
                <div className="metrics-grid">
                  <div className="metric"><span className="label">Revenue</span><span className="value">{result.agent_1?.kpis?.revenue ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">EBITDA</span><span className="value">{result.agent_1?.kpis?.ebitda ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Net Income</span><span className="value">{result.agent_1?.kpis?.net_income ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Total Assets</span><span className="value">{result.agent_1?.kpis?.total_assets ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Total Liabilities</span><span className="value">{result.agent_1?.kpis?.total_liabilities ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Equity</span><span className="value">{result.agent_1?.kpis?.equity ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Debt-to-Equity</span><span className="value">{result.agent_1?.kpis?.debt_to_equity ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">Current Ratio</span><span className="value">{result.agent_1?.kpis?.current_ratio ?? 'N/A'}</span></div>
                  <div className="metric"><span className="label">YoY Growth</span><span className="value">{result.agent_1?.kpis?.yoy_growth ?? 'N/A'}%</span></div>
                </div>
                <div className="confidence">Data Confidence: {(result.agent_1?.kpis?.confidence * 100).toFixed(0)}%</div>
              </div>

              <div className="agent-card">
                <div className="agent-header">
                  <h3>Agent 2: Risk Factors</h3>
                  <span className="time">{result.agent_2?.processing_time?.toFixed(2)}s</span>
                </div>
                {result.agent_2?.risks?.length > 0 ? (
                  <ul className="risks-list">
                    {result.agent_2.risks.map((r, i) => (
                      <li key={i} className={`risk-item ${r.severity}`}>
                        <span className="risk-category">{r.category}</span>
                        <span className="risk-desc">{r.description}</span>
                        <span className="risk-severity">{r.severity}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="no-risks">No significant risks identified</p>
                )}
              </div>

              <div className="agent-card">
                <div className="agent-header">
                  <h3>Agent 3: Decision Justification</h3>
                  <span className="time">{result.agent_3?.processing_time?.toFixed(2)}s</span>
                </div>
                <ul className="justification-list">
                  {result.agent_3?.justification?.map((j, i) => (
                    <li key={i} className={j.weight}>
                      <span className={`badge ${j.weight}`}>{j.weight}</span>
                      <span>{j.point}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="total-time">
              Total Processing Time: {result.total_processing_time?.toFixed(2)}s
            </div>
          </div>
        )}

        {status === 'error' && (
          <div className="error-state">
            <h2>Analysis Failed</h2>
            <p>{error}</p>
            <button onClick={reset}>Try Again</button>
          </div>
        )}
      </main>
    </div>
  )
}

export default App