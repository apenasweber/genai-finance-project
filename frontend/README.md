# Chat UI

A modern, dark-mode chat interface built with Next.js, TypeScript, and Tailwind CSS.

## Features

- Clean, dark-mode UI optimized for chat interactions
- Sidebar showing conversation history with last message preview
- Real-time message streaming
- New chat functionality
- Responsive design
- Auto-scroll to latest messages

## Getting Started

### Prerequisites

- Node.js 18+ installed
- Backend API running (default: http://localhost:8000)

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables (optional):
```bash
cp .env.local.example .env.local
# Edit .env.local to set NEXT_PUBLIC_API_URL if your API is not on localhost:8000
```

### Running the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

### Building for Production

```bash
npm run build
npm start
```

## API Integration

The app integrates with two backend endpoints:

- `GET /conversations` - Fetches the last 20 conversations with their last messages
- `POST /process_message` - Sends a new message and receives AI response

### API Configuration

Set the API URL in `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Project Structure

```
frontend/
├── app/
│   ├── layout.tsx       # Root layout with dark mode
│   ├── page.tsx         # Main chat page
│   └── globals.css      # Global styles
├── components/
│   ├── Sidebar.tsx      # Conversation list sidebar
│   ├── MessageList.tsx  # Message display area
│   └── ChatInput.tsx    # Message input field
└── lib/
    ├── api.ts           # API client functions
    └── types.ts         # TypeScript type definitions
```

## Technologies

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first styling
- **React Hooks** - State management
