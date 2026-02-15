# Demo Guide

This guide shows how to test the PR Commit Reorganizer with a real repository.

## Prerequisites

1. **Activate virtual environment:**
   ```bash
   cd ~/projects/pr-commit-reorganizer
   source venv/bin/activate
   ```

2. **Set Anthropic API key:**
   ```bash
   export ANTHROPIC_API_KEY=your-key-here
   ```

3. **Install and authenticate gh CLI:**
   ```bash
   brew install gh  # if not installed
   gh auth login
   ```

## Test Workflow

### 1. Pick a Repository with an Open PR

For testing, you can use any public GitHub repo you have access to. For example:
- Your own projects
- Open source projects where you have PRs

Let's say you want to analyze a PR in a local repo:

```bash
cd ~/projects/your-repo
```

### 2. Cache the Codebase (Optional but Recommended)

First, build the codebase cache:

```bash
pr-reorganizer cache
```

This will:
- Analyze the repository structure
- Identify patterns and conventions
- Extract key files (README, package.json, etc.)
- Save cache to `~/.pr-commit-reorganizer/cache/`

Check cache status:
```bash
pr-reorganizer cache-status
```

### 3. Analyze a PR

Analyze an open PR (replace 123 with actual PR number):

```bash
pr-reorganizer analyze 123
```

This will:
1. Fetch PR information from GitHub
2. Load cached codebase context (or analyze if not cached)
3. Send PR + context to Claude for analysis
4. Display reorganization suggestions

### 4. Review Output

The tool will display:

**PR Summary:** What the PR accomplishes

**Implementation Story:** A narrative explaining the implementation approach

**Suggested Commits:** Reorganized commit structure with:
- Commit order
- Title (conventional commits format)
- Files included
- Description of what/why
- Reasoning for the grouping

**Original Commits:** For comparison

## Example Output

```
✓ Loaded PR #42: Add user authentication with JWT

PR Summary
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This PR implements a complete JWT-based authentication
system with login, logout, token refresh, and middleware.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Implementation Story
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The implementation follows a layered approach, starting
with data models and database setup, then building the
authentication logic, adding API endpoints, and finally
integrating middleware for route protection...
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Suggested Reorganization:

╭────────────────────────────────────────────╮
│ Commit   #1                                │
│ Title    feat: add JWT token models        │
│ Files    • src/models/token.py             │
│          • src/models/user.py              │
│ Descrip  Adds the core data models for     │
│ tion     JWT tokens and user auth...       │
│ Reason   Foundation - must come first      │
╰────────────────────────────────────────────╯

[... more commits ...]
```

## Testing Different PRs

Try analyzing PRs of different types:

**Feature PR:**
```bash
pr-reorganizer analyze 42
```

**Bugfix PR:**
```bash
pr-reorganizer analyze 15
```

**Refactor PR:**
```bash
pr-reorganizer analyze 88
```

## Advanced Options

**Force refresh codebase cache:**
```bash
pr-reorganizer analyze 123 --force-refresh
```

**Analyze PR from different repo:**
```bash
pr-reorganizer analyze 123 --repo /path/to/other/repo
```

**Future: Generate rebase script (not yet implemented):**
```bash
pr-reorganizer analyze 123 --output rebase
```

## Troubleshooting

### "gh CLI not found"
Install with: `brew install gh` or from https://cli.github.com/

### "Error: ANTHROPIC_API_KEY not set"
Set your API key:
```bash
export ANTHROPIC_API_KEY=your-key-here
```

### "Permission denied" when accessing repo
Make sure you're authenticated with gh CLI:
```bash
gh auth status
gh auth login  # if needed
```

### Cache not updating
Force a refresh:
```bash
pr-reorganizer cache --full-refresh
```

Clear cache entirely:
```bash
rm -rf ~/.pr-commit-reorganizer/cache/
```

## What to Look For

When testing, evaluate:

1. **Does the PR summary make sense?**
   - Does it capture what the PR does?

2. **Is the implementation narrative coherent?**
   - Does it explain the step-by-step approach?

3. **Are suggested commits logical?**
   - Do they follow a sensible order?
   - Are files grouped appropriately?
   - Do commit messages follow conventional commits?

4. **Is the reasoning sound?**
   - Does each commit's reasoning make sense?
   - Are dependencies identified correctly?

5. **Performance:**
   - How long does caching take?
   - How long does PR analysis take?
   - Is it fast enough to be useful?

## Limitations (Current MVP)

- No actual git manipulation (read-only)
- No interactive editing of suggestions
- Diff truncation for very large PRs
- No conflict detection
- No merge commit handling

## Next Steps

After testing:
1. Document what works well
2. Note what needs improvement
3. Identify missing features
4. Consider UI/UX improvements
