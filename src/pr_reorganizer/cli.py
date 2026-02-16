"""CLI interface for PR Commit Reorganizer."""

import click
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich import box

from .config import Config
from .github_client import GitHubClient
from .analyzer.codebase import CodebaseAnalyzer
from .ai_service import AIService
from .models import ReorganizationPlan
from .story_teller import StoryTeller

console = Console()


@click.group()
def main():
    """PR Commit Reorganizer - AI-driven commit narrative tool."""
    pass


@main.command()
@click.argument("pr_number", type=int)
@click.option("--repo", type=click.Path(exists=True), default=None,
              help="Path to repository (default: current directory)")
@click.option("--output", type=click.Choice(["report", "rebase", "branch"]), 
              default="report", help="Output format")
@click.option("--force-refresh", is_flag=True, help="Force refresh codebase cache")
def analyze(pr_number: int, repo: str, output: str, force_refresh: bool):
    """Analyze a PR and suggest commit reorganization."""
    config = Config.load()
    
    if not config.anthropic_api_key:
        console.print("[red]Error: ANTHROPIC_API_KEY not set[/red]")
        console.print("Set it with: export ANTHROPIC_API_KEY=your-key")
        return
    
    repo_path = Path(repo) if repo else Path.cwd()
    
    try:
        with console.status("[bold blue]Fetching PR information..."):
            gh_client = GitHubClient(repo_path)
            pr_info = gh_client.get_pr(pr_number)
            pr_diff = gh_client.get_diff(pr_number)
            repo_name = gh_client.get_repo_name()
        
        console.print(f"[green]✓[/green] Loaded PR #{pr_number}: {pr_info.title}")
        console.print(f"  Files changed: {len(pr_info.files)}, Commits: {len(pr_info.commits)}")
        
        with console.status("[bold blue]Analyzing codebase..."):
            analyzer = CodebaseAnalyzer(repo_path, config.cache_dir)
            codebase_context = analyzer.analyze(repo_name, force=force_refresh)
        
        cached_status = "refreshed" if force_refresh else "loaded from cache"
        console.print(f"[green]✓[/green] Codebase analysis {cached_status}")
        
        with console.status("[bold blue]Generating reorganization plan with AI..."):
            ai_service = AIService(config)
            plan = ai_service.analyze_pr(pr_info, pr_diff, codebase_context)
        
        console.print(f"[green]✓[/green] Analysis complete\n")
        
        # Display results
        _display_plan(plan, output)
        
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Error running gh CLI: {e}[/red]")
        console.print("Make sure you have gh CLI installed and authenticated")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()


@main.command()
@click.argument("pr_number", type=int)
@click.option("--repo", type=click.Path(exists=True), default=None,
              help="Path to repository (default: current directory)")
@click.option("--force-refresh", is_flag=True, help="Force refresh codebase cache")
def story(pr_number: int, repo: str, force_refresh: bool):
    """Interactive story mode - step through PR changes."""
    config = Config.load()
    
    if not config.anthropic_api_key:
        console.print("[red]Error: ANTHROPIC_API_KEY not set[/red]")
        console.print("Set it with: export ANTHROPIC_API_KEY=your-key")
        return
    
    repo_path = Path(repo) if repo else Path.cwd()
    
    try:
        with console.status("[bold blue]Fetching PR information..."):
            gh_client = GitHubClient(repo_path)
            pr_info = gh_client.get_pr(pr_number)
            pr_diff = gh_client.get_diff(pr_number)
            repo_name = gh_client.get_repo_name()
        
        console.print(f"[green]✓[/green] Loaded PR #{pr_number}: {pr_info.title}")
        
        with console.status("[bold blue]Analyzing codebase..."):
            analyzer = CodebaseAnalyzer(repo_path, config.cache_dir)
            codebase_context = analyzer.analyze(repo_name, force=force_refresh)
        
        console.print(f"[green]✓[/green] Codebase analysis complete")
        
        with console.status("[bold blue]Generating story with AI..."):
            ai_service = AIService(config)
            steps = ai_service.generate_story_steps(pr_info, pr_diff, codebase_context)
        
        if not steps:
            console.print("[red]Error: Failed to generate story steps[/red]")
            return
        
        console.print(f"[green]✓[/green] Story generated ({len(steps)} steps)\n")
        
        # Launch interactive story
        story_teller = StoryTeller(steps, pr_number, pr_info.title)
        story_teller.run()
        
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Error running gh CLI: {e}[/red]")
        console.print("Make sure you have gh CLI installed and authenticated")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        import traceback
        traceback.print_exc()


@main.command()
@click.argument("repo_path", type=click.Path(exists=True), default=".")
@click.option("--full-refresh", is_flag=True, help="Force full refresh")
def cache(repo_path: str, full_refresh: bool):
    """Analyze and cache codebase understanding."""
    config = Config.load()
    path = Path(repo_path)
    
    try:
        with console.status("[bold blue]Analyzing codebase..."):
            gh_client = GitHubClient(path)
            repo_name = gh_client.get_repo_name()
            
            analyzer = CodebaseAnalyzer(path, config.cache_dir)
            context = analyzer.analyze(repo_name, force=full_refresh)
        
        console.print(f"[green]✓[/green] Codebase cached for {repo_name}")
        console.print(f"  Last commit: {context.last_commit[:7]}")
        console.print(f"  Patterns: {len(context.patterns)}")
        console.print(f"  Conventions: {len(context.conventions)}")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@main.command()
@click.argument("repo_path", type=click.Path(exists=True), default=".")
def cache_status(repo_path: str):
    """Show cache status for a repository."""
    config = Config.load()
    path = Path(repo_path)
    
    try:
        gh_client = GitHubClient(path)
        repo_name = gh_client.get_repo_name()
        
        analyzer = CodebaseAnalyzer(path, config.cache_dir)
        context = analyzer.load_cache(repo_name)
        
        if context:
            console.print(f"[green]Cache exists for {repo_name}[/green]")
            console.print(f"  Last analyzed: {context.last_analyzed}")
            console.print(f"  Commit: {context.last_commit[:7]}")
            console.print(f"  Patterns found: {len(context.patterns)}")
        else:
            console.print(f"[yellow]No cache found for {repo_name}[/yellow]")
            console.print("Run 'pr-reorganizer cache' to create cache")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


def _display_plan(plan: ReorganizationPlan, output_format: str):
    """Display the reorganization plan."""
    # PR Summary
    console.print(Panel(
        plan.pr_summary,
        title="PR Summary",
        border_style="blue"
    ))
    
    # Implementation Narrative
    console.print("\n")
    console.print(Panel(
        Markdown(plan.implementation_narrative),
        title="Implementation Story",
        border_style="green"
    ))
    
    # Original commits for reference
    console.print("\n[bold]Original Commits:[/bold]")
    for i, commit in enumerate(plan.original_commits, 1):
        console.print(f"  {i}. {commit.message} [dim]({commit.sha[:7]})[/dim]")
    
    # Suggested commits
    console.print("\n[bold cyan]Suggested Reorganization:[/bold cyan]\n")
    
    for suggestion in plan.suggested_commits:
        # Create a table for each commit
        table = Table(
            show_header=False,
            box=box.ROUNDED,
            border_style="cyan"
        )
        table.add_column(width=15)
        table.add_column()
        
        table.add_row("[bold]Commit", f"#{suggestion.order}")
        table.add_row("[bold]Title", suggestion.title)
        table.add_row("[bold]Files", "\n".join(f"  • {f}" for f in suggestion.files))
        table.add_row("[bold]Description", suggestion.description)
        table.add_row("[bold]Reasoning", f"[italic]{suggestion.reasoning}[/italic]")
        
        console.print(table)
        console.print()
    
    # Output format specific actions
    if output_format == "rebase":
        console.print("[yellow]Note: Rebase script generation not yet implemented[/yellow]")
        console.print("This will generate an interactive rebase script")
    elif output_format == "branch":
        console.print("[yellow]Note: Branch creation not yet implemented[/yellow]")
        console.print("This will create a new branch with reorganized commits")


if __name__ == "__main__":
    main()
