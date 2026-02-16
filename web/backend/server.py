"""FastAPI backend for PR Story Explorer web UI."""

import sys
import json
from pathlib import Path
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add parent path to import pr_reorganizer modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from pr_reorganizer.config import Config
from pr_reorganizer.github_client import GitHubClient
from pr_reorganizer.analyzer.codebase import CodebaseAnalyzer
from pr_reorganizer.ai_service import AIService
from pr_reorganizer.story_teller import StoryStep


# --- Pydantic Models for API ---

class DiffFocus(BaseModel):
    """A highlighted section within a diff."""
    order: int
    title: str
    narrative: str
    file_path: str
    start_line: int
    end_line: int
    highlight_lines: List[int]
    context_before: int = 3
    context_after: int = 3


class ProgressiveStep(BaseModel):
    """Extended story step with progressive focuses."""
    order: int
    title: str
    overview: str
    narrative: str
    explanation: str
    focuses: List[DiffFocus]
    diff: str
    context: str
    files: List[str]


class PRStory(BaseModel):
    """Complete story for a PR."""
    pr_number: int
    pr_title: str
    pr_summary: str
    steps: List[ProgressiveStep]


class QARequest(BaseModel):
    """Q&A request payload."""
    question: str
    pr_number: int
    step_index: int
    focus_index: Optional[int] = None
    conversation_history: List[dict] = []


class CodeSection(BaseModel):
    """A section of code to highlight."""
    file_path: str
    start_line: int
    end_line: int
    highlight_lines: List[int]
    annotation: str


class QAResponse(BaseModel):
    """Q&A response with code references."""
    answer: str
    relevant_sections: List[CodeSection]


# --- Global State ---

config: Optional[Config] = None
ai_service: Optional[AIService] = None
story_cache: dict = {}  # Cache stories by PR number


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup."""
    global config, ai_service
    config = Config.load()
    if config.anthropic_api_key:
        ai_service = AIService(config)
    yield


# --- FastAPI App ---

app = FastAPI(
    title="PR Story Explorer",
    description="Interactive PR exploration with AI-guided walkthroughs",
    version="0.1.0",
    lifespan=lifespan
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- API Endpoints ---

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "api_key_configured": config.anthropic_api_key is not None if config else False
    }


@app.get("/api/pr/{pr_number}/info")
async def get_pr_info(pr_number: int, repo_path: str = "."):
    """Get basic PR information."""
    try:
        gh_client = GitHubClient(Path(repo_path))
        pr_info = gh_client.get_pr(pr_number)
        return {
            "number": pr_info.number,
            "title": pr_info.title,
            "description": pr_info.description,
            "base_branch": pr_info.base_branch,
            "head_branch": pr_info.head_branch,
            "files": [{"path": f.path, "additions": f.additions, "deletions": f.deletions} 
                      for f in pr_info.files],
            "commits": [{"sha": c.sha, "message": c.message} for c in pr_info.commits]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/pr/{pr_number}/story")
async def generate_story(pr_number: int, repo_path: str = ".", force_refresh: bool = False):
    """Generate story steps for a PR."""
    if not ai_service:
        raise HTTPException(status_code=500, detail="AI service not configured. Set ANTHROPIC_API_KEY.")
    
    # Check cache
    cache_key = f"{repo_path}:{pr_number}"
    if not force_refresh and cache_key in story_cache:
        return story_cache[cache_key]
    
    try:
        path = Path(repo_path)
        gh_client = GitHubClient(path)
        pr_info = gh_client.get_pr(pr_number)
        pr_diff = gh_client.get_diff(pr_number)
        repo_name = gh_client.get_repo_name()
        
        analyzer = CodebaseAnalyzer(path, config.cache_dir)
        codebase_context = analyzer.analyze(repo_name, force=force_refresh)
        
        # Generate story steps using existing method
        steps = ai_service.generate_story_steps(pr_info, pr_diff, codebase_context)
        
        # Convert to progressive steps (with focuses to be generated separately)
        progressive_steps = []
        for step in steps:
            progressive_steps.append(ProgressiveStep(
                order=step.order,
                title=step.title,
                overview=step.narrative[:200] + "..." if len(step.narrative) > 200 else step.narrative,
                narrative=step.narrative,
                explanation=step.explanation,
                focuses=[],  # Will be populated by /progressive endpoint
                diff=step.diff,
                context=step.context,
                files=step.files
            ))
        
        result = PRStory(
            pr_number=pr_number,
            pr_title=pr_info.title,
            pr_summary=pr_info.description or "No description provided.",
            steps=progressive_steps
        )
        
        # Cache result
        story_cache[cache_key] = result.model_dump()
        
        return result.model_dump()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/pr/{pr_number}/step/{step_index}/focuses")
async def generate_focuses(pr_number: int, step_index: int, repo_path: str = "."):
    """Generate progressive focuses for a specific step."""
    if not ai_service:
        raise HTTPException(status_code=500, detail="AI service not configured.")
    
    cache_key = f"{repo_path}:{pr_number}"
    if cache_key not in story_cache:
        raise HTTPException(status_code=404, detail="Story not found. Generate story first.")
    
    story = story_cache[cache_key]
    if step_index >= len(story["steps"]):
        raise HTTPException(status_code=404, detail=f"Step {step_index} not found.")
    
    step = story["steps"][step_index]
    
    # If focuses already generated, return cached
    if step.get("focuses"):
        return {"focuses": step["focuses"]}
    
    try:
        # Generate focuses using AI
        prompt = f"""You are analyzing a code diff to help a reviewer understand it progressively.

Diff to Analyze:
{step['diff']}

Task: Break this diff into 2-5 "focus points" that guide the reviewer's attention logically.

Rules:
1. Start with foundational changes (data structures, interfaces)
2. Then show implementation details (logic, algorithms)  
3. Each focus should be 5-20 lines max
4. Focus on the most important parts - skip trivial changes
5. Use expository language ("First, notice...", "Next, look at...")

Output JSON only:
{{
  "focuses": [
    {{
      "order": 1,
      "title": "Short title",
      "narrative": "First, notice... This change...",
      "file_path": "path/to/file.py",
      "start_line": 5,
      "end_line": 15,
      "highlight_lines": [7, 8, 10]
    }}
  ]
}}"""
        
        response = ai_service.client.messages.create(
            model=config.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = response.content[0].text
        
        # Parse JSON from response
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(response_text[start:end])
            focuses = data.get("focuses", [])
        else:
            focuses = []
        
        # Update cache
        story["steps"][step_index]["focuses"] = focuses
        
        return {"focuses": focuses}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/qa", response_model=QAResponse)
async def handle_qa(request: QARequest, repo_path: str = "."):
    """Handle Q&A request about a PR step."""
    if not ai_service:
        raise HTTPException(status_code=500, detail="AI service not configured.")
    
    cache_key = f"{repo_path}:{request.pr_number}"
    if cache_key not in story_cache:
        raise HTTPException(status_code=404, detail="Story not found. Generate story first.")
    
    story = story_cache[cache_key]
    if request.step_index >= len(story["steps"]):
        raise HTTPException(status_code=404, detail=f"Step {request.step_index} not found.")
    
    step = story["steps"][request.step_index]
    
    # Build context for Q&A
    focus_context = ""
    if request.focus_index is not None and step.get("focuses"):
        if request.focus_index < len(step["focuses"]):
            focus = step["focuses"][request.focus_index]
            focus_context = f"\nCurrently focused on: {focus['title']}\n{focus['narrative']}"
    
    conversation_str = ""
    for msg in request.conversation_history[-5:]:  # Last 5 messages
        role = "Reviewer" if msg.get("role") == "user" else "Assistant"
        conversation_str += f"{role}: {msg.get('content', '')}\n"
    
    prompt = f"""You are helping a code reviewer understand a Pull Request.

Current Step: {step['title']}
{step['narrative']}
{focus_context}

Diff:
{step['diff']}

Previous Conversation:
{conversation_str}

Reviewer's Question: "{request.question}"

Task: Answer clearly and reference specific code sections.

Guidelines:
1. Answer concisely (2-4 sentences)
2. Reference specific line numbers when possible
3. If question is unclear, ask for clarification

Output JSON only:
{{
  "answer": "Your answer here...",
  "relevant_sections": [
    {{
      "file_path": "src/file.py",
      "start_line": 45,
      "end_line": 52,
      "highlight_lines": [45, 47],
      "annotation": "Why this section is relevant"
    }}
  ]
}}"""
    
    try:
        response = ai_service.client.messages.create(
            model=config.model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )
        
        response_text = response.content[0].text
        
        # Parse JSON
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(response_text[start:end])
            return QAResponse(
                answer=data.get("answer", "I couldn't generate a response."),
                relevant_sections=[CodeSection(**s) for s in data.get("relevant_sections", [])]
            )
        else:
            return QAResponse(answer=response_text, relevant_sections=[])
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/code/{file_path:path}")
async def get_code_section(file_path: str, start_line: int = 1, end_line: int = -1, repo_path: str = "."):
    """Get code section from a file."""
    try:
        full_path = Path(repo_path) / file_path
        if not full_path.exists():
            raise HTTPException(status_code=404, detail=f"File not found: {file_path}")
        
        with open(full_path, "r") as f:
            lines = f.readlines()
        
        if end_line == -1:
            end_line = len(lines)
        
        start_idx = max(0, start_line - 1)
        end_idx = min(len(lines), end_line)
        
        return {
            "file_path": file_path,
            "start_line": start_line,
            "end_line": end_line,
            "total_lines": len(lines),
            "content": "".join(lines[start_idx:end_idx])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- WebSocket for Real-time Q&A ---

@app.websocket("/ws/qa/{pr_number}")
async def websocket_qa(websocket: WebSocket, pr_number: int):
    """WebSocket endpoint for real-time Q&A."""
    await websocket.accept()
    
    conversation_history = []
    
    try:
        while True:
            data = await websocket.receive_json()
            
            if data.get("type") == "question":
                question = data.get("question", "")
                step_index = data.get("step_index", 0)
                focus_index = data.get("focus_index")
                
                # Use existing Q&A endpoint logic
                request = QARequest(
                    question=question,
                    pr_number=pr_number,
                    step_index=step_index,
                    focus_index=focus_index,
                    conversation_history=conversation_history
                )
                
                try:
                    response = await handle_qa(request)
                    
                    # Update conversation history
                    conversation_history.append({"role": "user", "content": question})
                    conversation_history.append({"role": "assistant", "content": response.answer})
                    
                    await websocket.send_json({
                        "type": "answer",
                        "answer": response.answer,
                        "relevant_sections": [s.model_dump() for s in response.relevant_sections]
                    })
                    
                except HTTPException as e:
                    await websocket.send_json({
                        "type": "error",
                        "message": e.detail
                    })
                    
            elif data.get("type") == "clear_history":
                conversation_history = []
                await websocket.send_json({"type": "history_cleared"})
                
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
