'use client';

import { Conversation } from '@/lib/types';

interface SidebarProps {
  conversations: Conversation[];
  currentConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
}

export default function Sidebar({
  conversations,
  currentConversationId,
  onSelectConversation,
  onNewChat,
}: SidebarProps) {
  return (
    <div className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col">
      <div className="p-4 border-b border-gray-800">
        <button
          onClick={onNewChat}
          className="w-full py-2 px-4 bg-blue-600 hover:bg-blue-700 rounded-lg font-medium transition-colors"
        >
          New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {conversations.length === 0 ? (
          <div className="p-4 text-gray-500 text-sm">
            No conversations yet
          </div>
        ) : (
          <div className="py-2">
            {conversations.map((conv) => (
              <button
                key={conv.id}
                onClick={() => onSelectConversation(conv.id)}
                className={`w-full px-4 py-3 text-left hover:bg-gray-800 transition-colors border-l-2 ${
                  currentConversationId === conv.id
                    ? 'border-blue-500 bg-gray-800'
                    : 'border-transparent'
                }`}
              >
                <div className="text-sm truncate">
                  {conv.lastMessage}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {conv.role === 'user' ? 'You' : 'AI'}
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
