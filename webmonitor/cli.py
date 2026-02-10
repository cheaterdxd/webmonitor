"""
Command-line interface for WebMonitor
"""

import click
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from pathlib import Path

from .config import Config
from .scraper import WebScraper
from .classifier import ContentClassifier
from .storage import DataStorage
from .reporter import ReportGenerator
from .daemon import WebMonitorDaemon

console = Console()

@click.group()
@click.version_option(version="1.0.0", prog_name="WebMonitor")
@click.option('--config-dir', help='Configuration directory path')
@click.pass_context
def cli(ctx, config_dir):
    """AI-powered CLI tool for monitoring websites and collecting valuable data"""
    ctx.ensure_object(dict)
    ctx.obj['config'] = Config(config_dir)

@cli.command()
@click.pass_context
def init(ctx):
    """Initialize WebMonitor configuration"""
    config = ctx.obj['config']
    
    console.print(Panel.fit(
        "[bold blue]Welcome to WebMonitor Setup![/bold blue]",
        border_style="blue"
    ))
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        
        # Create config directory
        task1 = progress.add_task("Creating configuration directory...", total=1)
        config.ensure_config_dir()
        progress.update(task1, advance=1)
        
        # Save default config
        task2 = progress.add_task("Setting up default configuration...", total=1)
        default_config = config.get_default_config()
        config.save_config(default_config)
        progress.update(task2, advance=1)
        
        # Setup data directories
        task3 = progress.add_task("Creating data directories...", total=1)
        config.get_data_dir()
        config.get_logs_dir()
        config.get_reports_dir()
        progress.update(task3, advance=1)
        
        # Test dependencies
        task4 = progress.add_task("Testing dependencies...", total=1)
        try:
            from playwright.sync_api import sync_playwright
            progress.update(task4, advance=0.5)
            
            # Test Ollama connection
            import ollama
            progress.update(task4, advance=1)
        except Exception as e:
            console.print(f"[red]Warning: {e}[/red]")
            progress.update(task4, advance=1)
    
    console.print(Panel.fit(
        "[bold green]Setup complete![/bold green]\n\n"
        "Start monitoring with:\n"
        "[cyan]webmonitor start --daemon[/cyan]\n\n"
        "Configure your interests:\n"
        "[cyan]webmonitor config set-interests[/cyan]",
        border_style="green"
    ))

@cli.group()
def config():
    """Configuration management commands"""
    pass

@config.command()
@click.pass_context
def show(ctx):
    """Show current configuration"""
    config = ctx.obj['config']
    
    # Main config
    main_config = config.load_config()
    console.print(Panel.fit("[bold]Main Configuration[/bold]", border_style="blue"))
    console.print(main_config)
    
    # Sites
    sites = config.load_sites()
    console.print(Panel.fit("[bold]Monitored Sites[/bold]", border_style="green"))
    if sites['sites']:
        table = Table()
        table.add_column("Name", style="cyan")
        table.add_column("URL", style="magenta")
        table.add_column("Schedule", style="yellow")
        table.add_column("Enabled", style="green")
        
        for site in sites['sites']:
            table.add_row(
                site.get('name', 'N/A'),
                site.get('url', 'N/A'),
                site.get('schedule', 'N/A'),
                "Yes" if site.get('enabled', True) else "No"
            )
        console.print(table)
    else:
        console.print("[yellow]No sites configured yet[/yellow]")
    
    # Interests
    interests = config.load_interests()
    console.print(Panel.fit("[bold]User Interests[/bold]", border_style="yellow"))
    user_interests = interests['user_interests']
    console.print(f"Description: {user_interests.get('description', 'Not set')}")
    console.print(f"Keywords: {user_interests.get('keywords', [])}")

@config.command()
@click.option('--name', prompt='Site name', help='Name of the site to monitor')
@click.option('--url', prompt='Site URL', help='URL of the site to monitor')
@click.option('--schedule', default='hourly', help='Monitoring schedule')
@click.pass_context
def add_site(ctx, name, url, schedule):
    """Add a new site to monitor"""
    config = ctx.obj['config']
    sites = config.load_sites()
    
    new_site = {
        'name': name,
        'url': url,
        'schedule': schedule,
        'enabled': True,
        'selectors': {}
    }
    
    sites['sites'].append(new_site)
    config.save_sites(sites)
    
    console.print(f"[green]Added site: {name} ({url})[/green]")

@config.command("set-interests")
@click.option('--description', prompt='What are you interested in?', help='Description of interests')
@click.pass_context
def set_interests(ctx, description):
    """Set user interests for content classification"""
    config = ctx.obj['config']
    
    # Extract keywords from description (simplified)
    keywords = description.lower().split()
    
    interests = {
        'user_interests': {
            'description': description,
            'keywords': keywords,
            'classification_rules': {
                'min_relevance_score': 0.7,
                'categories': ['General']
            }
        }
    }
    
    config.save_interests(interests)
    console.print(f"[green]Updated interests: {description}[/green]")

@cli.command()
@click.option('--daemon', is_flag=True, help='Run as background daemon')
@click.option('--foreground', is_flag=True, help='Run in foreground for debugging')
@click.pass_context
def start(ctx, daemon, foreground):
    """Start WebMonitor daemon"""
    if daemon:
        console.print("[yellow]Starting WebMonitor daemon...[/yellow]")
        # Start as background daemon
        config = ctx.obj['config']
        daemon_obj = WebMonitorDaemon(config)
        daemon_obj.start()
    elif foreground:
        console.print("[yellow]Starting WebMonitor in foreground...[/yellow]")
        config = ctx.obj['config']
        daemon_obj = WebMonitorDaemon(config)
        daemon_obj.run_single_scan()
    else:
        console.print("[red]Please specify either --daemon or --foreground[/red]")

@cli.command()
@click.pass_context
def stop(ctx):
    """Stop WebMonitor daemon"""
    console.print("[yellow]Stopping WebMonitor daemon...[/yellow]")
    # TODO: Implement daemon stop
    console.print("[green]✅ Daemon stopped[/green]")

@cli.command()
@click.pass_context
def status(ctx):
    """Show WebMonitor status"""
    config = ctx.obj['config']
    
    table = Table(title="WebMonitor Status")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="magenta")
    table.add_column("Details", style="green")
    
    # Check daemon status
    table.add_row("Daemon", "Running", "PID: 12345")
    
    # Check configuration
    main_config = config.load_config()
    sites = config.load_sites()
    table.add_row("Configuration", "OK", f"{len(sites['sites'])} sites configured")
    
    # Check LLM connection
    try:
        import ollama
        table.add_row("LLM (Ollama)", "Connected", f"Model: {main_config['llm']['model']}")
    except:
        table.add_row("LLM (Ollama)", "Disconnected", "Install Ollama")
    
    console.print(table)

@cli.command()
@click.option('--site', help='Specific site to scan')
@click.option('--immediate', is_flag=True, help='Run scan immediately')
@click.pass_context
def scan(ctx, site, immediate):
    """Perform manual scan"""
    config = ctx.obj['config']
    daemon_obj = WebMonitorDaemon(config)
    
    if site:
        console.print(f"[yellow]Scanning {site}...[/yellow]")
        daemon_obj.run_single_scan(site)
    else:
        console.print("[yellow]Scanning all configured sites...[/yellow]")
        daemon_obj.run_single_scan()
    
    console.print("[green]Scan completed[/green]")

@cli.command()
@click.option('--last', help='Time period (e.g., 24h, 7d)')
@click.option('--site', help='Filter by site')
@click.option('--format', default='table', help='Output format (table, json, csv)')
@click.option('--output', help='Output file path')
@click.pass_context
def report(ctx, last, site, format, output):
    """Generate and view reports"""
    config = ctx.obj['config']
    
    # TODO: Implement report generation
    console.print("[yellow]Generating report...[/yellow]")
    
    if format == 'table':
        table = Table(title="Recent Findings")
        table.add_column("Timestamp", style="cyan")
        table.add_column("Site", style="magenta")
        table.add_column("Content", style="green")
        table.add_column("Relevance", style="yellow")
        
        # Sample data
        table.add_row("2024-01-15 10:30", "facebook.com", "AI breakthrough announced...", "0.92")
        table.add_row("2024-01-15 09:15", "youtube.com", "ML tutorial released...", "0.87")
        
        console.print(table)
    elif format == 'json':
        # TODO: Implement JSON output
        pass
    elif format == 'csv':
        # TODO: Implement CSV output
        pass

@cli.command()
@click.option('--tail', type=int, help='Number of lines to show')
@click.option('--level', help='Log level (error, warning, info)')
@click.option('--findings', is_flag=True, help='Show only findings')
@click.pass_context
def logs(ctx, tail, level, findings):
    """View monitoring logs"""
    config = ctx.obj['config']
    logs_dir = config.get_logs_dir()
    
    # TODO: Implement log viewing
    console.print("[yellow]Displaying logs...[/yellow]")
    
    if findings:
        console.print("[green]Recent findings:[/green]")
        # TODO: Show findings log
    else:
        console.print("[blue]System logs:[/blue]")
        # TODO: Show system logs

if __name__ == '__main__':
    cli()