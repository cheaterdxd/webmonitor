"""
Setup script for WebMonitor
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="webmonitor",
    version="1.0.0",
    author="WebMonitor Team",
    author_email="team@webmonitor.dev",
    description="AI-powered CLI tool for monitoring websites and collecting valuable data",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/webmonitor/webmonitor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    install_requires=[
        "click>=8.0.0",
        "rich>=13.0.0",
        "inquirer>=3.0.0",
        "browser-use>=0.1.0",
        "playwright>=1.40.0",
        "requests>=2.31.0",
        "ollama>=0.1.2",
        "pyyaml>=6.0.0",
        "pandas>=2.0.0",
        "apscheduler>=3.10.0",
        "psutil>=5.9.0",
        "aiofiles>=23.0.0",
    ],
    entry_points={
        "console_scripts": [
            "webmonitor=webmonitor.cli:cli",
        ],
    },
)