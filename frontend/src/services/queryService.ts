import { apiClient, apiService } from './api';
import type { QueryRequest, SolutionResponse } from '../types';

export const queryService = {
  async processQuery(request: QueryRequest): Promise<SolutionResponse> {
    try {
      const response = await apiClient.post<{ data: SolutionResponse }>('/query', request);
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },
};
