import { useMutation } from '@tanstack/react-query';
import { resetChatHistory, sendChatMessage } from '../api/chat';

export function useSendMessage() {
  return useMutation({ mutationFn: sendChatMessage });
}

export function useResetChat() {
  return useMutation({ mutationFn: resetChatHistory });
}