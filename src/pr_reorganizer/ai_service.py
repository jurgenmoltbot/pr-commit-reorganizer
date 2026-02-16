"""AI service for analysis and suggestions using Claude."""

import anthropic
from typing import List
import json

from .models import PRInfo, CodebaseContext, ReorganizationPlan, CommitSuggestion, Commit
from .config import Config
from .story_teller import StoryStep


class AIService:
    """Handles AI-powered analysis using Claude."""
    
    def __init__(self, config: Config):
        self.config = config
        self.client = anthropic.Anthropic(api_key=config.anthropic_api_key)
    
    def analyze_pr(
        self, 
        pr_info: PRInfo, 
        pr_diff: str,
        codebase_context: CodebaseContext
    ) -> ReorganizationPlan:
        """Analyze PR and generate reorganization plan."""
        
        # Build context for Claude
        context_summary = self._build_context_summary(codebase_context)
        pr_summary = self._build_pr_summary(pr_info, pr_diff)
        
        prompt = self._build_analysis_prompt(context_summary, pr_summary, pr_info)
        
        # Call Claude
        response = self.client.messages.create(
            model=self.config.model,
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        # Parse response
        response_text = response.content[0].text
        
        # Extract JSON from response
        plan_data = self._parse_response(response_text)
        
        # Build ReorganizationPlan
        suggested_commits = [
            CommitSuggestion(**commit_data) 
            for commit_data in plan_data["suggested_commits"]
        ]
        
        return ReorganizationPlan(
            pr_summary=plan_data["pr_summary"],
            implementation_narrative=plan_data["implementation_narrative"],
            suggested_commits=suggested_commits,
            original_commits=pr_info.commits
        )
    
    def _build_context_summary(self, context: CodebaseContext) -> str:
        """Build a concise summary of codebase context."""
        summary_parts = [
            "# Codebase Context\n",
            f"Repository: {context.repo_path}\n",
            f"\n## Structure Patterns:",
        ]
        
        for pattern in context.patterns:
            summary_parts.append(f"- {pattern}")
        
        summary_parts.append("\n## Conventions:")
        for convention in context.conventions:
            summary_parts.append(f"- {convention}")
        
        if context.key_files:
            summary_parts.append("\n## Key Files:")
            for filename, content in context.key_files.items():
                # Truncate content
                truncated = content[:500] + "..." if len(content) > 500 else content
                summary_parts.append(f"\n### {filename}\n```\n{truncated}\n```")
        
        return "\n".join(summary_parts)
    
    def _build_pr_summary(self, pr_info: PRInfo, pr_diff: str) -> str:
        """Build PR summary for analysis."""
        # Truncate diff if too long
        max_diff_len = 8000
        if len(pr_diff) > max_diff_len:
            pr_diff = pr_diff[:max_diff_len] + "\n\n... (diff truncated)"
        
        summary = [
            f"# PR #{pr_info.number}: {pr_info.title}\n",
            f"**Base:** {pr_info.base_branch} → **Head:** {pr_info.head_branch}\n",
            f"**Labels:** {', '.join(pr_info.labels) if pr_info.labels else 'None'}\n",
            f"\n## Description\n{pr_info.description}\n",
            f"\n## Files Changed ({len(pr_info.files)})",
        ]
        
        for file in pr_info.files:
            summary.append(f"- {file.path} (+{file.additions}/-{file.deletions})")
        
        summary.append(f"\n## Current Commits ({len(pr_info.commits)})")
        for i, commit in enumerate(pr_info.commits, 1):
            summary.append(f"{i}. {commit.message} ({commit.sha[:7]})")
        
        summary.append(f"\n## Diff\n```diff\n{pr_diff}\n```")
        
        return "\n".join(summary)
    
    def _build_analysis_prompt(
        self, 
        context_summary: str, 
        pr_summary: str,
        pr_info: PRInfo
    ) -> str:
        """Build the analysis prompt for Claude."""
        return f"""You are an expert code reviewer analyzing a GitHub Pull Request to suggest a better commit organization that tells a clear story.

{context_summary}

{pr_summary}

Your task is to:
1. Understand what this PR is trying to accomplish
2. Analyze the changes in the context of the codebase
3. Suggest a reorganization of commits that tells a step-by-step story

The goal is to help reviewers understand:
- WHAT is being implemented
- WHY each change is needed
- HOW it fits together

Suggest commits that are:
- Logically ordered (foundation first, then build on it)
- Focused (each commit does one thing)
- Buildable (if possible, each commit should leave code in working state)
- Well-explained (clear titles and descriptions)

Output your analysis as JSON in this exact format:

```json
{{
  "pr_summary": "One paragraph explaining what this PR accomplishes",
  "implementation_narrative": "Multi-paragraph explanation of the step-by-step implementation story",
  "suggested_commits": [
    {{
      "order": 1,
      "title": "Short commit title (conventional commits format)",
      "description": "Detailed explanation of what this commit does and why",
      "files": ["list", "of", "files.py"],
      "reasoning": "Why this should be its own commit and why it comes at this point"
    }}
  ]
}}
```

Be specific about which files belong in which commits. Use conventional commits format (feat:, fix:, refactor:, docs:, test:, etc.).
"""
    
    def _parse_response(self, response_text: str) -> dict:
        """Parse Claude's response to extract JSON."""
        # Find JSON block in response
        start = response_text.find("```json")
        if start != -1:
            start = response_text.find("\n", start) + 1
            end = response_text.find("```", start)
            json_str = response_text[start:end].strip()
        else:
            # Try to parse entire response as JSON
            json_str = response_text.strip()
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            # Fallback: create minimal valid response
            return {
                "pr_summary": "Failed to parse AI response",
                "implementation_narrative": response_text,
                "suggested_commits": []
            }
    
    def generate_story_steps(
        self, 
        pr_info: PRInfo, 
        pr_diff: str,
        codebase_context: CodebaseContext
    ) -> List[StoryStep]:
        """Generate story steps for interactive exploration."""
        
        context_summary = self._build_context_summary(codebase_context)
        pr_summary = self._build_pr_summary(pr_info, pr_diff)
        
        prompt = f"""You are an expert code reviewer helping someone understand a Pull Request step-by-step.

{context_summary}

{pr_summary}

Your task is to break down this PR into a logical story that helps someone understand:
1. WHAT the PR is trying to accomplish
2. WHY each change was made
3. HOW the changes fit together

Create story steps that:
- Group related changes together logically
- Skip noise commits (typos, debug statements, minor formatting)
- Show entire functions/classes when possible (up to ~200 lines per step)
- Explain in an expository, narrative style ("First, the author changed X because...")
- Progress from foundation to implementation

For each step, extract relevant code context (the full function/class being modified) from the diff.

Output as JSON in this format:

```json
{{
  "steps": [
    {{
      "order": 1,
      "title": "Short descriptive title",
      "narrative": "First, the PR author [action] because [reason]. This change...",
      "explanation": "Why this matters for the overall goal",
      "files": ["file1.py", "file2.js"],
      "diff": "The actual unified diff for these changes",
      "context": "Full function/class code showing the context (if available, up to 200 lines)"
    }}
  ]
}}
```

Make the narrative conversational and expository, like you're explaining it to a colleague.
"""
        
        response = self.client.messages.create(
            model=self.config.model,
            max_tokens=8192,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        response_text = response.content[0].text
        data = self._parse_response(response_text)
        
        if "steps" not in data:
            return []
        
        steps = []
        for step_data in data["steps"]:
            steps.append(StoryStep(
                order=step_data["order"],
                title=step_data["title"],
                narrative=step_data["narrative"],
                explanation=step_data.get("explanation", ""),
                diff=step_data.get("diff", ""),
                context=step_data.get("context", ""),
                files=step_data.get("files", [])
            ))
        
        return steps
