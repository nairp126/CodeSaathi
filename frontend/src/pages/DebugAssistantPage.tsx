import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import CodeEditor from '../components/CodeEditor';
import { debugService } from '../services/debugService';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import type { ProgrammingLanguage, SupportedLanguage, DebugResponse, APIError } from '../types';
import './DebugAssistantPage.css';

const SUPPORTED_LANGUAGES = [
  { code: 'en' as SupportedLanguage, name: 'English' },
  { code: 'hi' as SupportedLanguage, name: 'हिंदी' },
];

interface Message {
  role: 'user' | 'assistant';
  content: string;
  response?: DebugResponse;
}

export default function DebugAssistantPage() {
  const { user } = useAuth();
  const toast = useToast();
  const [code, setCode] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const [programmingLanguage, setProgrammingLanguage] = useState<ProgrammingLanguage>('python');
  const [explanationLanguage, setExplanationLanguage] = useState<SupportedLanguage>(
    (user?.preferred_language as SupportedLanguage) || 'en'
  );
  const [messages, setMessages] = useState<Message[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>();

  const debugMutation = useMutation({
    mutationFn: debugService.analyzeError,
    onSuccess: (data) => {
      setConversationId(data.conversation_id);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: data.problem,
          response: data,
        },
      ]);
      setErrorMessage('');
      toast.success('Error analyzed successfully!');
    },
    onError: (error) => {
      const apiError = error as unknown as APIError;
      toast.error(apiError.message_localized || apiError.message || 'Failed to analyze error. Please try again.');
    },
  });

  const handleAnalyze = () => {
    if (!code.trim() || !errorMessage.trim()) {
      return;
    }

    setMessages(prev => [
      ...prev,
      {
        role: 'user',
        content: errorMessage,
      },
    ]);

    debugMutation.mutate({
      error_message: errorMessage,
      code,
      language: explanationLanguage,
      user_id: user?.user_id,
      conversation_id: conversationId,
    });
  };

  const error = debugMutation.error as APIError | null;

  return (
    <div className="debug-assistant-page">
      <toast.ToastContainer />
      <div className="page-header">
        <h1>Debug Assistant</h1>
        <p>Get help debugging your code in your preferred language</p>
      </div>

      <div className="debug-container">
        <div className="input-section">
          <div className="section-header">
            <h2>Your Code</h2>
          </div>

          <CodeEditor
            value={code}
            onChange={setCode}
            language={programmingLanguage}
            onLanguageChange={setProgrammingLanguage}
            height="300px"
          />

          <div className="error-input-section">
            <label htmlFor="error-message">
              Error Message
            </label>
            <textarea
              id="error-message"
              value={errorMessage}
              onChange={(e) => setErrorMessage(e.target.value)}
              placeholder="Paste your error message here..."
              className="error-textarea"
              rows={4}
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
            onClick={handleAnalyze}
            disabled={debugMutation.isPending || !code.trim() || !errorMessage.trim()}
            className="btn btn-primary analyze-btn"
          >
            {debugMutation.isPending ? (
              <>
                <span className="spinner-small"></span>
                Analyzing...
              </>
            ) : (
              'Analyze Error'
            )}
          </button>
        </div>

        <div className="chat-section">
          <div className="section-header">
            <h2>Conversation</h2>
          </div>

          {error && (
            <div className="error-message" role="alert">
              <strong>Error:</strong> {error.message_localized || error.message || 'An unexpected error occurred. Please try again.'}
            </div>
          )}

          <div className="messages-container">
            {messages.length === 0 && !debugMutation.isPending && (
              <div className="empty-state">
                <p>Enter your code and error message to start debugging</p>
              </div>
            )}

            {messages.map((message, index) => (
              <div key={index} className={`message message-${message.role}`}>
                {message.role === 'user' ? (
                  <div className="message-content">
                    <strong>Error:</strong> {message.content}
                  </div>
                ) : (
                  <div className="message-content">
                    <div className="debug-response">
                      {message.response?.problem && (
                        <div className="response-section">
                          <h4>🔍 Problem</h4>
                          <p>{message.response.problem}</p>
                        </div>
                      )}

                      {message.response?.meaning && (
                        <div className="response-section">
                          <h4>💡 Meaning</h4>
                          <p>{message.response.meaning}</p>
                        </div>
                      )}

                      {message.response?.location && (
                        <div className="response-section">
                          <h4>📍 Location</h4>
                          <p>{message.response.location}</p>
                        </div>
                      )}

                      {message.response?.solution && (
                        <div className="response-section">
                          <h4>✅ Solution</h4>
                          <p>{message.response.solution}</p>
                        </div>
                      )}

                      {message.response?.corrected_code && (
                        <div className="response-section">
                          <h4>📝 Corrected Code</h4>
                          <pre className="corrected-code">
                            <code>{message.response.corrected_code}</code>
                          </pre>
                        </div>
                      )}

                      {message.response?.prevention && (
                        <div className="response-section">
                          <h4>🛡️ Prevention</h4>
                          <p>{message.response.prevention}</p>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            ))}

            {debugMutation.isPending && (
              <div className="message message-assistant">
                <div className="message-content">
                  <div className="loading-state">
                    <div className="spinner"></div>
                    <p>Analyzing your error...</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
