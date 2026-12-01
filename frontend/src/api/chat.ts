import { apiClient } from './client';

export interface ChatMessageResponse {
  reply: string;
  model: string;
}

export async function sendChatMessage(message: string): Promise<ChatMessageResponse> {
  const { data } = await apiClient.post<ChatMessageResponse>('/chat/message', { message });
  return data;
}

export async function resetChatHistory(): Promise<void> {
  await apiClient.delete('/chat/history');
}