'use client';

import { ChatMessage } from '@/lib/types';
import { useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MessageListProps {
  messages: ChatMessage[];
  isLoading: boolean;
}

function ToolMessage({ message }: { message: ChatMessage }) {
  const [isExpanded, setIsExpanded] = useState(false);

  const getToolLabel = () => {
    if (message.type === 'tool') {
      return `Tool Response: ${message.name || 'Tool'}`;
    }
    if (message.type === 'ai' && message.name) {
      return `Tool Call: ${message.name}`;
    }
    return 'Tool Message';
  };

  const getTruncatedContent = () => {
    const maxLength = 100;
    if (message.content.length <= maxLength) return message.content;
    return message.content.substring(0, maxLength) + '...';
  };

  return (
    <div className="flex justify-start w-full">
      <div className="max-w-[70%] rounded-lg bg-gray-700 border border-gray-600">
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="w-full px-4 py-2 flex items-center justify-between text-left hover:bg-gray-650 transition-colors"
        >
          <div className="flex items-center gap-2 flex-1 min-w-0">
            <span className="text-xs font-semibold text-gray-400 uppercase tracking-wide">
              {getToolLabel()}
            </span>
            {!isExpanded && (
              <span className="text-xs text-gray-500 truncate">
                {getTruncatedContent()}
              </span>
            )}
          </div>
          <svg
            className={`w-4 h-4 text-gray-400 transition-transform flex-shrink-0 ${
              isExpanded ? 'transform rotate-180' : ''
            }`}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 9l-7 7-7-7"
            />
          </svg>
        </button>
        {isExpanded && (
          <div className="px-4 py-2 border-t border-gray-600">
            <div className="prose prose-sm prose-invert max-w-none text-gray-300">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default function MessageList({ messages, isLoading }: MessageListProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const isToolMessage = (message: ChatMessage) => {
    return message.type === 'tool' || (message.type === 'ai' && message.name);
  };

  return (
    <div className="flex-1 overflow-y-auto p-4 space-y-4">
      {messages.length === 0 ? (
        <div className="h-full flex items-center justify-center text-gray-500">
          <div className="text-center">
            <h2 className="text-2xl font-semibold mb-2">Start a conversation</h2>
            <p className="text-sm">Send a message to begin</p>
          </div>
        </div>
      ) : (
        messages.map((message) => {
          if (isToolMessage(message)) {
            return <ToolMessage key={message.id} message={message} />;
          }

          return (
            <div
              key={message.id}
              className={`flex ${
                message.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              <div
                className={`max-w-[70%] rounded-lg px-4 py-2 ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-800 text-gray-100'
                }`}
              >
                <div className={`prose prose-sm max-w-none ${
                  message.role === 'user' ? 'prose-invert' : 'prose-invert'
                }`}>
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content}
                  </ReactMarkdown>
                </div>
              </div>
            </div>
          );
        })
      )}
      {isLoading && (
        <div className="flex justify-start">
          <div className="max-w-[70%] rounded-lg px-4 py-2 bg-gray-800">
            <div className="flex space-x-2">
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
              <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
            </div>
          </div>
        </div>
      )}
      <div ref={messagesEndRef} />
    </div>
  );
}
