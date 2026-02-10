"""
Background daemon for WebMonitor
"""

import os
import sys
import time
import signal
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime

try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.interval import IntervalTrigger
except ImportError:
    BackgroundScheduler = None

from .config import Config
from .scraper import WebScraper
from .classifier import ContentClassifier
from .storage import DataStorage
from .reporter import ReportGenerator

class WebMonitorDaemon:
    """Background daemon for continuous website monitoring"""
    
    def __init__(self, config: Config):
        self.config = config
        self.main_config = config.load_config()
        self.storage = DataStorage(config.get_data_dir())
        self.scheduler = BackgroundScheduler() if BackgroundScheduler else None
        self.running = False
        
        # Setup logging
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logs_dir = self.config.get_logs_dir()
        log_file = logs_dir / "webmonitor.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger('WebMonitor')
        
    def start(self):
        """Start the daemon"""
        if not self.scheduler:
            print("BackgroundScheduler not available - install apscheduler")
            return False
            
        self.running = True
        
        # Add jobs for each site
        self.setup_scheduled_jobs()
        
        # Start scheduler
        self.scheduler.start()
        self.logger.info("WebMonitor daemon started")
        
        try:
            # Keep the daemon running
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
            
        return True
    
    def stop(self):
        """Stop the daemon"""
        self.running = False
        if self.scheduler:
            self.scheduler.shutdown()
        self.logger.info("WebMonitor daemon stopped")
    
    def setup_scheduled_jobs(self):
        """Setup scheduled jobs for all enabled sites"""
        sites = self.storage.get_sites(enabled_only=True)
        
        for site in sites:
            schedule = site.get('schedule', 'hourly')
            interval = self.parse_schedule(schedule)
            
            if interval:
                self.scheduler.add_job(
                    func=self.scan_site,
                    trigger=IntervalTrigger(seconds=interval),
                    args=[site],
                    id=f"scan_{site['name']}"
                )
                self.logger.info(f"Scheduled scan for {site['name']} every {schedule}")
    
    def parse_schedule(self, schedule: str) -> int:
        """Parse schedule string to seconds"""
        schedule_map = {
            '15min': 15 * 60,
            '30min': 30 * 60,
            'hourly': 60 * 60,
            '2h': 2 * 60 * 60,
            '6h': 6 * 60 * 60,
            '12h': 12 * 60 * 60,
            'daily': 24 * 60 * 60
        }
        
        return schedule_map.get(schedule, 60 * 60)  # Default to hourly
    
    def scan_site(self, site: Dict[str, Any]):
        """Scan a single site"""
        self.logger.info(f"Starting scan for {site['name']}")
        
        # Start scan record
        scan_id = self.storage.start_scan(site['id'])
        start_time = time.time()
        
        try:
            # Initialize scraper and classifier
            scraper = WebScraper(self.main_config)
            classifier = ContentClassifier(self.main_config)
            interests = self.config.load_interests()
            
            # Scrape content
            content_data = scraper.extract_content(site, interests)
            
            # Classify content
            relevant_count = 0
            for content in content_data:
                classified = classifier.classify_content(content, interests)
                
                # Save to database
                content_id = self.storage.save_scraped_content(site['id'], [content])
                self.storage.save_classification(content_id, classified)
                
                if classified['classification']['is_relevant']:
                    self.storage.save_finding(content_id, site['id'], classified)
                    relevant_count += 1
                    self.logger.info(f"Found relevant content: {classified.get('title', 'N/A')}")
            
            # Complete scan record
            duration = int(time.time() - start_time)
            self.storage.complete_scan(
                scan_id, 'completed', len(content_data), relevant_count
            )
            
            self.logger.info(f"Scan completed for {site['name']}: {len(content_data)} items, {relevant_count} relevant")
            
        except Exception as e:
            self.logger.error(f"Scan failed for {site['name']}: {e}")
            self.storage.complete_scan(
                scan_id, 'failed', 0, 0, str(e)
            )
    
    def run_single_scan(self, site_name: Optional[str] = None):
        """Run a single scan for testing"""
        sites = self.storage.get_sites(enabled_only=True)
        
        if site_name:
            sites = [s for s in sites if s['name'] == site_name]
            if not sites:
                print(f"Site '{site_name}' not found or not enabled")
                return
        
        for site in sites:
            self.scan_site(site)

def daemon_main():
    """Main entry point for daemon"""
    import argparse
    
    parser = argparse.ArgumentParser(description='WebMonitor Daemon')
    parser.add_argument('--config-dir', help='Configuration directory')
    parser.add_argument('--foreground', action='store_true', help='Run in foreground')
    
    args = parser.parse_args()
    
    config = Config(args.config_dir)
    daemon = WebMonitorDaemon(config)
    
    if args.foreground:
        daemon.run_single_scan()
    else:
        # Setup signal handlers
        def signal_handler(signum, frame):
            daemon.stop()
            sys.exit(0)
            
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        daemon.start()