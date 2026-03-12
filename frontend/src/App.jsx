import React, { useState } from 'react';
import axios from 'axios';
import { 
  FileUp, 
  FileText, 
  CheckCircle2, 
  AlertCircle, 
  Loader2, 
  Download, 
  ArrowLeft,
  ShieldCheck,
  Search,
  CheckCircle,
  XCircle,
  FileCheck
} from 'lucide-react';

const API_BASE_URL = '/api';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [view, setView] = useState('landing'); 

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setError(null);
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a PDF file first.');
      return;
    }

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(`${API_BASE_URL}/process-mtc`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(response.data);
      setView('results');
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred during processing.');
    } finally {
      setLoading(false);
    }
  };

  const LandingView = () => (
    <div className="landing-container">
      <header className="navy-header">
        <h1>AI-Based Material Test Certificate Verification System</h1>
      </header>
      
      <main className="hero-section">
        <div className="upload-card">
          <h2 style={{ fontSize: '1.8rem', marginBottom: '0.5rem', color: '#111827' }}>MTC AI Verifier</h2>
          <p style={{ color: '#6b7280', marginBottom: '2.5rem' }}>
            Upload your Material Test Certificates (MTC) and let AI extract data and verify compliance automatically.
          </p>

          <input
            type="file"
            id="file-upload"
            className="hidden"
            style={{ display: 'none' }}
            accept=".pdf"
            onChange={handleFileChange}
          />
          
          <label htmlFor="file-upload" className="upload-zone">
            <div className="flex flex-col items-center">
              <FileUp size={48} className="text-slate-400 mb-4" />
              <div style={{ fontWeight: '600', color: '#374151', marginBottom: '0.5rem' }}>
                {file ? file.name : 'Click to browse or drag and drop'}
              </div>
              <div style={{ color: '#9ca3af', fontSize: '0.875rem' }}>
                Maximum file size 10MB (PDF Only)
              </div>
            </div>
          </label>

          <button
            onClick={handleUpload}
            disabled={loading || !file}
            className="btn-primary"
            style={{ width: '100%', display: 'flex', alignItems: 'center', justifyCenter: 'center', height: '3.5rem' }}
          >
            {loading ? (
              <div style={{ display: 'flex', alignItems: 'center', margin: '0 auto' }}>
                <Loader2 className="spin mr-2" size={20}/> <span>Processing...</span>
              </div>
            ) : (
              <span style={{ margin: '0 auto' }}>Analyze Certificate</span>
            )}
          </button>

          {error && (
            <div style={{ 
              marginTop: '1.5rem', 
              padding: '1rem', 
              background: '#fef2f2', 
              border: '1px solid #fee2e2', 
              borderRadius: '6px',
              color: '#dc2626',
              fontSize: '0.875rem',
              display: 'flex',
              alignItems: 'center'
            }}>
              <AlertCircle size={16} className="mr-2"/> {error}
            </div>
          )}
        </div>
      </main>

      <footer style={{ padding: '2rem', textAlign: 'center', color: '#9ca3af', fontSize: '0.75rem', fontWeight: '600', letterSpacing: '1px' }}>
        Proprietary OCR-X5 Verification Platform © 2026
      </footer>
    </div>
  );

  const ResultsView = () => {
    const chemicalData = result.verification.details.filter(d => d.is_chemical);
    const mechanicalData = result.verification.details.filter(d => !d.is_chemical);
    
    return (
      <div className="results-container">
        <header className="navy-header">
           <h1>AI-Based Material Test Certificate Verification System</h1>
        </header>

        <div className="report-grid">
          {/* Left Panel: Extracted MTC Data */}
          <div className="report-panel">
            <h2 style={{ fontSize: '1rem', fontWeight: '700' }}>Extracted MTC Data</h2>
            
            <div style={{ 
              border: '1px solid #e2e8f0', 
              borderRadius: '6px', 
              padding: '1rem', 
              textAlign: 'center',
              backgroundColor: '#f8fafc',
              marginBottom: '1.5rem'
            }}>
               <img 
                 src="https://img.icons8.com/color/96/pdf.png" 
                 alt="MTC Document" 
                 style={{ width: '120px', marginBottom: '1rem', opacity: 0.8 }}
               />
               <div style={{ 
                 background: '#334155', 
                 color: 'white', 
                 padding: '4px 10px', 
                 fontSize: '0.7rem', 
                 borderRadius: '4px',
                 display: 'inline-block'
               }}>
                 {file?.name || 'MTC-12345.pdf'}
               </div>
            </div>

            <ul style={{ listStyle: 'none', fontSize: '0.9rem', color: '#334155' }}>
              <li style={{ marginBottom: '1rem' }}>
                <strong>Material:</strong> {result.extracted_data.material_grade}
              </li>
              <li style={{ marginBottom: '1rem' }}>
                <strong>Heat Number:</strong> {result.extracted_data.heat_number}
              </li>
              <li style={{ marginBottom: '1rem' }}>
                <strong>Chemical Composition:</strong>
                <ul style={{ paddingLeft: '1.5rem', marginTop: '0.25rem', color: '#64748b' }}>
                  {chemicalData.slice(0, 4).map(c => (
                    <li key={c.property}>• {c.property}: {c.value}%</li>
                  ))}
                </ul>
              </li>
              <li style={{ marginBottom: '1rem' }}>
                <strong>Mechanical Properties:</strong>
                <ul style={{ paddingLeft: '1.5rem', marginTop: '0.25rem', color: '#64748b' }}>
                  {mechanicalData.map(m => (
                    <li key={m.property}>• {m.property}: {m.value} {m.property.includes('Elongation') ? '%' : 'MPa'}</li>
                  ))}
                </ul>
              </li>
              <li>
                <strong>Standards:</strong> ASTM A276
              </li>
            </ul>
          </div>

          {/* Right Panel: Verification Results */}
          <div className="report-panel">
            <h2 style={{ fontSize: '1rem', fontWeight: '700' }}>Verification Results</h2>
            
            <div style={{ display: 'flex', gap: '2rem', marginBottom: '2rem' }}>
               <div style={{ 
                 display: 'flex', 
                 alignItems: 'center', 
                 color: '#166534', 
                 fontWeight: '700',
                 backgroundColor: '#f0fdf4',
                 padding: '0.75rem 1.5rem',
                 borderRadius: '8px',
                 border: '1px solid #bbf7d0',
                 fontSize: '1rem'
               }}>
                  <CheckCircle2 color="#16a34a" fill="#dcfce7" className="mr-3" />
                  Compliant: {result.verification.summary.passed} Checks Passed
               </div>
               <div style={{ 
                 display: 'flex', 
                 alignItems: 'center', 
                 color: '#991b1b', 
                 fontWeight: '700',
                 backgroundColor: '#fef2f2',
                 padding: '0.75rem 1.5rem',
                 borderRadius: '8px',
                 border: '1px solid #fecaca',
                 fontSize: '1rem'
               }}>
                  <AlertCircle color="#dc2626" fill="#fee2e2" className="mr-3" />
                  Non-Compliant: {result.verification.summary.failed} Issues Found
               </div>
            </div>

            <section style={{ marginBottom: '2.5rem' }}>
              <h3 style={{ fontSize: '0.9rem', fontWeight: '700', color: '#1e293b' }}>Chemical Composition Check (ASTM A276)</h3>
              <table className="report-table">
                <thead>
                  <tr>
                    <th>Element</th>
                    <th>MTC Value</th>
                    <th>Spec Limit</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {chemicalData.map(item => (
                    <tr key={item.property}>
                      <td style={{ fontWeight: '700' }}>{item.property}</td>
                      <td>{item.value}%</td>
                      <td>{item.spec}%</td>
                      <td>
                        <span className={`status-badge ${item.status.toLowerCase()}`}>
                          {item.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>

            <section>
              <h3 style={{ fontSize: '0.9rem', fontWeight: '700', color: '#1e293b' }}>Mechanical Properties Check</h3>
              <table className="report-table">
                <thead>
                  <tr>
                    <th>Property</th>
                    <th>MTC Value</th>
                    <th>Spec Limit</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {mechanicalData.map(item => (
                    <tr key={item.property}>
                      <td style={{ fontWeight: '700' }}>{item.property}</td>
                      <td>{item.value} {item.property.includes('Elongation') ? '%' : 'MPa'}</td>
                      <td>{item.spec} {item.property.includes('Elongation') ? '%' : 'MPa'}</td>
                      <td>
                        <span className={`status-badge ${item.status.toLowerCase()}`}>
                          {item.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </section>
          </div>
        </div>

        {/* Footer Audit Trail */}
        <div className="compliance-summary">
           <div style={{ display: 'flex', gap: '3rem' }}>
              <div>
                <div style={{ display: 'flex', items: 'center', color: '#166534', fontWeight: '700', fontSize: '0.9rem' }}>
                   <CheckCircle size={18} className="mr-2"/> {result.verification.summary.passed} Checks Passed
                </div>
                <div style={{ display: 'flex', items: 'center', color: '#991b1b', fontWeight: '700', fontSize: '0.9rem', marginTop: '4px' }}>
                   <XCircle size={18} className="mr-2"/> {result.verification.summary.failed} Issues Found
                </div>
              </div>
              <div style={{ borderLeft: '1px solid #e2e8f0', paddingLeft: '3rem' }}>
                 <div style={{ color: '#64748b', fontSize: '0.75rem', fontWeight: '700', marginBottom: '4px' }}>Audit Trail:</div>
                 <div style={{ color: '#1e293b', fontSize: '0.8rem', fontWeight: '600' }}>
                    Report ID: V-{Math.floor(Math.random()*90000)+10000}
                 </div>
                 <div style={{ color: '#1e293b', fontSize: '0.8rem', fontWeight: '600' }}>
                    Validation Date: {new Date().toLocaleDateString('en-CA')}
                 </div>
              </div>
           </div>
           
           <button className="btn-primary" style={{ display: 'flex', alignItems: 'center', background: '#0056b3' }}>
              <Download size={18} className="mr-2"/> Export Report
           </button>
        </div>

        <button 
          onClick={() => setView('landing')} 
          style={{ 
            position: 'fixed', 
            bottom: '2rem', 
            left: '2rem', 
            background: 'white',
            border: '1px solid #cbd5e1',
            borderRadius: '50px',
            padding: '0.5rem 1.25rem',
            boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
            cursor: 'pointer',
            fontWeight: '600',
            display: 'flex',
            alignItems: 'center'
          }}
        >
          <ArrowLeft size={16} className="mr-2"/> Start Over
        </button>
      </div>
    );
  };

  return (
    <div className="app-wrapper">
      {view === 'landing' ? LandingView() : ResultsView()}
    </div>
  );
}

export default App;
