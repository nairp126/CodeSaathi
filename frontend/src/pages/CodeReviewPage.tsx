import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import CodeEditor from '../components/CodeEditor';
import { codeReviewService } from '../services/codeReviewService';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import type { ProgrammingLanguage, SupportedLanguage, CodeReviewResponse, APIError } from '../types';
import './CodeReviewPage.css';

const SUPPORTED_LANGUAGES = [
  { code: 'en' as SupportedLanguage, name: 'English' },
  { code: 'hi' as SupportedLanguage, name: 'हिंदी' },
  { code: 'ta' as SupportedLanguage, name: 'தமிழ்' },
  { code: 'te' as SupportedLanguage, name: 'తెలుగు' },
  { code: 'bn' as SupportedLanguage, name: 'বাংলা' },
  { code: 'mr' as SupportedLanguage, name: 'मराठी' },
  { code: 'gu' as SupportedLanguage, name: 'ગુજરાતી' },
];

export default function CodeReviewPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [code, setCode] = useState('# Enter your code here for review\ndef calculate_sum(numbers):\n    total = 0\n    for num in numbers:\n        total = total + num\n    return total');
  const [programmingLanguage, setProgrammingLanguage] = useState<ProgrammingLanguage>('python');
  const [reviewLanguage, setReviewLanguage] = useState<SupportedLanguage>(
    (user?.preferred_language as SupportedLanguage) || 'en'
  );
  const [result, setResult] = useState<CodeReviewResponse | null>(null);

  const reviewMutation = useMutation({
    mutationFn: codeReviewService.reviewCode,
    onSuccess: (data) => {
      console.log('Review response:', data);
      setResult(data);
      toast.success('Code review completed successfully!');
    },
    onError: (error) => {
      console.error('Review error:', error);
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to review code. Please try again.');
    },
  });

  const handleReview = () => {
    if (!code.trim()) {
      return;
    }

    reviewMutation.mutate({
      code,
      programming_language: programmingLanguage,
      review_language: reviewLanguage,
      user_id: user?.user_id,
    });
  };

  const error = reviewMutation.error as APIError | null;

  return (
    <div className="code-review-page">
      <toast.ToastContainer />
      <div className="page-header">
        <h1>Code Review Assistant</h1>
        <p>Get comprehensive code reviews with constructive feedback in your preferred language</p>
      </div>

      <div className="review-container">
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

          <div className="language-section">
            <label htmlFor="review-language">
              Review Language:
            </label>
            <select
              id="review-language"
              value={reviewLanguage}
              onChange={(e) => setReviewLanguage(e.target.value as SupportedLanguage)}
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
            onClick={handleReview}
            disabled={reviewMutation.isPending || !code.trim()}
            className="btn btn-primary review-btn"
          >
            {reviewMutation.isPending ? (
              <>
                <span className="spinner-small"></span>
                Reviewing...
              </>
            ) : (
              'Review Code'
            )}
          </button>
        </div>

        <div className="output-section">
          <div className="section-header">
            <h2>Review Results</h2>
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

          {reviewMutation.isPending && (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>Analyzing your code...</p>
            </div>
          )}

          {result && !reviewMutation.isPending && (
            <div className="review-result">
              {/* What's Done Well */}
              {result.whats_done_well && Array.isArray(result.whats_done_well) && result.whats_done_well.length > 0 && (
                <div className="review-section positive-section">
                  <h3>✅ What's Done Well</h3>
                  <ul className="review-list">
                    {result.whats_done_well.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Bugs and Issues */}
              {result.bugs_and_issues && Array.isArray(result.bugs_and_issues) && result.bugs_and_issues.length > 0 && (
                <div className="review-section bugs-section">
                  <h3>🐛 Bugs and Issues</h3>
                  <ul className="review-list">
                    {result.bugs_and_issues.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Better Approaches */}
              {result.better_approaches && Array.isArray(result.better_approaches) && result.better_approaches.length > 0 && (
                <div className="review-section improvements-section">
                  <h3>💡 Better Approaches</h3>
                  <ul className="review-list">
                    {result.better_approaches.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Style Improvements */}
              {result.style_improvements && Array.isArray(result.style_improvements) && result.style_improvements.length > 0 && (
                <div className="review-section style-section">
                  <h3>✨ Style Improvements</h3>
                  <ul className="review-list">
                    {result.style_improvements.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Learning Resources */}
              {result.learning_resources && Array.isArray(result.learning_resources) && result.learning_resources.length > 0 && (
                <div className="review-section learning-section">
                  <h3>📚 Learning Resources</h3>
                  <ul className="review-list">
                    {result.learning_resources.map((item, index) => (
                      <li key={index}>{item}</li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Overall Assessment */}
              {result.overall_assessment && (
                <div className="assessment-section">
                  <h3>📋 Overall Assessment</h3>
                  <p className="assessment-text">{result.overall_assessment}</p>
                </div>
              )}
            </div>
          )}

          {!result && !reviewMutation.isPending && !error && (
            <div className="empty-state">
              <div className="empty-state-icon">🔍</div>
              <p>Enter your code and click "Review Code" to get a comprehensive analysis</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
