# PR Commit Reorganizer - Architecture Design

## Overview
An AI-driven tool that analyzes GitHub PRs and reorganizes commits to tell a clear, step-by-step story of what's being implemented, with full codebase context understanding.

## Core Components

### 1. Codebase Analyzer (Cached Layer)
**Purpose:** Build and maintain a semantic understanding of the repository

**Approach: Hierarchical Structured Summaries + Embeddings**

Why not pure embeddings?
- Embeddings alone lack structure for understanding relationships
- Need explicit architecture patterns, conventions, and module relationships
- Structured summaries are more interpretable and debuggable

**Implementation:**
```
cache/
  <repo-owner-name>/
    metadata.json          # Last analyzed commit, repo stats
    structure.json         # Directory tree, module map
    architecture.json      # High-level patterns, conventions
    embeddings/           # Vector embeddings for semantic search
      files.index         # FAISS/chroma index
      chunks.jsonl        # Text chunks with metadata
```

**What to capture:**
- **Structure**: Directory layout, module organization, file dependencies
- **Patterns**: Common patterns (e.g., "models in models/, tests in __tests__/")
- **Conventions**: Naming conventions, code style, architectural decisions
- **Key Files**: README, CONTRIBUTING, package.json, etc.
- **Embeddings**: Chunked code with semantic vectors for similarity search

**Cache Freshness Strategy:**
- Store last analyzed commit hash
- On PR analysis, check if main branch has advanced significantly (>N commits or >X days)
- Incremental update: Only re-analyze changed files/modules
- Full refresh: If structure changes detected (new top-level dirs, major refactor)

### 2. PR Analyzer (Per-PR Layer)
**Purpose:** Understand what the PR accomplishes in context

**Inputs:**
- PR metadata (title, description, labels)
- Changed files and diffs
- Commit history
- Codebase context (from cache)

**Analysis Steps:**
1. **Intent Extraction**
   - Parse PR title/description for goal
   - Identify type (feature, bugfix, refactor, etc.)
   
2. **Change Mapping**
   - For each changed file:
     - Retrieve codebase context (what this file does)
     - Analyze diff in semantic context
     - Identify dependencies on other changes
   
3. **Commit Analysis**
   - Parse existing commits
   - Map changes to commits
   - Identify logical groupings
   - Detect "messy" commits (too large, mixed concerns)

4. **Dependency Graph**
   - Build graph of change dependencies
   - "File A needs change B to work"
   - Enables logical ordering

### 3. Commit Reorganizer (Output Layer)
**Purpose:** Generate narrative-driven commit structure

**Strategy: Story-Driven Commits**

Each commit should answer:
- **What** is being added/changed?
- **Why** is this needed?
- **How** does it fit into the bigger picture?

**Reorganization Process:**
1. **Identify Logical Steps**
   - Foundation changes (types, interfaces, dependencies)
   - Core implementation
   - Integration points
   - Tests and documentation
   - Polish and cleanup

2. **Commit Grouping**
   - Group related changes by semantic purpose
   - Ensure each commit is "buildable" (if possible)
   - Order by dependency graph

3. **Generate Commit Messages**
   - Conventional Commits format
   - Rich descriptions explaining the "why"
   - Reference codebase context

4. **Output Options**
   - Interactive rebase script
   - New branch with reorganized commits
   - Documentation/report only (no actual git changes)

## Technical Stack

### Language & Framework
- **Python 3.11+** - Rich ecosystem for AI/ML, git, GitHub API
- **Click** - CLI framework
- **Rich** - Beautiful terminal output

### Key Libraries
- **GitPython** - Git operations
- **PyGithub** or **gh CLI** - GitHub API (prefer gh CLI for auth)
- **sentence-transformers** - Generate embeddings
- **chromadb** or **faiss-cpu** - Vector store (start with chromadb - simpler)
- **anthropic** - Claude API for analysis (via OpenClaw if available)
- **tree-sitter** - Code parsing (optional, for better structure)

### Storage
- **Local filesystem** - Cache in `~/.pr-commit-reorganizer/cache/`
- **SQLite** - Metadata and relationships (if needed)
- **JSON/JSONL** - Structured data, easy to debug

## Data Flow

```
┌─────────────────┐
│   GitHub PR     │
│  (gh pr view)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Load Codebase  │ ◄────── Cache exists?
│     Context     │         Yes: Load / No: Analyze
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Analyze PR    │ ─────► Extract intent
│                 │ ─────► Map changes to context
│                 │ ─────► Build dependency graph
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  AI Processing  │ ─────► Generate narrative
│   (Claude)      │ ─────► Suggest commit structure
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Present      │ ─────► Show proposed structure
│    to User      │ ─────► Interactive editing
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Apply Changes  │ ─────► Generate rebase script
│  (optional)     │ ─────► Create new branch
└─────────────────┘
```

## CLI Interface

```bash
# Initialize/update cache for a repo
pr-reorganizer cache <repo-path> [--full-refresh]

# Analyze a PR (by number or URL)
pr-reorganizer analyze <pr-number> [--repo <repo-path>]

# Interactive mode
pr-reorganizer analyze <pr-number> --interactive

# Generate output
pr-reorganizer analyze <pr-number> --output report       # Just show analysis
pr-reorganizer analyze <pr-number> --output rebase       # Generate rebase script
pr-reorganizer analyze <pr-number> --output branch       # Create new branch

# Cache management
pr-reorganizer cache-status <repo-path>
pr-reorganizer cache-clear <repo-path>
```

## AI Integration Strategy

### Claude API Usage
- **Codebase Analysis**: Summarize architecture, extract patterns (one-time per cache)
- **PR Understanding**: Extract intent, map changes to context
- **Commit Narrative**: Generate commit messages and explanations

### Prompt Engineering
- Use structured prompts with clear sections
- Provide relevant codebase context (not entire repo)
- Use XML tags for structured input/output
- Chain of thought for complex reasoning

### Token Optimization
- Don't send entire codebase - use embeddings to retrieve relevant context
- Summarize unchanged files
- Focus on changed code + immediate dependencies

## Automation vs Human Approval

### Fully Automated
- Codebase analysis and caching
- PR metadata extraction
- Change mapping and dependency detection
- Embedding generation

### AI-Suggested, Human-Approved
- Commit reorganization structure
- Commit message generation
- Logical groupings

### Requires Human Action
- Actually applying the rebase
- Resolving conflicts (if any)
- Final review before push

**Philosophy:** Tool suggests, human decides. Never auto-push to GitHub.

## Phased Implementation

### Phase 1: MVP (Proof of Concept)
- [ ] Basic repo structure analysis (file tree, README parsing)
- [ ] PR diff extraction via gh CLI
- [ ] Simple AI prompt to suggest commit reorganization
- [ ] Output as text report

### Phase 2: Smart Caching
- [ ] Embeddings for semantic code search
- [ ] Persistent cache with freshness checks
- [ ] Incremental cache updates

### Phase 3: Interactive Mode
- [ ] Rich TUI for viewing suggestions
- [ ] Edit commit structure before applying
- [ ] Preview changes

### Phase 4: Git Integration
- [ ] Generate interactive rebase scripts
- [ ] Create reorganized branch
- [ ] Handle conflicts gracefully

## Key Decisions & Tradeoffs

### 1. Structured Summaries + Embeddings (not just embeddings)
**Why:** Embeddings alone lack explicit structure. We need both:
- Embeddings for semantic similarity ("find related code")
- Structured data for relationships and patterns

### 2. Local CLI tool (not web service)
**Why:** 
- Simpler auth (use existing gh CLI)
- No server to maintain
- Works offline once cached
- Privacy: code stays local

**Tradeoff:** Harder to share across team

### 3. Read-only by default (suggest, don't auto-apply)
**Why:** Git history rewriting is dangerous. Tool should suggest, human applies.

### 4. Python (not Node/Rust)
**Why:** Best ecosystem for AI/ML, embeddings, vector stores
**Tradeoff:** Slightly slower, but not bottleneck

### 5. Start simple, add complexity as needed
**Why:** Easier to build wrong thing slowly than right thing quickly
- Start: Basic text analysis + AI
- Add later: Embeddings, tree-sitter, dependency graphs

## Success Metrics

- Can it understand what a PR does? (qualitative)
- Do suggested commit structures make sense? (human eval)
- Is caching fast enough? (<5s to load cached repo)
- Is analysis fast enough? (<30s for typical PR)
- Would you actually use this? (the real test)

## Next Steps
1. Build Phase 1 MVP
2. Test on real PRs from various repos
3. Iterate based on what works/doesn't
4. Add sophistication where it matters

## Open Questions
- How to handle merge commits?
- What about PRs that touch generated code?
- How to explain dependencies in commits?
- Should we suggest squashing some commits entirely?
