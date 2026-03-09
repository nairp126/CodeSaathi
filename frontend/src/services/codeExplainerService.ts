import { apiClient, apiService } from './api';
import type { ExplanationRequest, ExplanationResponse } from '../types';

export const codeExplainerService = {
  async explainCode(request: ExplanationRequest): Promise<ExplanationResponse> {
    try {
      const response = await apiClient.post<{ data: ExplanationResponse }>('/explain', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async submitFeedback(queryId: string, feedback: 'thumbs_up' | 'thumbs_down'): Promise<void> {
    try {
      await apiClient.post(`/feedback/${queryId}`, { feedback });
    } catch (error) {
      throw apiService.handleError(error);
    }
  },
};
