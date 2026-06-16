import React, { useMemo, useState } from 'react';
import ReactDOM from 'react-dom/client';
import axios from 'axios';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import './styles.css';

const API_URL = 'http://localhost:8000/api/risk-score';

const emptyMetrics = [
  { key: 'diabetes', label: 'Diabetes', value: '--', unit: '%' },
  { key: 'obesity', label: 'Obesity', value: '--', unit: '%' },
  { key: 'inactivity', label: 'Inactivity', value: '--', unit: '%' },
  { key: 'uninsured', label: 'Uninsured', value: '--', unit: '%' },
  { key: 'checkup', label: 'Routine Checkup', value: '--', unit: '%' },
];

function App() {
  const [state, setState] = useState('GA');
  const [county, setCounty] = useState('Fulton');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const metricCards = useMemo(() => {
    if (!result?.metrics) {
      return emptyMetrics;
    }

    return Object.entries(result.metrics).map(([key, metric]) => ({
      key,
      label: shortLabel(key),
      value: metric.value,
      unit: metric.unit,
      fullLabel: metric.label,
    }));
  }, [result]);

  const chartData = metricCards
    .filter((metric) => typeof metric.value === 'number')
    .map((metric) => ({
      name: metric.label,
      value: metric.value,
    }));

  async function analyzeCounty(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await axios.get(API_URL, {
        params: {
          state,
          county,
        },
      });
      setResult(response.data);
    } catch (err) {
      const message = err.response?.data?.detail || 'Unable to analyze this county right now.';
      setError(message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Public health surveillance dashboard</p>
          <h1>DiabetesMirror</h1>
          <p className="subtitle">
            County-level diabetes risk estimates for clinics serving underserved communities,
            powered by CDC PLACES surveillance data.
          </p>
        </div>

        <form className="search-panel" onSubmit={analyzeCounty}>
          <label>
            State
            <input
              value={state}
              maxLength={2}
              onChange={(event) => setState(event.target.value.toUpperCase())}
              placeholder="GA"
            />
          </label>
          <label>
            County
            <input
              value={county}
              onChange={(event) => setCounty(event.target.value)}
              placeholder="Fulton"
            />
          </label>
          <button disabled={loading || !state.trim() || !county.trim()} type="submit">
            {loading ? 'Analyzing...' : 'Analyze'}
          </button>
        </form>
      </section>

      {error && <div className="alert">{error}</div>}

      <section className="summary-grid">
        <div className={`score-card level-${(result?.risk_level || 'pending').toLowerCase()}`}>
          <span>Risk Level</span>
          <strong>{result?.risk_level || 'Run Analysis'}</strong>
          <p>{result ? `${result.county}, ${result.state}` : 'Enter a state and county to begin.'}</p>
        </div>
        <div className="score-card">
          <span>Risk Score</span>
          <strong>{result?.risk_score ?? '--'}</strong>
          <p>Weighted estimate from prevalence and care-access indicators.</p>
        </div>
      </section>

      <section className="metrics-grid">
        {metricCards.map((metric) => (
          <article className="metric-card" key={metric.key} title={metric.fullLabel || metric.label}>
            <span>{metric.label}</span>
            <strong>
              {metric.value}
              {typeof metric.value === 'number' && <small>{metric.unit}</small>}
            </strong>
          </article>
        ))}
      </section>

      <section className="content-grid">
        <div className="panel chart-panel">
          <div className="section-heading">
            <h2>Community Metrics</h2>
            <p>Percent of adults by county estimate</p>
          </div>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={chartData} margin={{ top: 10, right: 10, bottom: 20, left: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis unit="%" tick={{ fontSize: 12 }} />
                <Tooltip formatter={(value) => [`${value}%`, 'Prevalence']} />
                <Bar dataKey="value" fill="#2563eb" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="empty-state">Analyze a county to load chart data.</div>
          )}
        </div>

        <div className="panel">
          <div className="section-heading">
            <h2>Key Drivers</h2>
            <p>Top weighted risk contributors</p>
          </div>
          <ul className="stack-list">
            {(result?.key_drivers || []).map((driver) => (
              <li key={driver.metric}>
                <strong>{driver.name}</strong>
                <span>
                  {driver.value}% prevalence, {driver.weighted_impact} score impact
                </span>
              </li>
            ))}
            {!result && <li className="muted">No drivers yet.</li>}
          </ul>
        </div>

        <div className="panel recommendations">
          <div className="section-heading">
            <h2>Recommendations</h2>
            <p>Prevention actions for clinic planning</p>
          </div>
          <ol className="stack-list numbered">
            {(result?.recommendations || []).map((recommendation) => (
              <li key={recommendation}>{recommendation}</li>
            ))}
            {!result && <li className="muted">Recommendations appear after analysis.</li>}
          </ol>
        </div>
      </section>
    </main>
  );
}

function shortLabel(key) {
  return {
    diabetes: 'Diabetes',
    obesity: 'Obesity',
    inactivity: 'Inactivity',
    uninsured: 'Uninsured',
    checkup: 'Routine Checkup',
  }[key] || key;
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
