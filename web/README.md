# PR Story Explorer - Web UI

Interactive web interface for exploring PR changes with AI-guided walkthroughs.

## Features

- **Story Panel**: Step-by-step narrative of PR changes
- **Code Panel**: Monaco editor with syntax highlighting and diff display
- **Q&A Panel**: Ask questions about the code, get answers with highlighted references
- **Progressive Focusing**: Drill into specific parts of diffs with guided explanations
- **Keyboard Navigation**: Use arrow keys and number keys for quick navigation

## Quick Start

### 1. Start the Backend

```bash
# From repo root
cd web/backend

# Install dependencies (first time only)
pip install -r requirements.txt

# Set your API key
export ANTHROPIC_API_KEY=your-key-here

# Start the server
python server.py
```

The backend runs at http://localhost:8000

### 2. Start the Frontend

```bash
# From repo root
cd web/frontend

# Install dependencies (first time only)
npm install

# Start dev server
npm run dev
```

The frontend runs at http://localhost:5173

### 3. Use the App

1. Enter a PR number in the top bar
2. Set the repo path (default: current directory where backend runs)
3. Click "Explore"
4. Navigate through steps with ← → keys
5. Click focus buttons or press 1-9 to drill into specific changes
6. Type questions in the Q&A panel to ask about the code

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| ← | Previous step |
| → | Next step |
| 0 | Show step overview |
| 1-9 | Jump to focus point |

## Architecture

```
web/
├── backend/
│   ├── server.py       # FastAPI backend
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── App.tsx         # Main app component
    │   ├── api.ts          # API client
    │   ├── types.ts        # TypeScript types
    │   └── components/
    │       ├── StoryPanel.tsx   # Narrative display
    │       ├── CodePanel.tsx    # Monaco editor
    │       └── QAPanel.tsx      # Q&A chat interface
    └── package.json
```

## API Endpoints

- `GET /api/health` - Health check
- `GET /api/pr/{number}/info` - Get PR metadata
- `POST /api/pr/{number}/story` - Generate story steps
- `POST /api/pr/{number}/step/{index}/focuses` - Generate progressive focuses
- `POST /api/qa` - Ask a question about the code
- `GET /api/code/{path}` - Get code section from file
- `WS /ws/qa/{number}` - WebSocket for real-time Q&A

## Development

### Backend

The backend reuses the core `pr_reorganizer` modules:
- `ai_service.py` - AI integration
- `github_client.py` - PR fetching via `gh` CLI
- `story_teller.py` - Story step models

### Frontend

Built with:
- React + TypeScript
- Vite for development
- Monaco Editor for code display
- CSS custom properties for theming
