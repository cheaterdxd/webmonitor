"""
Report generation module for WebMonitor
"""

import json
import csv
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

class ReportGenerator:
    """Generate reports from WebMonitor findings"""
    
    def __init__(self, storage):
        self.storage = storage
    
    def generate_report(self, 
                     format: str = 'table',
                     site_id: Optional[int] = None,
                     since_hours: Optional[int] = 24,
                     limit: Optional[int] = None) -> str:
        """Generate report in specified format"""
        
        # Get findings
        findings = self.storage.get_findings(
            site_id=site_id,
            since_hours=since_hours,
            limit=limit
        )
        
        if format == 'table':
            return self._generate_table_report(findings)
        elif format == 'json':
            return self._generate_json_report(findings)
        elif format == 'csv':
            return self._generate_csv_report(findings)
        elif format == 'markdown':
            return self._generate_markdown_report(findings)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _generate_table_report(self, findings: List[Dict[str, Any]]) -> str:
        """Generate Rich table report"""
        if not findings:
            console.print("[yellow]No findings found in the specified time period.[/yellow]")
            return ""
        
        table = Table(title=f"Recent Findings ({len(findings)} items)")
        table.add_column("Timestamp", style="cyan", width=20)
        table.add_column("Site", style="magenta", width=15)
        table.add_column("Title", style="green", width=30)
        table.add_column("Relevance", style="yellow", width=10)
        table.add_column("Category", style="blue", width=15)
        
        for finding in findings[:10]:  # Limit to 10 for display
            timestamp = finding['created_at'][:19].replace('T', ' ')
            site_name = finding['site_name'][:14]  # Truncate if too long
            title = finding['title'][:29] if finding['title'] else 'No title'
            relevance = f"{finding['relevance_score']:.2f}"
            category = finding.get('category', 'N/A')[:14]
            
            table.add_row(timestamp, site_name, title, relevance, category)
        
        console.print(table)
        
        if len(findings) > 10:
            console.print(f"[dim]... and {len(findings) - 10} more items[/dim]")
        
        return f"Report generated with {len(findings)} findings"
    
    def _generate_json_report(self, findings: List[Dict[str, Any]]) -> str:
        """Generate JSON report"""
        report_data = {
            'report_id': f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'generated_at': datetime.now().isoformat(),
            'total_findings': len(findings),
            'findings': findings
        }
        
        return json.dumps(report_data, indent=2, ensure_ascii=False)
    
    def _generate_csv_report(self, findings: List[Dict[str, Any]]) -> str:
        """Generate CSV report"""
        if not findings:
            return "No findings found"
        
        # Prepare CSV data
        csv_data = []
        csv_data.append([
            'created_at', 'site_name', 'relevance_score', 'category', 
            'summary', 'title', 'url'
        ])
        
        for finding in findings:
            csv_data.append([
                finding['created_at'],
                finding['site_name'],
                str(finding['relevance_score']),
                finding.get('category', ''),
                finding.get('summary', ''),
                finding.get('title', ''),
                finding.get('content_url', '')
            ])
        
        # Convert to CSV string
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerows(csv_data)
        
        return output.getvalue()
    
    def _generate_markdown_report(self, findings: List[Dict[str, Any]]) -> str:
        """Generate Markdown report"""
        if not findings:
            return "# WebMonitor Report\n\nNo findings found.\n"
        
        report_lines = [
            "# WebMonitor Report",
            f"",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Total Findings:** {len(findings)}",
            f""
        ]
        
        # Group by site
        sites = {}
        for finding in findings:
            site_name = finding['site_name']
            if site_name not in sites:
                sites[site_name] = []
            sites[site_name].append(finding)
        
        for site_name, site_findings in sites.items():
            report_lines.extend([
                f"## {site_name}",
                f""
            ])
            
            for finding in site_findings:
                timestamp = finding['created_at'][:19].replace('T', ' ')
                relevance = finding['relevance_score']
                title = finding.get('title', 'No title')
                url = finding.get('content_url', '')
                summary = finding.get('summary', '')
                
                report_lines.extend([
                    f"### {title}",
                    f"",
                    f"**Timestamp:** {timestamp}  ",
                    f"**Relevance:** {relevance:.2f}  ",
                    f"**URL:** [{url}]({url})" if url else "",
                    f"",
                    f"{summary}",
                    f""
                ])
        
        return "\n".join(report_lines)
    
    def save_report(self, 
                   report_content: str, 
                   format: str, 
                   output_path: Optional[Path] = None) -> Path:
        """Save report to file"""
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"webmonitor_report_{timestamp}.{format}"
            output_path = Path.cwd() / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        console.print(f"[green]Report saved to: {output_path}[/green]")
        return output_path
    
    def generate_summary_report(self) -> str:
        """Generate summary statistics report"""
        stats = self.storage.get_stats()
        
        table = Table(title="WebMonitor Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Sites", str(stats['total_sites']))
        table.add_row("Total Findings", str(stats['total_findings']))
        table.add_row("Recent Findings (24h)", str(stats['recent_findings_24h']))
        
        if stats['last_scan']['started_at']:
            last_scan_time = stats['last_scan']['started_at'][:19].replace('T', ' ')
            table.add_row(
                "Last Scan", 
                f"{stats['last_scan']['site_name']} ({last_scan_time})"
            )
            table.add_row("Last Scan Status", stats['last_scan']['status'])
        else:
            table.add_row("Last Scan", "No scans performed")
        
        console.print(table)
        
        return f"Summary report generated with {stats['total_findings']} total findings"
    
    def generate_site_report(self, site_name: str, days: int = 7) -> str:
        """Generate detailed report for a specific site"""
        # Get site info
        sites = self.storage.get_sites()
        target_site = None
        
        for site in sites:
            if site['name'] == site_name:
                target_site = site
                break
        
        if not target_site:
            return f"Site '{site_name}' not found"
        
        # Get findings for this site
        findings = self.storage.get_findings(
            site_id=target_site['id'],
            since_hours=days * 24
        )
        
        # Generate report
        report_lines = [
            f"# Site Report: {site_name}",
            f"",
            f"**URL:** {target_site['url']}",
            f"**Schedule:** {target_site['schedule']}",
            f"**Period:** Last {days} days",
            f"**Total Findings:** {len(findings)}",
            f""
        ]
        
        if findings:
            # Top findings by relevance
            top_findings = sorted(findings, key=lambda x: x['relevance_score'], reverse=True)[:5]
            
            report_lines.extend([
                "## Top Findings",
                ""
            ])
            
            for i, finding in enumerate(top_findings, 1):
                timestamp = finding['created_at'][:19].replace('T', ' ')
                relevance = finding['relevance_score']
                title = finding.get('title', 'No title')
                summary = finding.get('summary', '')
                
                report_lines.extend([
                    f"### {i}. {title} (Score: {relevance:.2f})",
                    f"",
                    f"**Time:** {timestamp}",
                    f"",
                    f"{summary}",
                    f""
                ])
        else:
            report_lines.extend([
                "## No Findings",
                "",
                "No relevant content found in the specified period."
            ])
        
        return "\n".join(report_lines)