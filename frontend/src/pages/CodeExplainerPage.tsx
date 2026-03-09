import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import CodeEditor from '../components/CodeEditor';
import { codeExplainerService } from '../services/codeExplainerService';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import type { ProgrammingLanguage, SupportedLanguage, ExplanationResponse, APIError } from '../types';
import './CodeExplainerPage.css';

const SUPPORTED_LANGUAGES = [
  { code: 'en' as SupportedLanguage, name: 'English' },
  { code: 'hi' as SupportedLanguage, name: 'हिंदी' },
  { code: 'ta' as SupportedLanguage, name: 'தமிழ்' },
  { code: 'te' as SupportedLanguage, name: 'తెలుగు' },
  { code: 'bn' as SupportedLanguage, name: 'বাংলা' },
  { code: 'mr' as SupportedLanguage, name: 'मराठी' },
  { code: 'gu' as SupportedLanguage, name: 'ગુજરાતી' },
];

export default function CodeExplainerPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [code, setCode] = useState('# Enter your code here\ndef hello_world():\n    print("Hello, World!")');
  const [query, setQuery] = useState('');
  const [programmingLanguage, setProgrammingLanguage] = useState<ProgrammingLanguage>('python');
  const [explanationLanguage, setExplanationLanguage] = useState<SupportedLanguage>(
    (user?.preferred_language as SupportedLanguage) || 'en'
  );
  const [result, setResult] = useState<ExplanationResponse | null>(null);

  const explainMutation = useMutation({
    mutationFn: codeExplainerService.explainCode,
    onSuccess: (data) => {
      console.log('Explanation response:', data);
      setResult(data);
      toast.success('Code explained successfully!');
    },
    onError: (error) => {
      console.error('Explanation error:', error);
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to explain code. Please try again.');
    },
  });

  const handleExplain = () => {
    if (!code.trim()) {
      return;
    }

    explainMutation.mutate({
      code,
      query: query || 'Explain this code',
      language: explanationLanguage,
      user_id: user?.user_id,
    });
  };

  const handleFeedback = async (feedback: 'thumbs_up' | 'thumbs_down') => {
    // In a real implementation, we'd have a query_id from the response
    console.log('Feedback:', feedback);
  };

  const error = explainMutation.error as APIError | null;

  return (
    <div className="code-explainer-page">
      <toast.ToastContainer />
      <div className="page-header">
        <h1>Code Explainer</h1>
        <p>Get detailed explanations of code in your preferred language</p>
      </div>

      <div className="explainer-container">
        <div className="input-section">
          <div className="section-header">
            <h2>Your Code</h2>
          </div>

          <CodeEditor
            value={code}
            onChange={setCode}
            language={programmingLanguage}
            onLanguageChange={setProgrammingLanguage}
            height="400px"
          />

          <div className="query-section">
            <label htmlFor="query-input">
              What would you like to know? (optional)
            </label>
            <input
              id="query-input"
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., How does this function work?"
              className="query-input"
            />
          </div>

          <div className="language-section">
            <label htmlFor="explanation-language">
              Explanation Language:
            </label>
            <select
              id="explanation-language"
              value={explanationLanguage}
              onChange={(e) => setExplanationLanguage(e.target.value as SupportedLanguage)}
              className="language-select"
            >
              {SUPPORTED_LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name}
                </option>
              ))}
            </select>
          </div>

          <button
            onClick={handleExplain}
            disabled={explainMutation.isPending || !code.trim()}
            className="btn btn-primary explain-btn"
          >
            {explainMutation.isPending ? (
              <>
                <span className="spinner-small"></span>
                Explaining...
              </>
            ) : (
              'Explain Code'
            )}
          </button>
        </div>

        <div className="output-section">
          <div className="section-header">
            <h2>Explanation</h2>
            {result && result.cached && (
              <span className="cached-badge" title="Served from cache">
                ⚡ Cached
              </span>
            )}
          </div>

          {error && (
            <div className="error-message" role="alert">
              <strong>Error:</strong> {error.message_localized || error.message || 'An unexpected error occurred. Please try again.'}
            </div>
          )}

          {explainMutation.isPending && (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>Analyzing your code...</p>
            </div>
          )}

          {result && !explainMutation.isPending && (
            <div className="explanation-result">
              <div className="explanation-content">
                <div
                  className="explanation-text"
                  dangerouslySetInnerHTML={{
                    __html: (result.explanation || 'No explanation available').replace(/\n/g, '<br/>'),
                  }}
                />
              </div>

              {result.complexity && (
                <div className="complexity-section">
                  <h3>Complexity Analysis</h3>
                  <div className="complexity-grid">
                    <div className="complexity-item">
                      <span className="complexity-label">Time:</span>
                      <span className="complexity-value">{result.complexity.time}</span>
                    </div>
                    <div className="complexity-item">
                      <span className="complexity-label">Space:</span>
                      <span className="complexity-value">{result.complexity.space}</span>
                    </div>
                  </div>
                </div>
              )}

              {result.suggestions && Array.isArray(result.suggestions) && result.suggestions.length > 0 && (
                <div className="suggestions-section">
                  <h3>Suggestions</h3>
                  <ul className="suggestions-list">
                    {result.suggestions.map((suggestion, index) => (
                      <li key={index}>{suggestion}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="feedback-section">
                <p>Was this explanation helpful?</p>
                <div className="feedback-buttons">
                  <button
                    onClick={() => handleFeedback('thumbs_up')}
                    className="feedback-btn"
                    aria-label="Thumbs up"
                  >
                    👍
                  </button>
                  <button
                    onClick={() => handleFeedback('thumbs_down')}
                    className="feedback-btn"
                    aria-label="Thumbs down"
                  >
                    👎
                  </button>
                </div>
              </div>
            </div>
          )}

          {!result && !explainMutation.isPending && !error && (
            <div className="empty-state">
              <p>Enter your code and click "Explain Code" to get started</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
