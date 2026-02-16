"""Interactive story mode for PR exploration."""

import sys
from dataclasses import dataclass
from typing import List
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.syntax import Syntax

console = Console()


@dataclass
class StoryStep:
    """A single step in the PR story."""
    order: int
    title: str
    narrative: str  # Expository description
    explanation: str  # Why this matters
    diff: str
    context: str  # Code context (functions/classes)
    files: List[str]


class StoryTeller:
    """Interactive CLI for stepping through PR story."""
    
    def __init__(self, steps: List[StoryStep], pr_number: int, pr_title: str):
        self.steps = steps
        self.pr_number = pr_number
        self.pr_title = pr_title
        self.current_step = 0
    
    def run(self):
        """Run the interactive story session."""
        console.clear()
        self._show_intro()
        
        while True:
            if self.current_step >= len(self.steps):
                self._show_outro()
                break
            
            self._show_step()
            
            # Wait for user input
            console.print("\n[dim]Press Enter for diff, 'n' for next step, 'p' for previous, 'q' to quit[/dim]")
            user_input = input().strip().lower()
            
            if user_input == 'q':
                console.print("\n[yellow]Exiting story mode[/yellow]")
                break
            elif user_input == 'n':
                self.current_step += 1
            elif user_input == 'p':
                if self.current_step > 0:
                    self.current_step -= 1
                else:
                    console.print("[yellow]Already at first step[/yellow]")
            else:  # Enter pressed - show diff
                self._show_diff()
                console.print("\n[dim]Press Enter to continue[/dim]")
                input()
    
    def _show_intro(self):
        """Show introduction."""
        intro = f"""# PR #{self.pr_number}: {self.pr_title}

This story will walk you through the changes step by step, highlighting the logical flow and important decisions.

**Total steps: {len(self.steps)}**
"""
        console.print(Panel(
            Markdown(intro),
            title="PR Story",
            border_style="blue",
            padding=(1, 2)
        ))
        console.print("\n[dim]Press Enter to start[/dim]")
        input()
        console.clear()
    
    def _show_step(self):
        """Show the current step."""
        step = self.steps[self.current_step]
        
        console.print(f"\n[bold cyan]Step {step.order}/{len(self.steps)}: {step.title}[/bold cyan]\n")
        
        # Narrative (expository)
        console.print(Panel(
            step.narrative,
            border_style="green",
            padding=(1, 2)
        ))
        
        # Explanation
        if step.explanation:
            console.print(f"\n[bold]Why this matters:[/bold]")
            console.print(f"[italic]{step.explanation}[/italic]\n")
        
        # Files affected
        if step.files:
            console.print(f"[bold]Files affected:[/bold]")
            for f in step.files:
                console.print(f"  • {f}")
    
    def _show_diff(self):
        """Show the diff for the current step."""
        step = self.steps[self.current_step]
        
        console.print("\n" + "─" * console.width)
        console.print(f"[bold]Diff for Step {step.order}[/bold]\n")
        
        # Show context first if available
        if step.context:
            console.print("[bold]Code Context:[/bold]")
            # Try to detect language from file extension
            lang = self._detect_language(step.files[0] if step.files else "")
            syntax = Syntax(step.context, lang, theme="monokai", line_numbers=True)
            console.print(syntax)
            console.print()
        
        # Show diff
        console.print("[bold]Changes:[/bold]")
        syntax = Syntax(step.diff, "diff", theme="monokai")
        console.print(syntax)
        
        console.print("─" * console.width)
    
    def _show_outro(self):
        """Show conclusion."""
        console.print("\n")
        console.print(Panel(
            f"[green]✓[/green] You've completed the story for PR #{self.pr_number}!\n\n"
            f"This PR involved {len(self.steps)} logical steps.",
            title="Story Complete",
            border_style="green"
        ))
    
    @staticmethod
    def _detect_language(filename: str) -> str:
        """Detect language from filename."""
        ext_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.go': 'go',
            '.rs': 'rust',
            '.c': 'c',
            '.cpp': 'cpp',
            '.h': 'cpp',
            '.rb': 'ruby',
            '.php': 'php',
            '.cs': 'csharp',
            '.swift': 'swift',
            '.kt': 'kotlin',
        }
        
        for ext, lang in ext_map.items():
            if filename.endswith(ext):
                return lang
        return 'text'
