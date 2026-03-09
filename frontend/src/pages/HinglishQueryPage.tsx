import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import Editor from '@monaco-editor/react';
import { queryService } from '../services/queryService';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import type { SupportedLanguage, SolutionResponse, APIError } from '../types';
import './HinglishQueryPage.css';

const SUPPORTED_LANGUAGES = [
  { code: 'en' as SupportedLanguage, name: 'English' },
  { code: 'hi' as SupportedLanguage, name: 'हिंदी' },
];

const EXAMPLE_QUERIES = [
  'array me duplicate kaise remove kare',
  'fibonacci series print karo',
  'string ko reverse kaise kare',
  'prime number check karne ka code',
];

export default function HinglishQueryPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [query, setQuery] = useState('');
  const [language, setLanguage] = useState<SupportedLanguage>(
    (user?.preferred_language as SupportedLanguage) || 'hi'
  );
  const [result, setResult] = useState<SolutionResponse | null>(null);

  const queryMutation = useMutation({
    mutationFn: queryService.processQuery,
    onSuccess: (data) => {
      setResult(data);
      toast.success('Solution generated successfully!');
    },
    onError: (error) => {
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to process query. Please try again.');
    },
  });

  const handleSubmit = () => {
    if (!query.trim()) return;

    queryMutation.mutate({
      query,
      language: language,
      user_id: user?.user_id || '',
    });
  };

  const handleExampleClick = (example: string) => {
    setQuery(example);
  };

  const handleCopyCode = () => {
    if (result?.code) {
      navigator.clipboard.writeText(result.code);
      toast.success('Code copied to clipboard!');
    }
  };

  const error = queryMutation.error as APIError | null;

  return (
    <div className="hinglish-query-page">
      <toast.ToastContainer />
      <div className="page-header">
        <h1>Hinglish Query</h1>
        <p>Ask coding questions in your natural language</p>
      </div>

      <div className="query-container">
        <div className="input-section">
          <div className="section-header">
            <h2>Your Question</h2>
          </div>

          <div className="language-section">
            <label htmlFor="language-select">Language:</label>
            <select
              id="language-select"
              value={language}
              onChange={(e) => setLanguage(e.target.value as SupportedLanguage)}
              className="language-select"
            >
              {SUPPORTED_LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name}
                </option>
              ))}
            </select>
          </div>

          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., array me duplicate kaise remove kare"
            className="query-textarea"
            rows={4}
          />

          <button
            onClick={handleSubmit}
            disabled={queryMutation.isPending || !query.trim()}
            className="btn btn-primary submit-btn"
          >
            {queryMutation.isPending ? (
              <>
                <span className="spinner-small"></span>
                Processing...
              </>
            ) : (
              'Get Solution'
            )}
          </button>

          <div className="examples-section">
            <h3>Example Queries:</h3>
            <div className="examples-grid">
              {EXAMPLE_QUERIES.map((example, index) => (
                <button
                  key={index}
                  onClick={() => handleExampleClick(example)}
                  className="example-btn"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="output-section">
          <div className="section-header">
            <h2>Solution</h2>
          </div>

          {error && (
            <div className="error-message" role="alert">
              <strong>Error:</strong> {error.message_localized || error.message || 'An unexpected error occurred. Please try again.'}
            </div>
          )}

          {queryMutation.isPending && (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>Generating solution...</p>
            </div>
          )}

          {result && !queryMutation.isPending && (
            <div className="solution-result">
              <div className="intent-section">
                <h3>Understanding:</h3>
                <div className="intent-grid">
                  <div className="intent-item">
                    <span className="intent-label">Task:</span>
                    <span className="intent-value">{result.intent.programming_task}</span>
                  </div>
                  <div className="intent-item">
                    <span className="intent-label">Language:</span>
                    <span className="intent-value">{result.intent.programming_language}</span>
                  </div>
                  <div className="intent-item">
                    <span className="intent-label">Difficulty:</span>
                    <span className="intent-value">{result.intent.difficulty_level}</span>
                  </div>
                </div>
              </div>

              <div className="code-section">
                <div className="code-header">
                  <h3>Code:</h3>
                  <button onClick={handleCopyCode} className="copy-btn" title="Copy code">
                    📋 Copy
                  </button>
                </div>
                <div className="code-editor-wrapper">
                  <Editor
                    height="300px"
                    language={result.intent.programming_language.toLowerCase()}
                    value={result.code}
                    theme="vs-dark"
                    options={{
                      readOnly: true,
                      minimap: { enabled: false },
                      fontSize: 14,
                    }}
                  />
                </div>
              </div>

              <div className="explanation-section">
                <h3>Explanation:</h3>
                <p className="explanation-text">{result.explanation}</p>
              </div>

              {result.complexity && (
                <div className="complexity-section">
                  <h3>Complexity:</h3>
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

              {result.tips && Array.isArray(result.tips) && result.tips.length > 0 && (
                <div className="tips-section">
                  <h3>Tips:</h3>
                  <ul className="tips-list">
                    {result.tips.map((tip, index) => (
                      <li key={index}>{tip}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {!result && !queryMutation.isPending && !error && (
            <div className="empty-state">
              <p>Ask a question to get started</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
