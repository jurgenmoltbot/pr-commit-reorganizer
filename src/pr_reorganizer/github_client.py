"""GitHub integration via gh CLI."""

import json
import subprocess
from typing import Optional
from pathlib import Path
from .models import PRInfo, Commit, FileChange
from datetime import datetime


class GitHubClient:
    """Wrapper around gh CLI for GitHub operations."""
    
    def __init__(self, repo_path: Optional[Path] = None):
        self.repo_path = repo_path or Path.cwd()
        
    def get_pr(self, pr_number: int) -> PRInfo:
        """Fetch PR information using gh CLI."""
        # Get PR metadata
        result = subprocess.run(
            ["gh", "pr", "view", str(pr_number), "--json", 
             "number,title,body,baseRefName,headRefName,labels,commits,files"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        
        data = json.loads(result.stdout)
        
        # Parse commits
        commits = []
        for c in data.get("commits", []):
            commits.append(Commit(
                sha=c["oid"],
                message=c["messageHeadline"],
                author=c["authors"][0]["login"] if c.get("authors") else "unknown",
                date=datetime.fromisoformat(c["committedDate"].replace("Z", "+00:00")),
                files=[]  # Will be populated if needed
            ))
        
        # Parse file changes
        files = []
        for f in data.get("files", []):
            files.append(FileChange(
                path=f["path"],
                additions=f["additions"],
                deletions=f["deletions"],
                patch=None  # Don't include full patch in initial load
            ))
        
        # Extract labels
        labels = [label["name"] for label in data.get("labels", [])]
        
        return PRInfo(
            number=data["number"],
            title=data["title"],
            description=data.get("body", ""),
            base_branch=data["baseRefName"],
            head_branch=data["headRefName"],
            commits=commits,
            files=files,
            labels=labels
        )
    
    def get_diff(self, pr_number: int) -> str:
        """Get the full diff for a PR."""
        result = subprocess.run(
            ["gh", "pr", "diff", str(pr_number)],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout
    
    def get_repo_name(self) -> str:
        """Get repository name (owner/repo)."""
        result = subprocess.run(
            ["gh", "repo", "view", "--json", "nameWithOwner"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        data = json.loads(result.stdout)
        return data["nameWithOwner"]
