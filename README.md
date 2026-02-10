# WebMonitor

🤖 AI-powered CLI tool for monitoring websites and collecting valuable data using local LLM classification.

## Features

- 🌐 Multi-site monitoring (Facebook, YouTube, Reddit, etc.)
- 🧠 AI-powered content classification with local LLM (Ollama)
- 🔄 Background daemon for continuous monitoring
- 📊 Multiple output formats (JSON, CSV, Markdown)
- 🎯 Natural language interest description
- 🖼️ Screenshot capture for visual reference
- ⚙️ YAML-based configuration

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Setup initial configuration
webmonitor init

# Start monitoring
webmonitor start --daemon

# View findings
webmonitor report --last 24h
```

## Requirements

- Python 3.9+
- Ollama (with llama3 model)
- Playwright browsers

## Development

```bash
# Setup development environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```