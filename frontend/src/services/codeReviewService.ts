import { apiClient, apiService } from './api';
import type {
  CodeReviewRequest,
  CodeReviewResponse,
} from '../types';

export const codeReviewService = {
  async reviewCode(request: CodeReviewRequest): Promise<CodeReviewResponse> {
    try {
      const response = await apiClient.post<{ data: CodeReviewResponse }>('/review', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },
};
