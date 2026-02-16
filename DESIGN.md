# Design: Progressive Diff Highlighting + Interactive Q&A

**Author:** Jurgen MoltBot (Opus)  
**Date:** 2026-02-16  
**Status:** Design Proposal

## Overview

Two interconnected features to enhance PR comprehension:

1. **Progressive Diff Highlighting**: AI guides reviewer's attention through complex diffs step-by-step
2. **Interactive Q&A Mode**: Reviewer asks questions, AI highlights relevant code while answering

## Design Philosophy

**Core Principle**: Reduce cognitive load by breaking complex changes into digestible chunks with intelligent visual guidance.

**Key Insight**: Large diffs are overwhelming. Humans naturally scan for "what changed" but miss context. AI can act as a tour guide, directing attention to what matters most.

## Use Cases

### Progressive Highlighting
- **Complex refactoring**: "First, notice the function signature change. Then see how callers were updated. Finally, observe the new error handling."
- **Multi-file features**: "This change starts in the model (see line 45), flows through the service layer (api.py:123), and reaches the UI (app.js:89)."
- **Bug fixes**: "The bug was here (line 67). The fix adds validation (line 63). And here's the test case (test.py:45)."

### Q&A Mode
- "Why did they split this function?"
- "What does this new parameter do?"
- "Are there similar patterns elsewhere in the codebase?"
- "What happens if this validation fails?"

## Architecture Decisions

### Terminal vs Web UI

**Recommendation: Start with Terminal, Plan for Web**

**Terminal Pros:**
- Fits existing workflow (developers live in terminal)
- No deployment complexity
- Works over SSH
- Fast iteration
- Rich library handles highlighting well

**Terminal Cons:**
- Limited interactivity (keyboard-driven)
- Can't easily show multiple code sections simultaneously
- Harder to implement complex highlighting (e.g., animated arrows)
- Q&A requires sequential interaction

**Web UI Pros:**
- Rich interactivity (click, hover, scroll)
- Can show side-by-side views
- Better for visual annotations (arrows, boxes, colors)
- Multi-pane layouts (diff + context + chat)
- Easier for non-technical reviewers

**Web UI Cons:**
- Deployment overhead
- Breaks terminal workflow
- Need to learn web framework
- More complex to test

**Hybrid Approach:**
1. **Phase 1**: Terminal implementation for core functionality
2. **Phase 2**: Web UI for advanced features (if terminal proves limiting)

We can share the same backend (AI logic, diff parsing) between both UIs.

---

## Phase 1: Terminal Implementation

### Progressive Highlighting (Terminal)

**UX Flow:**

```
Step 2/5: Refactor authentication middleware

The PR author refactored the auth middleware to support multiple token types.

Let's walk through this change...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Focus 1: New token type enum
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

First, notice the new TokenType enum at the top. This replaces the 
previous string-based token identification.

  src/auth/middleware.py
  ┌────────────────────────────────────────┐
  │ +5  from enum import Enum              │  ← FOCUS
  │ +6                                     │  ← FOCUS
  │ +7  class TokenType(Enum):             │  ← FOCUS
  │ +8      JWT = "jwt"                    │  ← FOCUS
  │ +9      API_KEY = "api_key"            │  ← FOCUS
  │ +10     SESSION = "session"            │  ← FOCUS
  └────────────────────────────────────────┘

[Press Enter to continue...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 Focus 2: Updated validation logic
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Next, look at how the validate_token function now uses this enum...

[continues...]
```

**Data Model:**

```python
@dataclass
class DiffFocus:
    """A highlighted section within a diff."""
    order: int
    title: str  # "New token type enum"
    narrative: str  # "First, notice..."
    file_path: str
    start_line: int
    end_line: int
    highlight_lines: List[int]  # Lines to emphasize
    context_before: int = 3  # Lines of context
    context_after: int = 3

@dataclass
class ProgressiveStep:
    """Extended StoryStep with multiple focuses."""
    order: int
    title: str
    overview: str  # High-level what/why
    focuses: List[DiffFocus]  # Ordered sub-sections
    full_diff: str  # Complete diff for reference
    files: List[str]
```

**AI Prompt Strategy:**

```
You are analyzing a diff and need to guide a code reviewer through it progressively.

Break down this diff into 2-5 "focus points" that guide attention logically.

For each focus:
1. Identify the specific lines that matter most
2. Write a narrative that directs attention ("First, notice...", "Next, look at...")
3. Explain WHY this part matters before moving on

Order focus points to build understanding:
- Foundation first (data structures, interfaces)
- Then implementation (logic, algorithms)
- Finally, integration (how it connects)

Output JSON:
{
  "focuses": [
    {
      "order": 1,
      "title": "New token type enum",
      "narrative": "First, notice the new TokenType enum...",
      "file_path": "src/auth/middleware.py",
      "start_line": 5,
      "end_line": 10,
      "highlight_lines": [7, 8, 9, 10]
    }
  ]
}
```

**Implementation Approach:**

1. **Diff Parsing**: Use existing diff parsing, annotate with line numbers
2. **Focus Extraction**: AI identifies key sections + line ranges
3. **Rendering**: Rich library with color highlighting + box drawing
4. **Navigation**: Press Enter to advance through focuses within a step

**Technical Components:**

- `diff_parser.py`: Parse unified diff → structured model with line metadata
- `progressive_explainer.py`: AI generates DiffFocus list from diff
- `terminal_highlighter.py`: Render focus with Rich (colors, boxes, arrows)
- Extended `story_teller.py`: Handle sub-step navigation

---

### Interactive Q&A Mode (Terminal)

**UX Flow:**

```
Step 2/5: Refactor authentication middleware

[showing focus or full diff]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💬 Q&A Mode Active
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Type your question (or 'exit' to continue story):
> Why did they switch to an enum instead of strings?

🤖 Great question! The enum provides several benefits:

1. Type safety - IDE autocomplete and compile-time checks
2. Prevents typos - can't accidentally use "jwt_token" vs "jwt"
3. Centralized definition - see all token types in one place

Let me show you where this matters most:

  src/auth/middleware.py (line 45-52)
  ┌────────────────────────────────────────┐
  │ -45  if token_type == "jwt":           │  ← OLD: string comparison
  │ +45  if token_type == TokenType.JWT:   │  ← NEW: enum comparison
  │  46      return validate_jwt(token)    │
  │ -47  elif token_type == "api_key":     │  ← Error-prone string
  │ +47  elif token_type == TokenType.API_KEY:  ← Safe enum
  └────────────────────────────────────────┘

Notice how the old version could break with a typo in "api_key".

[Type another question or 'exit']
> exit

[returns to story navigation]
```

**Data Model:**

```python
@dataclass
class QAContext:
    """Context for Q&A session."""
    current_step: ProgressiveStep
    current_focus: Optional[DiffFocus]
    conversation_history: List[Dict[str, str]]  # [{"role": "user", "content": "..."}, ...]
    full_pr_context: str  # PR summary, all diffs
    codebase_context: CodebaseContext

@dataclass
class QAResponse:
    """Response to a user question."""
    answer: str  # Natural language response
    relevant_sections: List[CodeSection]  # Sections to highlight
    
@dataclass
class CodeSection:
    """A section of code to show."""
    file_path: str
    start_line: int
    end_line: int
    highlight_lines: List[int]  # Specific lines to emphasize
    annotation: str  # Why this is relevant
```

**AI Prompt Strategy:**

```
You are helping a code reviewer understand a Pull Request. They're currently looking at:

[current diff focus or full step]

Conversation history:
[previous Q&A]

Full PR context:
[PR summary + all diffs]

The reviewer asks: "{user_question}"

Provide:
1. A clear, concise answer
2. Specific code sections that support your answer (file, line ranges)
3. Brief annotations explaining why each section is relevant

Be conversational but precise. Reference specific lines when possible.

Output JSON:
{
  "answer": "Great question! The enum provides...",
  "relevant_sections": [
    {
      "file_path": "src/auth/middleware.py",
      "start_line": 45,
      "end_line": 52,
      "highlight_lines": [45, 47],
      "annotation": "Where the enum replaces string comparison"
    }
  ]
}
```

**Implementation Approach:**

1. **Mode Switching**: At any story step, press `?` to enter Q&A mode
2. **Context Preservation**: Maintain conversation history within a step
3. **Code Retrieval**: Given line ranges, extract + render code sections
4. **Exit**: Type `exit` or `quit` to return to story mode

**Technical Components:**

- `qa_handler.py`: Manage Q&A session state and AI interaction
- `code_retriever.py`: Extract code sections from local repo
- Extended `story_teller.py`: Handle mode switching (story ↔ Q&A)
- `context_manager.py`: Track conversation history + current position

---

## Phase 2: Web UI (Future)

### When to Build It

**Trigger Conditions:**
- Terminal UX feels cramped (need multi-pane views)
- User feedback requests visual features (annotations, diagrams)
- Success metric: 10+ active terminal users

### Web UI Architecture

**Tech Stack:**
- **Frontend**: React + TypeScript
- **Backend**: FastAPI (Python) - reuse existing AI logic
- **Communication**: WebSocket for real-time Q&A
- **Rendering**: Monaco Editor (VSCode's editor) for code display

**Layout:**

```
┌─────────────────────────────────────────────────────────┐
│  PR #123: Add authentication middleware          [1/5]  │
├──────────────────────┬──────────────────────────────────┤
│  📖 Story Panel      │  📝 Code Panel                   │
│                      │                                  │
│  Step 1: Add enum   │  src/auth/middleware.py          │
│  ─────────────────  │  ┌──────────────────────────────┐│
│  First, notice the  │  │ 5  from enum import Enum     ││
│  new TokenType enum │  │ 6                            ││
│  at the top. This   │  │ 7  class TokenType(Enum):    ││
│  replaces previous  │  │ 8      JWT = "jwt"       ← ⚡││
│  string-based...    │  │ 9      API_KEY = "api_key"   ││
│                      │  │ 10     SESSION = "session"   ││
│  [Next Focus →]      │  └──────────────────────────────┘│
│                      │                                  │
├──────────────────────┴──────────────────────────────────┤
│  💬 Ask a Question                                      │
│  ┌─────────────────────────────────────────────────────┐│
│  │ Why use an enum here?                              ││
│  └─────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

**Key Features:**
- **Synchronized highlighting**: Story panel ↔ code panel
- **Interactive annotations**: Click to expand, hover for details
- **Multi-file views**: Split panes for cross-file changes
- **Chat-style Q&A**: Persistent chat interface with code snippets
- **Keyboard shortcuts**: Same as terminal (`n`, `p`, `?`, etc.)

**API Endpoints:**

```python
# Backend API
POST /api/pr/{number}/story          # Generate story steps
POST /api/pr/{number}/progressive     # Generate progressive focuses
POST /api/qa                          # Handle Q&A (streaming)
GET  /api/code/{repo}/{file}          # Retrieve code sections
```

---

## Data Structures

### Core Models

```python
# Unified model for terminal + web

@dataclass
class PRStory:
    """Complete story for a PR."""
    pr_number: int
    pr_title: str
    pr_summary: str
    steps: List[ProgressiveStep]

@dataclass
class ProgressiveStep:
    """A logical step with progressive sub-focuses."""
    order: int
    title: str
    overview: str  # High-level description
    focuses: List[DiffFocus]  # Progressive highlights
    full_diff: str
    files: List[str]
    qa_context: QAContext  # For Q&A within this step

@dataclass
class DiffFocus:
    """A specific highlighted section."""
    order: int
    title: str
    narrative: str
    file_path: str
    start_line: int
    end_line: int
    highlight_lines: List[int]
    context_before: int = 3
    context_after: int = 3
    
@dataclass
class QAContext:
    """Maintains Q&A state."""
    conversation: List[Message]
    current_focus: Optional[DiffFocus]
    
@dataclass
class Message:
    """A Q&A message."""
    role: Literal["user", "assistant"]
    content: str
    code_refs: List[CodeSection] = field(default_factory=list)
```

---

## Implementation Phases

### Phase 1A: Progressive Highlighting (Terminal)
**Estimated: 2-3 days**

**Tasks:**
1. ✅ Design data models (`DiffFocus`, `ProgressiveStep`)
2. 🔨 Implement `diff_parser.py` - parse diffs with line metadata
3. 🔨 Implement `progressive_explainer.py` - AI generates focuses
4. 🔨 Extend `story_teller.py` - navigate focuses within steps
5. 🔨 Implement `terminal_highlighter.py` - Rich rendering
6. 🧪 Manual testing with complex PR (10+ files)

**Success Criteria:**
- Can break a complex diff into 2-5 logical focuses
- Rendering is clear and guides attention effectively
- Navigation is intuitive

---

### Phase 1B: Q&A Mode (Terminal)
**Estimated: 2-3 days**

**Tasks:**
1. ✅ Design Q&A data models (`QAContext`, `QAResponse`)
2. 🔨 Implement `qa_handler.py` - manage Q&A sessions
3. 🔨 Implement `code_retriever.py` - extract code by line range
4. 🔨 Extend `story_teller.py` - mode switching (story ↔ Q&A)
5. 🔨 Implement `context_manager.py` - track conversation history
6. 🧪 Test conversation quality (hallucination, relevance)

**Success Criteria:**
- User can ask questions at any step
- Answers reference specific code sections
- Code highlighting works correctly
- Conversation stays on topic

---

### Phase 1C: Integration & Polish
**Estimated: 1-2 days**

**Tasks:**
1. 🔨 Combine progressive + Q&A modes seamlessly
2. 🔨 Add keyboard shortcuts (`?` for help, `/` for Q&A, etc.)
3. 🔨 Error handling (network issues, API limits)
4. 🔨 Performance optimization (cache AI responses)
5. 📝 Documentation + examples
6. 🧪 End-to-end testing on real PRs

---

### Phase 2: Web UI (Future)
**Estimated: 1-2 weeks**

**Tasks:**
1. 🔨 Set up FastAPI backend (reuse terminal logic)
2. 🔨 React frontend scaffold
3. 🔨 Monaco Editor integration
4. 🔨 Story panel UI
5. 🔨 Q&A chat interface
6. 🔨 WebSocket for real-time Q&A
7. 🔨 Synchronized highlighting
8. 🔨 Deployment (Docker + simple host)

---

## Task Breakdown for Sonnet Sub-Agents

Each task should be:
- **Focused**: 1-2 files, single responsibility
- **Testable**: Clear success criteria
- **Independent**: Minimal dependencies on other tasks

### Task 1: Diff Parser with Line Metadata
**Owner:** Sonnet Agent  
**Files:** `src/pr_reorganizer/diff_parser.py`  
**Goal:** Parse unified diff format into structured model with line numbers

```python
# Input: raw unified diff string
# Output: StructuredDiff object

@dataclass
class StructuredDiff:
    file_path: str
    hunks: List[DiffHunk]

@dataclass
class DiffHunk:
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: List[DiffLine]

@dataclass
class DiffLine:
    line_number: int  # New file line number
    type: Literal["+", "-", " "]  # Added, removed, context
    content: str
```

**Test Case:** Parse a simple diff and verify line numbers are correct.

---

### Task 2: Progressive Focus AI Generator
**Owner:** Sonnet Agent  
**Files:** `src/pr_reorganizer/progressive_explainer.py`  
**Goal:** Use Claude to break diff into logical focuses

```python
def generate_focuses(
    diff: StructuredDiff, 
    context: CodebaseContext
) -> List[DiffFocus]:
    """Generate 2-5 progressive focuses for a diff."""
    # Call Claude with structured prompt
    # Parse JSON response
    # Return DiffFocus list
```

**Test Case:** Given a multi-section diff, verify AI generates sensible focuses.

---

### Task 3: Terminal Focus Renderer
**Owner:** Sonnet Agent  
**Files:** `src/pr_reorganizer/terminal_highlighter.py`  
**Goal:** Render a DiffFocus in terminal with Rich

```python
def render_focus(focus: DiffFocus, console: Console):
    """Render a focus with highlighting."""
    # Show title + narrative
    # Extract lines from focus range
    # Highlight specific lines with color
    # Use box characters for emphasis
```

**Test Case:** Manual visual check that highlighting is clear.

---

### Task 4: Q&A Handler with Claude
**Owner:** Sonnet Agent  
**Files:** `src/pr_reorganizer/qa_handler.py`  
**Goal:** Manage Q&A sessions with context

```python
class QAHandler:
    def __init__(self, context: QAContext, ai_service: AIService):
        ...
    
    def ask(self, question: str) -> QAResponse:
        """Send question, get answer + code refs."""
        # Build prompt with conversation history
        # Call Claude
        # Parse response
        # Return structured answer
```

**Test Case:** Ask 3 questions in sequence, verify context is maintained.

---

### Task 5: Code Section Retriever
**Owner:** Sonnet Agent  
**Files:** `src/pr_reorganizer/code_retriever.py`  
**Goal:** Extract code sections from local repo

```python
def get_code_section(
    repo_path: Path, 
    file_path: str, 
    start_line: int, 
    end_line: int
) -> str:
    """Extract lines from a file."""
    # Handle file not found
    # Handle line range out of bounds
    # Return code string
```

**Test Case:** Retrieve section from test file, verify line numbers.

---

### Task 6: Integrate Progressive Mode
**Owner:** Sonnet Agent  
**Files:** Extend `src/pr_reorganizer/story_teller.py`  
**Goal:** Add focus navigation to existing story mode

```python
class StoryTeller:
    def _show_step_with_focuses(self):
        """Show step with progressive focuses."""
        # Iterate through focuses
        # Render each focus
        # Wait for Enter key
        # Advance to next focus
```

**Test Case:** Run story mode with focuses, verify navigation works.

---

### Task 7: Integrate Q&A Mode
**Owner:** Sonnet Agent  
**Files:** Extend `src/pr_reorganizer/story_teller.py`  
**Goal:** Add Q&A mode toggle

```python
class StoryTeller:
    def _qa_mode(self):
        """Enter Q&A mode at current step."""
        # Show prompt
        # Accept user questions
        # Display answers + code
        # Handle 'exit' command
```

**Test Case:** Enter Q&A, ask 2 questions, exit, verify story resumes.

---

## Open Questions & Experiments

### 1. How many focuses per diff?
**Experiment:** Try 2, 3, 5, 7 focuses on the same diff. Get user feedback.
**Hypothesis:** 3-4 is sweet spot. Too few = not helpful, too many = tedious.

### 2. Should focuses be auto-advanced or manual?
**Options:**
- **Manual** (press Enter): User controls pace
- **Auto** (5s delay): Faster but less control
- **Hybrid**: Auto-advance with option to pause

**Recommendation:** Start manual, add auto as option.

### 3. How to handle Q&A context bleed?
**Problem:** Q&A within Step 2 might reference code from Step 1.
**Options:**
- Allow full PR context (may confuse AI)
- Restrict to current step only (may miss connections)
- Hybrid: current step + explicitly request broader context

**Recommendation:** Start with current step, add "search PR" command if needed.

### 4. Should we pre-generate all focuses or generate on-demand?
**Trade-offs:**
- **Pre-generate**: Faster navigation, consistent experience
- **On-demand**: Saves API calls, allows dynamic adjustment

**Recommendation:** Pre-generate in Phase 1 (simpler), optimize later if needed.

---

## Success Metrics

### Quantitative
- **Usage**: Track `story` command runs vs `analyze` command
- **Engagement**: Time spent in Q&A mode per PR
- **Completeness**: % of users who finish the full story (don't quit early)

### Qualitative
- **User Feedback**: Survey 5-10 users after using new features
- **Clarity**: Do focuses guide attention effectively?
- **Usefulness**: Does Q&A answer questions accurately?

---

## Risks & Mitigations

### Risk 1: AI generates bad focuses
**Impact:** Focuses are confusing or illogical  
**Mitigation:** Add validation layer, regenerate if focusing on trivial changes

### Risk 2: Terminal UX is too limiting
**Impact:** Users want richer interactivity  
**Mitigation:** Gather feedback early, pivot to web UI if needed

### Risk 3: Q&A context confusion
**Impact:** AI gives irrelevant answers  
**Mitigation:** Explicitly show context boundaries in UI, allow context adjustment

### Risk 4: Performance (API latency)
**Impact:** Slow response kills interactivity  
**Mitigation:** Pre-generate focuses, cache AI responses, show loading states

---

## Next Steps

### Immediate (This Week)
1. **Roger reviews this design** - approve direction or suggest changes
2. **Break tasks into GitHub issues** - one per Sonnet agent
3. **Prioritize Phase 1A** (progressive highlighting) - foundational feature

### Week 2
4. **Spawn Sonnet agents for Tasks 1-3** (diff parsing, AI generator, renderer)
5. **Manual testing** with cantonese-tutor PR

### Week 3
6. **Spawn Sonnet agents for Tasks 4-7** (Q&A mode)
7. **Integration testing**
8. **User feedback session**

### Future
9. **Evaluate web UI need** based on terminal usage
10. **Iterate based on feedback**

---

## Appendix: Example Prompts

### Progressive Explainer Prompt (Full)

```
You are analyzing a code diff to help a reviewer understand it progressively.

Codebase Context:
{codebase_context}

Diff to Analyze:
{structured_diff}

Task: Break this diff into 2-5 "focus points" that guide the reviewer's attention logically.

Rules:
1. Start with foundational changes (data structures, interfaces)
2. Then show implementation details (logic, algorithms)
3. End with integration points (how it connects to existing code)
4. Each focus should be 5-20 lines max
5. Focus on the most important parts - skip trivial changes

For each focus, provide:
- title: Short descriptor (e.g., "New enum for token types")
- narrative: Guide attention ("First, notice... This replaces...")
- file_path: Path to file
- start_line, end_line: Line range for this focus
- highlight_lines: Specific lines to emphasize (list of line numbers)

Output JSON:
{
  "focuses": [
    {
      "order": 1,
      "title": "...",
      "narrative": "...",
      "file_path": "...",
      "start_line": 5,
      "end_line": 15,
      "highlight_lines": [7, 8, 10]
    }
  ]
}
```

### Q&A Handler Prompt (Full)

```
You are helping a code reviewer understand a Pull Request.

Current Context:
Step: {step_title}
Focus: {current_focus_title}
Code visible:
{current_code_section}

Full PR Context (for reference):
{pr_summary}

Conversation History:
{conversation_history}

Reviewer's Question: "{user_question}"

Task: Answer the question clearly and reference specific code sections.

Guidelines:
1. Answer concisely (2-4 sentences)
2. Reference specific line numbers when possible
3. If question requires code from outside current focus, retrieve it
4. If question is unclear, ask for clarification
5. Stay focused on this PR - don't speculate on unrelated code

Output JSON:
{
  "answer": "Your answer here...",
  "relevant_sections": [
    {
      "file_path": "src/auth/middleware.py",
      "start_line": 45,
      "end_line": 52,
      "highlight_lines": [45, 47],
      "annotation": "Why this section is relevant"
    }
  ],
  "clarification_needed": false
}
```

---

## Conclusion

This design prioritizes **incremental progress** and **user feedback**:

1. **Start simple** (terminal, progressive highlighting)
2. **Test with real users** (get feedback early)
3. **Iterate** (add Q&A, refine UX)
4. **Consider web UI** (only if terminal proves limiting)

The modular architecture allows independent development of each component, making it suitable for parallel work by multiple Sonnet agents.

**Key Innovation**: Treating code review as **guided exploration** rather than raw diff inspection. The AI acts as a tour guide, not just an analyzer.

**Next Action for Roger**: Review this design, approve tasks, and spawn Sonnet agents to begin implementation.
