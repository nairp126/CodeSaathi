import { apiClient } from './api';

export interface QueryHistoryItem {
  query_id: string;
  user_id: string;
  query_type: 'code_explanation' | 'debug_assistant' | 'hinglish_query';
  query_text: string;
  code_snippet?: string;
  language: string;
  model_used?: string;
  cached?: boolean;
  conversation_id?: string;
  timestamp: string;
}

export interface QueryHistoryResponse {
  queries: QueryHistoryItem[];
}

export const historyService = {
  async getQueryHistory(limit: number = 50): Promise<QueryHistoryResponse> {
    const response = await apiClient.get<{ data: QueryHistoryResponse }>(`/history?limit=${limit}`);
    return response.data.data;
  },
};
