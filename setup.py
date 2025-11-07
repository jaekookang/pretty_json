#!/usr/bin/env python3
"""Setup script for Pretty JSON CLI."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="pretty-json-cli",
    version="2.0.0",
    description="A comprehensive command-line tool for JSON/JSONL processing",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Jaekoo Kang",
    author_email="",
    url="https://github.com/jaekookang/pretty_json",
    py_modules=["pretty_json"],
    python_requires=">=3.8",
    install_requires=[],
    entry_points={
        "console_scripts": [
            "pretty-json=pretty_json:main",
            "pj=pretty_json:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    keywords="json jsonl pretty-print cli formatter validation",
    license="MIT",
)
