# Installation Guide

## Prerequisites

- Python 3.9 or higher
- Ollama with Llama 3 model installed
- Git (for cloning)

## Install Dependencies

### 1. Install Python
```bash
# Windows (using winget)
winget install Python.Python.3

# macOS (using Homebrew)
brew install python3

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

### 2. Install Ollama
```bash
# Download and install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull Llama 3 model
ollama pull llama3:8b

# Start Ollama service
ollama serve
```

## Install WebMonitor

### Option 1: From Source (Recommended)
```bash
# Clone repository
git clone https://github.com/your-org/webmonitor.git
cd webmonitor

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install WebMonitor
pip install -e .
```

### Option 2: Using pip
```bash
pip install webmonitor
```

## Initial Setup

```bash
# Initialize configuration
webmonitor init

# Add websites to monitor
webmonitor config add-site --name "Facebook" --url "https://facebook.com" --schedule "hourly"

# Set your interests
webmonitor config set-interests --description "AI technology trends and machine learning breakthroughs"

# Test the setup
webmonitor status
```

## Usage

### Start Monitoring
```bash
# Run as background daemon
webmonitor start --daemon

# Or run in foreground for testing
webmonitor start --foreground
```

### Manual Scanning
```bash
# Scan all sites immediately
webmonitor scan --immediate

# Scan specific site
webmonitor scan --site Facebook
```

### View Results
```bash
# Show status
webmonitor status

# Generate report
webmonitor report --last 24h --format table

# Export findings
webmonitor report --format json --output findings.json
```

### Configuration Management
```bash
# View all configuration
webmonitor config show

# Add new site
webmonitor config add-site --name "YouTube" --url "https://youtube.com" --schedule "30min"

# Update interests
webmonitor config set-interests --description "New description of interests"
```

## Data Storage

All data is stored in `~/.config/webmonitor/`:

- `config.yml` - Main application configuration
- `sites.yml` - Monitored websites
- `interests.yml` - User interests and keywords
- `data/database.db` - SQLite database with findings
- `data/screenshots/` - Screenshots of relevant pages
- `data/reports/` - Generated reports
- `logs/` - Application logs

## Troubleshooting

### Common Issues

1. **Unicode errors on Windows**
   - Ensure your terminal supports UTF-8
   - Use Windows Terminal instead of cmd.exe

2. **Ollama connection failed**
   - Verify Ollama is running: `ollama list`
   - Check model availability: `ollama show llama3:8b`
   - Verify endpoint: `curl http://localhost:11434/api/tags`

3. **Browser automation issues**
   - Install Playwright browsers: `playwright install`
   - Check browser permissions on headless mode

4. **Daemon won't start**
   - Check logs: `webmonitor logs --tail 50`
   - Verify configuration: `webmonitor config show`
   - Test manual scan first: `webmonitor scan --immediate`

### Getting Help

```bash
# General help
webmonitor --help

# Command-specific help
webmonitor config --help
webmonitor scan --help
```

## Configuration Options

### Main Configuration (`config.yml`)
```yaml
app:
  name: "WebMonitor"
  data_dir: "~/.config/webmonitor/data"

llm:
  provider: "ollama"
  model: "llama3:8b"
  endpoint: "http://localhost:11434"

browser:
  headless: true
  timeout: 30
  user_agent: "WebMonitor/1.0"

scheduler:
  default_interval: "hourly"
  max_concurrent_scans: 3
  retry_attempts: 3
```

### Site Configuration (`sites.yml`)
```yaml
sites:
  - name: "Facebook"
    url: "https://facebook.com"
    schedule: "hourly"
    enabled: true
    selectors:
      posts: "[data-testid='story-subtitle']"
      comments: "[data-testid='UFI2Comment']"
```

### Schedule Options
- `15min`, `30min`, `hourly`, `2h`, `6h`, `12h`, `daily`
- Custom intervals in seconds also supported

## Report Formats

### Table Format
Rich table output for console viewing

### JSON Format
Structured data for programmatic use:
```json
{
  "report_id": "report_20240115_103000",
  "generated_at": "2024-01-15T10:30:00Z",
  "total_findings": 5,
  "findings": [...]
}
```

### CSV Format
Tabular data for Excel/spreadsheet analysis

### Markdown Format
Human-readable reports for documentation