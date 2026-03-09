import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { interviewService } from '../services/interviewService';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import type { 
  SupportedLanguage, 
  InterviewQuestion, 
  PerformanceSummary,
  APIError 
} from '../types';
import './InterviewPage.css';

const SUPPORTED_LANGUAGES = [
  { code: 'en' as SupportedLanguage, name: 'English' },
  { code: 'hi' as SupportedLanguage, name: 'हिंदी' },
];

const TOPICS = [
  'Data Structures',
  'Algorithms',
  'Python Programming',
  'JavaScript Programming',
  'System Design',
  'Database Design',
  'Object-Oriented Programming',
  'Web Development',
];

const SKILL_LEVELS = [
  { value: 'beginner', label: 'Beginner' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' },
];

export default function InterviewPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [interviewId, setInterviewId] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState<InterviewQuestion | null>(null);
  const [answer, setAnswer] = useState('');
  const [topic, setTopic] = useState(TOPICS[0]);
  const [language, setLanguage] = useState<SupportedLanguage>(
    (user?.preferred_language as SupportedLanguage) || 'en'
  );
  const [skillLevel, setSkillLevel] = useState<'beginner' | 'intermediate' | 'advanced'>('intermediate');
  const [feedback, setFeedback] = useState<string | null>(null);
  const [hint, setHint] = useState<string | null>(null);
  const [isComplete, setIsComplete] = useState(false);
  const [performanceSummary, setPerformanceSummary] = useState<PerformanceSummary | null>(null);

  const startMutation = useMutation({
    mutationFn: interviewService.startInterview,
    onSuccess: (data) => {
      setInterviewId(data.interview_id);
      setCurrentQuestion(data.question);
      setIsComplete(false);
      setFeedback(null);
      setHint(null);
      setPerformanceSummary(null);
      setAnswer('');
      toast.success('Interview started! Good luck!');
    },
    onError: (error) => {
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to start interview. Please try again.');
    },
  });

  const answerMutation = useMutation({
    mutationFn: interviewService.submitAnswer,
    onSuccess: (data) => {
      setFeedback(data.feedback || null);
      setHint(null);
      setAnswer('');
      
      if (data.is_complete) {
        setIsComplete(true);
        setCurrentQuestion(null);
        setPerformanceSummary(data.performance_summary || null);
        toast.success('Interview completed! Check your performance summary.');
      } else {
        setCurrentQuestion(data.question || null);
        toast.success('Answer submitted! Here\'s your next question.');
      }
    },
    onError: (error) => {
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to submit answer. Please try again.');
    },
  });

  const hintMutation = useMutation({
    mutationFn: interviewService.requestHint,
    onSuccess: (data) => {
      setHint(data.hint);
      toast.info('Hint provided! Use it wisely.');
    },
    onError: (error) => {
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to get hint. Please try again.');
    },
  });

  const handleStart = () => {
    if (!user?.user_id) return;

    startMutation.mutate({
      user_id: user.user_id,
      topic,
      language,
      skill_level: skillLevel,
    });
  };

  const handleSubmitAnswer = () => {
    if (!interviewId || !user?.user_id || !answer.trim()) return;

    answerMutation.mutate({
      interview_id: interviewId,
      user_id: user.user_id,
      answer: answer.trim(),
    });
  };

  const handleRequestHint = () => {
    if (!interviewId || !user?.user_id) return;

    hintMutation.mutate({
      interview_id: interviewId,
      user_id: user.user_id,
    });
  };

  const handleNewInterview = () => {
    setInterviewId(null);
    setCurrentQuestion(null);
    setAnswer('');
    setFeedback(null);
    setHint(null);
    setIsComplete(false);
    setPerformanceSummary(null);
  };

  const error = (startMutation.error || answerMutation.error || hintMutation.error) as APIError | null;

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty) {
      case 'easy': return '#10b981';
      case 'medium': return '#f59e0b';
      case 'hard': return '#ef4444';
      default: return '#6b7280';
    }
  };

  const getRatingColor = (rating: string) => {
    switch (rating) {
      case 'excellent': return '#10b981';
      case 'good': return '#3b82f6';
      case 'fair': return '#f59e0b';
      case 'needs_improvement': return '#ef4444';
      default: return '#6b7280';
    }
  };

  return (
    <div className="interview-page">
      <toast.ToastContainer />
      <div className="page-header">
        <h1>Interview Preparation Bot</h1>
        <p>Practice technical interviews with AI-powered questions and feedback</p>
      </div>

      {error && (
        <div className="error-message" role="alert">
          <strong>Error:</strong> {error.message_localized || error.message || 'An unexpected error occurred. Please try again.'}
        </div>
      )}

      {!interviewId && !isComplete && (
        <div className="setup-container">
          <div className="setup-card">
            <h2>Start Your Interview</h2>
            
            <div className="form-group">
              <label htmlFor="topic">Topic</label>
              <select
                id="topic"
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="form-select"
              >
                {TOPICS.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="skill-level">Skill Level</label>
              <select
                id="skill-level"
                value={skillLevel}
                onChange={(e) => setSkillLevel(e.target.value as 'beginner' | 'intermediate' | 'advanced')}
                className="form-select"
              >
                {SKILL_LEVELS.map((level) => (
                  <option key={level.value} value={level.value}>{level.label}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="language">Interview Language</label>
              <select
                id="language"
                value={language}
                onChange={(e) => setLanguage(e.target.value as SupportedLanguage)}
                className="form-select"
              >
                {SUPPORTED_LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code}>{lang.name}</option>
                ))}
              </select>
            </div>

            <button
              onClick={handleStart}
              disabled={startMutation.isPending}
              className="btn btn-primary start-btn"
            >
              {startMutation.isPending ? (
                <>
                  <span className="spinner-small"></span>
                  Starting...
                </>
              ) : (
                'Start Interview'
              )}
            </button>
          </div>
        </div>
      )}

      {interviewId && currentQuestion && !isComplete && (
        <div className="interview-container">
          <div className="question-section">
            <div className="question-header">
              <div className="question-meta">
                <span className="question-number">Question {currentQuestion.question_number}</span>
                <span 
                  className="difficulty-badge"
                  style={{ backgroundColor: getDifficultyColor(currentQuestion.difficulty) }}
                >
                  {currentQuestion.difficulty.toUpperCase()}
                </span>
                <span className="topic-badge">{currentQuestion.topic}</span>
              </div>
            </div>

            <div className="question-content">
              <p className="question-text">{currentQuestion.question_text}</p>
            </div>

            {hint && (
              <div className="hint-box">
                <h4>💡 Hint</h4>
                <p>{hint}</p>
              </div>
            )}

            {feedback && (
              <div className="feedback-box">
                <h4>📝 Feedback on Previous Answer</h4>
                <p>{feedback}</p>
              </div>
            )}
          </div>

          <div className="answer-section">
            <label htmlFor="answer-input">Your Answer</label>
            <textarea
              id="answer-input"
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
              placeholder="Type your answer here..."
              className="answer-textarea"
              rows={10}
            />

            <div className="action-buttons">
              <button
                onClick={handleRequestHint}
                disabled={hintMutation.isPending}
                className="btn btn-secondary hint-btn"
              >
                {hintMutation.isPending ? (
                  <>
                    <span className="spinner-small"></span>
                    Getting Hint...
                  </>
                ) : (
                  '💡 Request Hint'
                )}
              </button>
              <button
                onClick={handleSubmitAnswer}
                disabled={answerMutation.isPending || !answer.trim()}
                className="btn btn-primary submit-btn"
              >
                {answerMutation.isPending ? (
                  <>
                    <span className="spinner-small"></span>
                    Submitting...
                  </>
                ) : (
                  'Submit Answer'
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {isComplete && performanceSummary && (
        <div className="summary-container">
          <div className="summary-card">
            <h2>🎉 Interview Complete!</h2>

            <div className="overall-rating">
              <div 
                className="rating-badge"
                style={{ backgroundColor: getRatingColor(performanceSummary.overall_rating || 'good') }}
              >
                {(performanceSummary.overall_rating || 'good').replace('_', ' ').toUpperCase()}
              </div>
            </div>

            <div className="summary-text">
              <p>{performanceSummary.summary}</p>
            </div>

            {performanceSummary.statistics && (
              <div className="statistics-section">
                <h3>📊 Statistics</h3>
                <div className="stats-grid">
                  <div className="stat-item">
                    <span className="stat-label">Total Questions</span>
                    <span className="stat-value">{performanceSummary.statistics.total_questions}</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">Average Score</span>
                    <span className="stat-value">{performanceSummary.statistics.average_score.toFixed(1)}/4.0</span>
                  </div>
                  <div className="stat-item">
                    <span className="stat-label">Hints Used</span>
                    <span className="stat-value">{performanceSummary.statistics.hints_used}</span>
                  </div>
                </div>
                <div className="performance-breakdown">
                  <div className="breakdown-item excellent">
                    <span>Excellent: {performanceSummary.statistics.excellent}</span>
                  </div>
                  <div className="breakdown-item good">
                    <span>Good: {performanceSummary.statistics.good}</span>
                  </div>
                  <div className="breakdown-item fair">
                    <span>Fair: {performanceSummary.statistics.fair}</span>
                  </div>
                  <div className="breakdown-item poor">
                    <span>Poor: {performanceSummary.statistics.poor}</span>
                  </div>
                </div>
              </div>
            )}

            {performanceSummary.strengths && Array.isArray(performanceSummary.strengths) && performanceSummary.strengths.length > 0 && (
              <div className="strengths-section">
                <h3>💪 Strengths</h3>
                <ul>
                  {performanceSummary.strengths.map((strength, index) => (
                    <li key={index}>{strength}</li>
                  ))}
                </ul>
              </div>
            )}

            {performanceSummary.improvements && Array.isArray(performanceSummary.improvements) && performanceSummary.improvements.length > 0 && (
              <div className="improvements-section">
                <h3>📈 Areas for Improvement</h3>
                <ul>
                  {performanceSummary.improvements.map((improvement, index) => (
                    <li key={index}>{improvement}</li>
                  ))}
                </ul>
              </div>
            )}

            {performanceSummary.study_topics && Array.isArray(performanceSummary.study_topics) && performanceSummary.study_topics.length > 0 && (
              <div className="study-topics-section">
                <h3>📚 Recommended Study Topics</h3>
                <div className="topics-list">
                  {performanceSummary.study_topics.map((topic, index) => (
                    <span key={index} className="topic-tag">{topic}</span>
                  ))}
                </div>
              </div>
            )}

            {performanceSummary.encouragement && (
              <div className="encouragement-section">
                <p>{performanceSummary.encouragement}</p>
              </div>
            )}

            <button
              onClick={handleNewInterview}
              className="btn btn-primary new-interview-btn"
            >
              Start New Interview
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
