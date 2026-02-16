"""Configuration management."""

from pathlib import Path
from pydantic import BaseModel
import os


class Config(BaseModel):
    """Global configuration."""
    
    cache_dir: Path = Path.home() / ".pr-commit-reorganizer" / "cache"
    anthropic_api_key: str = ""
    model: str = "claude-sonnet-4-20250514"
    
    def __init__(self, **data):
        super().__init__(**data)
        # Try to get API key from environment
        if not self.anthropic_api_key:
            self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY", "")
        
        # Ensure cache directory exists
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def load(cls) -> "Config":
        """Load configuration."""
        # For now, just use defaults + env vars
        # TODO: Add config file support
        return cls()
