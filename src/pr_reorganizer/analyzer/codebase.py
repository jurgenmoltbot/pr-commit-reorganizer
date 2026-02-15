"""Codebase analysis and caching."""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import subprocess

from ..models import CodebaseContext


class CodebaseAnalyzer:
    """Analyzes repository structure and patterns."""
    
    def __init__(self, repo_path: Path, cache_dir: Path):
        self.repo_path = repo_path
        self.cache_dir = cache_dir
        
    def get_cache_path(self, repo_name: str) -> Path:
        """Get cache directory for a specific repo."""
        safe_name = repo_name.replace("/", "_")
        return self.cache_dir / safe_name
    
    def load_cache(self, repo_name: str) -> Optional[CodebaseContext]:
        """Load cached codebase context."""
        cache_path = self.get_cache_path(repo_name)
        metadata_file = cache_path / "metadata.json"
        
        if not metadata_file.exists():
            return None
        
        with open(metadata_file) as f:
            data = json.load(f)
            return CodebaseContext(**data)
    
    def save_cache(self, repo_name: str, context: CodebaseContext):
        """Save codebase context to cache."""
        cache_path = self.get_cache_path(repo_name)
        cache_path.mkdir(parents=True, exist_ok=True)
        
        metadata_file = cache_path / "metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(context.model_dump(), f, indent=2, default=str)
    
    def analyze(self, repo_name: str, force: bool = False) -> CodebaseContext:
        """Analyze codebase and create/update cache."""
        # Check if cache exists and is fresh
        cached = self.load_cache(repo_name)
        current_commit = self._get_current_commit()
        
        if cached and not force and cached.last_commit == current_commit:
            return cached
        
        # Perform analysis
        structure = self._analyze_structure()
        patterns = self._identify_patterns(structure)
        conventions = self._identify_conventions()
        key_files = self._extract_key_files()
        
        context = CodebaseContext(
            repo_path=str(self.repo_path),
            last_commit=current_commit,
            last_analyzed=datetime.now(),
            structure=structure,
            patterns=patterns,
            conventions=conventions,
            key_files=key_files
        )
        
        self.save_cache(repo_name, context)
        return context
    
    def _get_current_commit(self) -> str:
        """Get current commit hash."""
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )
        return result.stdout.strip()
    
    def _analyze_structure(self) -> Dict:
        """Analyze directory structure."""
        structure = {
            "directories": [],
            "file_counts": {},
            "languages": {}
        }
        
        # Get directory tree (excluding common ignore patterns)
        ignore_patterns = [".git", "node_modules", "__pycache__", ".venv", "dist", "build"]
        
        for item in self.repo_path.rglob("*"):
            # Skip ignored directories
            if any(pattern in str(item) for pattern in ignore_patterns):
                continue
                
            if item.is_dir():
                rel_path = item.relative_to(self.repo_path)
                structure["directories"].append(str(rel_path))
            elif item.is_file():
                ext = item.suffix
                structure["file_counts"][ext] = structure["file_counts"].get(ext, 0) + 1
        
        return structure
    
    def _identify_patterns(self, structure: Dict) -> List[str]:
        """Identify common patterns in the codebase."""
        patterns = []
        
        dirs = set(structure["directories"])
        
        # Common patterns
        if "src" in dirs:
            patterns.append("Source code in src/ directory")
        if "tests" in dirs or "test" in dirs:
            patterns.append("Tests in dedicated directory")
        if any("__tests__" in d for d in dirs):
            patterns.append("Jest-style tests (__tests__/)")
        if "docs" in dirs:
            patterns.append("Documentation in docs/")
        if "lib" in dirs:
            patterns.append("Library code in lib/")
        
        # Language patterns
        file_counts = structure["file_counts"]
        if ".py" in file_counts and file_counts[".py"] > 5:
            patterns.append("Python project")
        if ".ts" in file_counts or ".tsx" in file_counts:
            patterns.append("TypeScript project")
        if ".js" in file_counts or ".jsx" in file_counts:
            patterns.append("JavaScript project")
        
        return patterns
    
    def _identify_conventions(self) -> List[str]:
        """Identify code conventions."""
        conventions = []
        
        # Check for common config files
        config_files = {
            ".prettierrc": "Uses Prettier for formatting",
            ".eslintrc": "Uses ESLint",
            "pyproject.toml": "Python project with pyproject.toml",
            "package.json": "Node.js project",
            "Cargo.toml": "Rust project",
            "go.mod": "Go project",
        }
        
        for filename, convention in config_files.items():
            if (self.repo_path / filename).exists():
                conventions.append(convention)
        
        return conventions
    
    def _extract_key_files(self) -> Dict[str, str]:
        """Extract content from key files."""
        key_files = {}
        
        # Files to extract
        important_files = ["README.md", "CONTRIBUTING.md", "package.json", "pyproject.toml"]
        
        for filename in important_files:
            file_path = self.repo_path / filename
            if file_path.exists():
                try:
                    content = file_path.read_text()
                    # Truncate if too long
                    if len(content) > 5000:
                        content = content[:5000] + "\n...(truncated)"
                    key_files[filename] = content
                except Exception:
                    pass
        
        return key_files
