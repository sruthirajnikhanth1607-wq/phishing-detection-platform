import React, { useState } from 'react';
import { Shield, AlertTriangle, CheckCircle, ExternalLink, Info } from 'lucide-react';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const analyzeMessage = async () => {
    if (!inputText.trim()) {
      setError('Please enter a message to analyze');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text: inputText }),
      });

      if (!response.ok) {
        throw new Error('Analysis failed');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to analyze message');
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (score) => {
    if (score >= 70) return 'text-red-600 bg-red-100';
    if (score >= 40) return 'text-yellow-600 bg-yellow-100';
    return 'text-green-600 bg-green-100';
  };

  const getRiskIcon = (score) => {
    if (score >= 70) return <AlertTriangle className="w-8 h-8" />;
    if (score >= 40) return <Info className="w-8 h-8" />;
    return <CheckCircle className="w-8 h-8" />;
  };

  const getURLRiskColor = (level) => {
    if (level === 'High') return 'bg-red-100 text-red-800';
    if (level === 'Medium') return 'bg-yellow-100 text-yellow-800';
    return 'bg-green-100 text-green-800';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center space-x-3">
            <Shield className="w-8 h-8 text-indigo-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                AI Phishing Detection Platform
              </h1>
              <p className="text-sm text-gray-600">
                Advanced threat intelligence & email security analysis
              </p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Input Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Message Analysis
          </h2>
          
          <textarea
            className="w-full h-48 p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
            placeholder="Paste email or message content here to analyze for phishing threats..."
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
          />

          <div className="mt-4 flex items-center justify-between">
            <p className="text-sm text-gray-600">
              {inputText.length} characters
            </p>
            
            <button
              onClick={analyzeMessage}
              disabled={loading || !inputText.trim()}
              className="px-6 py-3 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              {loading ? 'Analyzing...' : 'Analyze Message'}
            </button>
          </div>

          {error && (
            <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
              {error}
            </div>
          )}
        </div>

        {/* Results Section */}
        {result && (
          <>
            {/* Risk Dashboard */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
              {/* Risk Score Card */}
              <div className={`bg-white rounded-lg shadow-md p-6 ${getRiskColor(result.risk_score)}`}>
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold">Risk Score</h3>
                  {getRiskIcon(result.risk_score)}
                </div>
                <div className="text-4xl font-bold mb-2">
                  {result.risk_score}%
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full ${
                      result.risk_score >= 70
                        ? 'bg-red-600'
                        : result.risk_score >= 40
                        ? 'bg-yellow-600'
                        : 'bg-green-600'
                    }`}
                    style={{ width: `${result.risk_score}%` }}
                  />
                </div>
              </div>

              {/* Classification Card */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Classification
                </h3>
                <div className={`text-2xl font-bold ${
                  result.classification === 'Phishing'
                    ? 'text-red-600'
                    : result.classification === 'Suspicious'
                    ? 'text-yellow-600'
                    : 'text-green-600'
                }`}>
                  {result.classification}
                </div>
                <div className="mt-2 text-sm text-gray-600">
                  Confidence: {(result.confidence * 100).toFixed(1)}%
                </div>
              </div>

              {/* Threat Indicators Card */}
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  Threat Indicators
                </h3>
                <div className="text-3xl font-bold text-gray-900 mb-2">
                  {result.flags.length}
                </div>
                <div className="text-sm text-gray-600">
                  {result.suspicious_phrase_count} suspicious phrases detected
                </div>
              </div>
            </div>

            {/* Detected Threats */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Detected Threats
              </h3>
              
              {result.flags.length > 0 ? (
                <ul className="space-y-2">
                  {result.flags.map((flag, index) => (
                    <li key={index} className="flex items-start space-x-3 p-3 bg-red-50 rounded-lg">
                      <AlertTriangle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                      <span className="text-gray-800">{flag}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-gray-600">No threats detected</p>
              )}
            </div>

            {/* Highlighted Message */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Message Analysis
              </h3>
              <div className="text-sm text-gray-600 mb-3">
                Suspicious phrases are highlighted below:
              </div>
              <div
                className="p-4 bg-gray-50 rounded-lg border border-gray-200 whitespace-pre-wrap font-mono text-sm"
                dangerouslySetInnerHTML={{ __html: result.highlighted_text || inputText }}
              />
            </div>

            {/* URL Analysis */}
            {result.urls && result.urls.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6 mb-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  URL Threat Analysis
                </h3>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                          URL
                        </th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                          Risk Level
                        </th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                          HTTPS
                        </th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                          Risk Score
                        </th>
                        <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                          Issues
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                      {result.urls.map((url, index) => (
                        <tr key={index} className="hover:bg-gray-50">
                          <td className="px-4 py-3">
                            <div className="flex items-center space-x-2">
                              <ExternalLink className="w-4 h-4 text-gray-400" />
                              <span className="text-sm text-gray-900 font-mono truncate max-w-xs">
                                {url.url}
                              </span>
                            </div>
                          </td>
                          <td className="px-4 py-3">
                            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getURLRiskColor(url.risk_level)}`}>
                              {url.risk_level}
                            </span>
                          </td>
                          <td className="px-4 py-3">
                            <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                              url.is_https ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                            }`}>
                              {url.is_https ? 'Yes' : 'No'}
                            </span>
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-900">
                            {url.risk_score}/100
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-600">
                            {url.risk_factors && url.risk_factors.length > 0
                              ? url.risk_factors.slice(0, 2).join(', ')
                              : 'None'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Safety Recommendations */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-xl font-semibold text-gray-900 mb-4">
                Safety Recommendations
              </h3>
              <ul className="space-y-3">
                {result.recommendations.map((rec, index) => (
                  <li key={index} className="flex items-start space-x-3">
                    <Shield className="w-5 h-5 text-indigo-600 flex-shrink-0 mt-0.5" />
                    <span className="text-gray-700">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-gray-600">
            AI Phishing Detection Platform - Cybersecurity Demo Project 2025
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
