"""Data models."""

from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class FileChange(BaseModel):
    """A file change in a PR."""
    path: str
    additions: int
    deletions: int
    patch: Optional[str] = None


class Commit(BaseModel):
    """A commit in a PR."""
    sha: str
    message: str
    author: str
    date: datetime
    files: List[str]


class PRInfo(BaseModel):
    """GitHub PR information."""
    number: int
    title: str
    description: str
    base_branch: str
    head_branch: str
    commits: List[Commit]
    files: List[FileChange]
    labels: List[str] = []


class CodebaseContext(BaseModel):
    """Cached codebase understanding."""
    repo_path: str
    last_commit: str
    last_analyzed: datetime
    structure: Dict  # Directory tree
    patterns: List[str]  # Identified patterns
    conventions: List[str]  # Code conventions
    key_files: Dict[str, str]  # Important files and their summaries


class CommitSuggestion(BaseModel):
    """A suggested commit in the reorganized history."""
    order: int
    title: str
    description: str
    files: List[str]
    reasoning: str


class ReorganizationPlan(BaseModel):
    """Complete reorganization plan."""
    pr_summary: str
    implementation_narrative: str
    suggested_commits: List[CommitSuggestion]
    original_commits: List[Commit]
