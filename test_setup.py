"""
Quick test script for WebMonitor functionality
"""

import os
import sys
from pathlib import Path

# Add webmonitor to path
sys.path.insert(0, str(Path(__file__).parent))

def test_config():
    """Test configuration module"""
    print("Testing configuration...")
    from webmonitor.config import Config
    
    config = Config()
    config.ensure_config_dir()
    
    main_config = config.load_config()
    print(f"Config loaded: {main_config['app']['name']}")
    
    return True

def test_storage():
    """Test storage module"""
    print("Testing storage...")
    from webmonitor.config import Config
    from webmonitor.storage import DataStorage
    
    config = Config()
    storage = DataStorage(config.get_data_dir())
    
    stats = storage.get_stats()
    print(f"Storage initialized: {stats['total_sites']} sites")
    
    return True

def test_cli():
    """Test CLI commands"""
    print("Testing CLI...")
    from webmonitor.cli import cli
    
    # Just test that CLI can be imported
    print("CLI module loaded")
    
    return True

def main():
    """Run all tests"""
    print("WebMonitor Quick Test")
    print("=" * 30)
    
    tests = [
        test_config,
        test_storage,
        test_cli
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"{test.__name__} failed: {e}")
    
    print("=" * 30)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("All tests passed!")
        return 0
    else:
        print("Some tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())