"""
Configuration management for WebMonitor
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional

class Config:
    """Configuration manager for WebMonitor"""
    
    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = Path(config_dir) if config_dir else self._get_default_config_dir()
        self.config_file = self.config_dir / "config.yml"
        self.sites_file = self.config_dir / "sites.yml"
        self.interests_file = self.config_dir / "interests.yml"
        
    def _get_default_config_dir(self) -> Path:
        """Get default configuration directory"""
        home = Path.home()
        return home / ".config" / "webmonitor"
    
    def ensure_config_dir(self):
        """Ensure configuration directory exists"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
    def get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "app": {
                "name": "WebMonitor",
                "version": "1.0.0",
                "data_dir": str(self.config_dir / "data")
            },
            "llm": {
                "provider": "ollama",
                "model": "llama3:8b",
                "endpoint": "http://localhost:11434"
            },
            "browser": {
                "headless": True,
                "timeout": 30,
                "user_agent": "WebMonitor/1.0"
            },
            "scheduler": {
                "default_interval": "hourly",
                "max_concurrent_scans": 3,
                "retry_attempts": 3
            }
        }
    
    def get_default_sites(self) -> Dict[str, Any]:
        """Get default sites configuration"""
        return {
            "sites": []
        }
    
    def get_default_interests(self) -> Dict[str, Any]:
        """Get default interests configuration"""
        return {
            "user_interests": {
                "description": "",
                "keywords": [],
                "classification_rules": {
                    "min_relevance_score": 0.7,
                    "categories": []
                }
            }
        }
    
    def load_config(self) -> Dict[str, Any]:
        """Load main configuration"""
        if not self.config_file.exists():
            return self.get_default_config()
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or self.get_default_config()
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.get_default_config()
    
    def save_config(self, config: Dict[str, Any]):
        """Save main configuration"""
        self.ensure_config_dir()
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def load_sites(self) -> Dict[str, Any]:
        """Load sites configuration"""
        if not self.sites_file.exists():
            return self.get_default_sites()
        
        try:
            with open(self.sites_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or self.get_default_sites()
        except Exception as e:
            print(f"Error loading sites: {e}")
            return self.get_default_sites()
    
    def save_sites(self, sites: Dict[str, Any]):
        """Save sites configuration"""
        self.ensure_config_dir()
        try:
            with open(self.sites_file, 'w', encoding='utf-8') as f:
                yaml.dump(sites, f, default_flow_style=False, indent=2)
        except Exception as e:
            print(f"Error saving sites: {e}")
    
    def load_interests(self) -> Dict[str, Any]:
        """Load interests configuration"""
        if not self.interests_file.exists():
            return self.get_default_interests()
        
        try:
            with open(self.interests_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or self.get_default_interests()
        except Exception as e:
            print(f"Error loading interests: {e}")
            return self.get_default_interests()
    
    def save_interests(self, interests: Dict[str, Any]):
        """Save interests configuration"""
        self.ensure_config_dir()
        try:
            with open(self.interests_file, 'w', encoding='utf-8') as f:
                yaml.dump(interests, f, default_flow_style=False, indent=2)
        except Exception as e:
            print(f"Error saving interests: {e}")
    
    def get_data_dir(self) -> Path:
        """Get data directory path"""
        config = self.load_config()
        data_dir = Path(config['app']['data_dir'])
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    
    def get_logs_dir(self) -> Path:
        """Get logs directory path"""
        logs_dir = self.config_dir / "logs"
        logs_dir.mkdir(parents=True, exist_ok=True)
        return logs_dir
    
    def get_reports_dir(self) -> Path:
        """Get reports directory path"""
        data_dir = self.get_data_dir()
        reports_dir = data_dir / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        return reports_dir