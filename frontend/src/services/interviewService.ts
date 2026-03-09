import { apiClient, apiService } from './api';
import type {
  InterviewStartRequest,
  InterviewStartResponse,
  InterviewAnswerRequest,
  InterviewAnswerResponse,
  InterviewHintRequest,
  InterviewHintResponse,
} from '../types';

export const interviewService = {
  async startInterview(request: InterviewStartRequest): Promise<InterviewStartResponse> {
    try {
      const response = await apiClient.post<{ data: InterviewStartResponse }>('/interview/start', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async submitAnswer(request: InterviewAnswerRequest): Promise<InterviewAnswerResponse> {
    try {
      const response = await apiClient.post<{ data: InterviewAnswerResponse }>('/interview/answer', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async requestHint(request: InterviewHintRequest): Promise<InterviewHintResponse> {
    try {
      const response = await apiClient.post<{ data: InterviewHintResponse }>('/interview/hint', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },
};
