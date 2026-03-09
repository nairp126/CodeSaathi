// User and Authentication Types
export interface User {
  user_id: string;
  email: string;
  name: string;
  preferred_language: string;
  skill_level: 'beginner' | 'intermediate' | 'advanced';
  subscription_tier: 'free' | 'pro';
  created_at: string;
  last_active: string;
}

export interface AuthResponse {
  access_token: string;
  id_token: string;
  refresh_token: string;
  user_id: string;
  email: string;
  role: string;
  expires_in: number;
}

export interface SignupResponse {
  user_id: string;
  email: string;
  name: string;
  email_verified: boolean;
  message: string;
}

export interface VerifyEmailData {
  email: string;
  code: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface SignupData extends LoginCredentials {
  name: string;
  preferred_language: string;
}

// Code Explanation Types
export interface ExplanationRequest {
  code: string;
  query: string;
  language: string;
  user_id?: string;
}

export interface ExplanationResponse {
  explanation: string;
  complexity?: {
    time: string;
    space: string;
  };
  suggestions?: string[];
  cached: boolean;
}

// Debug Assistant Types
export interface DebugRequest {
  error_message: string;
  code: string;
  language: string;
  user_id?: string;
  conversation_id?: string;
}

export interface DebugResponse {
  problem: string;
  meaning: string;
  location: string;
  solution: string;
  prevention: string;
  corrected_code?: string;
  conversation_id: string;
}

// Hinglish Query Types
export interface QueryRequest {
  query: string;
  language: string;
  user_id: string;
}

export interface QueryIntent {
  programming_task: string;
  programming_language: string;
  difficulty_level: string;
  concepts: string[];
}

export interface SolutionResponse {
  code: string;
  explanation: string;
  complexity?: {
    time: string;
    space: string;
  };
  tips?: string[];
  intent: QueryIntent;
}

// API Error Types
export interface APIError {
  code: string;
  message: string;
  message_localized?: string;
  retry_after?: number;
  request_id?: string;
}

// Language Types
export type SupportedLanguage = 'en' | 'hi' | 'ta' | 'te' | 'bn' | 'mr' | 'gu';

export interface LanguageOption {
  code: SupportedLanguage;
  name: string;
  nativeName: string;
}

// Programming Language Types
export type ProgrammingLanguage = 'python' | 'javascript' | 'java' | 'cpp' | 'c' | 'go' | 'rust';

export interface ProgrammingLanguageOption {
  id: ProgrammingLanguage;
  name: string;
  monacoId: string;
}

// Query History Types
export interface QueryHistoryItem {
  query_id: string;
  timestamp: string;
  query_text: string;
  query_type: 'explanation' | 'debugging' | 'hinglish';
  language: string;
  user_feedback?: 'thumbs_up' | 'thumbs_down';
}

// User Context Types
export interface UserContext {
  completed_topics: string[];
  weak_areas: string[];
  frequent_errors: ErrorPattern[];
  recent_topics: string[];
  total_queries: number;
}

export interface ErrorPattern {
  error_type: string;
  count: number;
  last_occurrence: string;
  language: string;
}

// Code Review Types
export interface CodeReviewRequest {
  code: string;
  programming_language: string;
  review_language: string;
  user_id?: string;
}

export interface CodeReviewResponse {
  code: string;
  language: string;
  review_language: string;
  whats_done_well: string[];
  bugs_and_issues: string[];
  better_approaches: string[];
  style_improvements: string[];
  learning_resources: string[];
  overall_assessment: string;
  cached?: boolean;
}

// Interview Bot Types
export interface InterviewStartRequest {
  user_id: string;
  topic: string;
  language: string;
  skill_level: 'beginner' | 'intermediate' | 'advanced';
}

export interface InterviewQuestion {
  question_number: number;
  question_text: string;
  difficulty: 'easy' | 'medium' | 'hard';
  topic: string;
}

export interface InterviewStartResponse {
  interview_id: string;
  question: InterviewQuestion;
  is_complete: boolean;
}

export interface InterviewAnswerRequest {
  interview_id: string;
  user_id: string;
  answer: string;
}

export interface InterviewAnswerResponse {
  interview_id: string;
  question?: InterviewQuestion;
  feedback?: string;
  is_complete: boolean;
  performance_summary?: PerformanceSummary;
}

export interface InterviewHintRequest {
  interview_id: string;
  user_id: string;
}

export interface InterviewHintResponse {
  interview_id: string;
  hint: string;
  is_complete: boolean;
}

export interface PerformanceSummary {
  overall_rating: 'excellent' | 'good' | 'fair' | 'needs_improvement';
  summary: string;
  strengths: string[];
  improvements: string[];
  study_topics: string[];
  encouragement: string;
  statistics: {
    total_questions: number;
    excellent: number;
    good: number;
    fair: number;
    poor: number;
    hints_used: number;
    average_score: number;
  };
}
