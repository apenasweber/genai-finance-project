'use client';

import { useState, useEffect, useCallback } from 'react';
import Sidebar from '@/components/Sidebar';
import MessageList from '@/components/MessageList';
import ChatInput from '@/components/ChatInput';
import { Conversation, ChatMessage } from '@/lib/types';
import { getConversations, processMessage, getConversationMessages } from '@/lib/api';

export default function Home() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isFetchingConversations, setIsFetchingConversations] = useState(true);

  const fetchConversations = useCallback(async () => {
    try {
      const convos = await getConversations();
      const formattedConvos: Conversation[] = convos.map((msg) => ({
        id: msg.conversation_id || '',
        lastMessage: msg.content,
        role: msg.role,
      }));
      setConversations(formattedConvos);
    } catch (error) {
      console.error('Error fetching conversations:', error);
    } finally {
      setIsFetchingConversations(false);
    }
  }, []);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  const handleNewChat = () => {
    setCurrentConversationId(null);
    setMessages([]);
  };

  const handleSelectConversation = async (id: string) => {
    setCurrentConversationId(id);
    setIsLoading(true);

    try {
      const response = await getConversationMessages(id);

      // Convert messages to ChatMessage format with IDs
      const fetchedMessages: ChatMessage[] = response.messages.map((msg, index) => ({
        id: `${id}-${index}`,
        role: msg.role as 'user' | 'assistant' | 'system' | 'tool',
        content: msg.content,
        type: msg.type,
        name: msg.name,
        tool_call_id: msg.tool_call_id,
      }));

      setMessages(fetchedMessages);
    } catch (error) {
      console.error('Error fetching conversation messages:', error);
      setMessages([]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (content: string) => {
    if (isLoading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content,
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await processMessage({
        new_message: content,
        conversation_id: currentConversationId || undefined,
      });

      // Convert the new messages from the response to ChatMessage format
      // Skip the first message if it's the user message (already added to UI)
      const messagesToAdd = response.messages.filter(
        (msg, index) => !(index === 0 && msg.role === 'user' && msg.content === content)
      );

      const newMessages: ChatMessage[] = messagesToAdd.map((msg, index) => ({
        id: `${Date.now()}-${index}`,
        role: msg.role as 'user' | 'assistant' | 'system' | 'tool',
        content: msg.content,
        type: msg.type,
        name: msg.name,
        tool_call_id: msg.tool_call_id,
      }));

      setMessages((prev) => [...prev, ...newMessages]);

      // Update conversation ID if this was a new conversation
      if (!currentConversationId && response.conversation_id) {
        setCurrentConversationId(response.conversation_id);
      }

      // Refresh the conversations list
      fetchConversations();
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, there was an error processing your message.',
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-gray-950">
      <Sidebar
        conversations={conversations}
        currentConversationId={currentConversationId}
        onSelectConversation={handleSelectConversation}
        onNewChat={handleNewChat}
      />
      <div className="flex-1 flex flex-col">
        <div className="border-b border-gray-800 p-4 bg-gray-900">
          <h1 className="text-xl font-semibold">
            {currentConversationId ? 'Chat' : 'New Chat'}
          </h1>
        </div>
        <MessageList messages={messages} isLoading={isLoading} />
        <ChatInput onSendMessage={handleSendMessage} disabled={isLoading} />
      </div>
    </div>
  );
}
