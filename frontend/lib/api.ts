const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Message {
  role: string;
  content: string;
  conversation_id?: string;
  type?: string;
  name?: string;
  tool_call_id?: string;
}

export interface ProcessMessageRequest {
  new_message: string;
  conversation_id?: string;
}

export interface ProcessMessageResponse {
  messages: Message[];
  conversation_id: string;
  blocked?: boolean;
  blocked_reason?: string;
}

export interface ConversationMessagesResponse {
  conversation_id: string;
  messages: Message[];
  total_messages: number;
  offset: number;
  limit: number;
}

export interface StreamEvent {
  type: 'start' | 'token' | 'end' | 'error';
  content?: string;
  conversation_id?: string;
  full_response?: string;
}

export async function getConversations(): Promise<Message[]> {
  const response = await fetch(`${API_BASE_URL}/conversations`);
  if (!response.ok) {
    throw new Error('Failed to fetch conversations');
  }
  return response.json();
}

export async function processMessage(
  request: ProcessMessageRequest
): Promise<ProcessMessageResponse> {
  const response = await fetch(`${API_BASE_URL}/process_message`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error('Failed to process message');
  }

  return response.json();
}

export async function streamMessage(
  message: string,
  conversationId?: string,
  onToken: (token: string) => void = () => {},
  onComplete: (fullResponse: string) => void = () => {},
  onError: (error: string) => void = () => {}
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/stream_message`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message, conversation_id: conversationId }),
  });

  if (!response.ok) {
    throw new Error('Failed to stream message');
  }

  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error('No response body');
  }

  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() || '';

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = line.slice(6);
        if (data === '[DONE]') {
          return;
        }
        try {
          const event: StreamEvent = JSON.parse(data);
          if (event.type === 'token' && event.content) {
            onToken(event.content);
          } else if (event.type === 'end' && event.full_response) {
            onComplete(event.full_response);
          } else if (event.type === 'error' && event.content) {
            onError(event.content);
          }
        } catch (e) {
          console.error('Failed to parse SSE event:', e);
        }
      }
    }
  }
}

export async function getConversationMessages(
  conversationId: string,
  limit: number = 50,
  offset: number = 0
): Promise<ConversationMessagesResponse> {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${conversationId}?limit=${limit}&offset=${offset}`
  );

  if (!response.ok) {
    throw new Error('Failed to fetch conversation messages');
  }

  return response.json();
}
