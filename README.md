# PR Commit Reorganizer

An AI-driven tool that analyzes GitHub Pull Requests and reorganizes commits to tell a clear, step-by-step implementation story.

## The Problem

PRs often have messy commit history:
- "WIP", "fix typo", "actually fix it" commits
- Commits that mix multiple concerns
- No clear narrative of what's being built
- Hard for reviewers to understand the implementation flow

## The Solution

This tool uses AI (Claude) to:
1. Understand your codebase's architecture and patterns
2. Analyze what a PR is trying to accomplish
3. Suggest a reorganized commit structure that tells a story
4. Help reviewers understand the "what", "why", and "how"

## Features

- **Smart Caching**: Analyzes your codebase once, reuses understanding across PRs
- **Context-Aware**: Understands changes in context of entire codebase, not just diffs
- **Narrative-Driven**: Suggests commits that tell a logical implementation story
- **Safe**: Read-only by default - suggests changes, doesn't auto-apply them

## Installation

```bash
cd ~/projects/pr-commit-reorganizer
pip install -e .
```

## Prerequisites

1. **GitHub CLI**: Install and authenticate with `gh auth login`
2. **Anthropic API Key**: Set `ANTHROPIC_API_KEY` environment variable
   ```bash
   export ANTHROPIC_API_KEY=your-key-here
   ```

## Usage

### Interactive Story Mode (Recommended)

Step through PR changes interactively with expository explanations:

```bash
# Navigate to a git repository
cd ~/projects/my-repo

# Launch interactive story for PR #123
pr-reorganizer story 123

# Force refresh the codebase cache
pr-reorganizer story 123 --force-refresh

# Specify a different repo path
pr-reorganizer story 123 --repo /path/to/repo
```

**Story Mode Features:**
- Step-by-step walkthrough of logical changes
- Expository narrative ("First, the author changed X because...")
- Full code context (functions/classes)
- Interactive navigation (Enter/n/p/q)
- Filters out noise commits automatically
- Groups related changes together

### Analyze a PR

Get a summary report without interactive mode:

```bash
# Analyze PR #123
pr-reorganizer analyze 123

# Force refresh the codebase cache
pr-reorganizer analyze 123 --force-refresh

# Specify a different repo path
pr-reorganizer analyze 123 --repo /path/to/repo
```

### Manage Cache

```bash
# Build/update codebase cache
pr-reorganizer cache

# Check cache status
pr-reorganizer cache-status

# Force full refresh
pr-reorganizer cache --full-refresh
```

## How It Works

### 1. Codebase Analysis (Cached)
- Analyzes repository structure and patterns
- Identifies conventions and architectural decisions
- Extracts key files (README, package.json, etc.)
- Caches this understanding for reuse

### 2. PR Analysis
- Fetches PR metadata, commits, and diffs via `gh` CLI
- Combines with cached codebase understanding
- Sends to Claude for analysis

### 3. AI Reorganization
- Claude analyzes what the PR accomplishes
- Maps changes to logical implementation steps
- Suggests commit structure that tells a story
- Provides reasoning for each suggestion

### 4. Output
- Displays PR summary
- Shows implementation narrative
- Lists suggested commit reorganization
- Compares with original commits

## Output Modes

- `--output report` (default): Display analysis in terminal
- `--output rebase`: Generate interactive rebase script (not yet implemented)
- `--output branch`: Create new branch with reorganized commits (not yet implemented)

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed design decisions and tradeoffs.

```
src/pr_reorganizer/
├── cli.py              # CLI interface
├── config.py           # Configuration management
├── models.py           # Data models
├── github_client.py    # GitHub API wrapper (via gh CLI)
├── ai_service.py       # Claude API integration
└── analyzer/
    └── codebase.py     # Codebase analysis and caching
```

## Example Output

```
PR Summary
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This PR adds user authentication with JWT tokens,
including login, logout, and token refresh endpoints.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Implementation Story
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The implementation follows a layered approach...
[detailed narrative]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Suggested Reorganization:

╭─────────────────────────────────────────╮
│ Commit  #1                              │
│ Title   feat: add JWT token models      │
│ Files   • src/models/token.py           │
│         • src/models/__init__.py        │
│ ...                                      │
╰─────────────────────────────────────────╯
```

## Roadmap

### Phase 1: MVP (Current)
- [x] Basic repo structure analysis
- [x] PR diff extraction via gh CLI
- [x] AI-powered commit reorganization suggestions
- [x] Rich terminal output

### Phase 2: Smart Caching
- [ ] Semantic embeddings for code search
- [ ] Incremental cache updates
- [ ] Better freshness detection

### Phase 3: Interactive Mode
- [ ] TUI for editing suggestions
- [ ] Preview reorganized commits
- [ ] Interactive commit message editing

### Phase 4: Git Integration
- [ ] Generate interactive rebase scripts
- [ ] Create reorganized branches
- [ ] Conflict detection and resolution

## Contributing

This is an experimental tool. Feedback and contributions welcome!

## License

MIT
