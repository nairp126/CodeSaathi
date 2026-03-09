import { apiClient, apiService } from './api';
import type { DebugRequest, DebugResponse } from '../types';

export const debugService = {
  async analyzeError(request: DebugRequest): Promise<DebugResponse> {
    try {
      const response = await apiClient.post<{ data: DebugResponse }>('/debug', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },
};
