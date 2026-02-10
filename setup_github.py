#!/usr/bin/env python3
"""
GitHub Setup Helper for WebMonitor

This script helps complete the GitHub setup process.
Run this script after you've created the GitHub repository.
"""

import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and display results"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"{description} completed successfully")
            if result.stdout:
                print(f"Output: {result.stdout.strip()}")
        else:
            print(f"{description} failed")
            if result.stderr:
                print(f"Error: {result.stderr.strip()}")
        return result.returncode == 0
    except Exception as e:
        print(f"❌ {description} failed with exception: {e}")
        return False

def main():
    """Main setup function"""
    print("WebMonitor GitHub Setup Helper")
    print("=" * 50)
    
    # Check if we're in the right directory
        if not Path("setup.py").exists():
        print("Error: Not in WebMonitor project directory")
        print("Please run this script from the webmonitor directory")
        return 1
    
    print("\nSetup Options:")
    print("1. Create new GitHub repository")
    print("2. Update existing remote and push")
    print("3. Just show current status")
    
    choice = input("\nSelect option (1-3): ").strip()
    
    if choice == "1":
        # Create new repository
        username = input("Enter your GitHub username: ").strip()
        repo_name = input("Repository name (default: webmonitor): ").strip() or "webmonitor"
        description = input("Repository description (optional): ").strip() or "AI-powered CLI tool for monitoring websites"
        
        # Create repository using GitHub CLI or provide manual instructions
        if run_command("gh --version", "Checking GitHub CLI"):
            print(f"\nCreating repository '{repo_name}'...")
            run_command(f"gh repo create {repo_name} --public --description '{description}'", "Creating GitHub repository")
            
            # Get the actual repository URL
            result = subprocess.run("gh repo view --json", shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                import json
                repo_data = json.loads(result.stdout)
                clone_url = repo_data.get('cloneUrl', '')
                
                # Update remote
                run_command(f"git remote set-url origin {clone_url}", "Setting remote URL")
                run_command("git push -u origin master", "Pushing to GitHub")
                
                print(f"\nRepository created at: {repo_data.get('htmlUrl', '')}")
        else:
            print("\nManual setup required:")
            print(f"1. Create repository at: https://github.com/new")
            print(f"2. Repository name: {repo_name}")
            print(f"3. Description: {description}")
            print(f"4. Then run: git remote set-url origin https://github.com/{username}/{repo_name}.git")
            print(f"5. Then run: git push -u origin master")
    
    elif choice == "2":
        # Update existing remote
        username = input("Enter your GitHub username: ").strip()
        repo_name = input("Repository name (default: webmonitor): ").strip() or "webmonitor"
        
        remote_url = f"https://github.com/{username}/{repo_name}.git"
        run_command(f"git remote set-url origin {remote_url}", "Updating remote URL")
        run_command("git push -u origin master", "Pushing to GitHub")
        
        print(f"\nPushed to: https://github.com/{username}/{repo_name}")
    elif choice == "3":
        # Show current status
        print("\nCurrent Repository Status:")
        run_command("git remote -v", "Checking remotes")
        run_command("git status", "Checking git status")
        run_command("git log --oneline -5", "Recent commits")
    
    else:
        print("Invalid option")
        return 1
    
    print("\nNext Steps:")
    print("1. Visit your repository on GitHub")
    print("2. Add README badges if desired")
    print("3. Create releases for distribution")
    print("4. Set up GitHub Actions for CI/CD")
    
    print(f"\nSetup completed!")
    return 0

if __name__ == "__main__":
    sys.exit(main())