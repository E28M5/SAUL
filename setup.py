"""
Setup configuration for SAUL package
"""
from setuptools import setup, find_packages

setup(
    name="saul",
    version="0.1.0",
    description="GraphRAG-powered Compliance Audit Platform",
    long_description="A platform for multinational corporate counsel/CROs to run dynamic, traceable compliance audits",
    author="SAUL Development Team",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "fastapi>=0.104.1",
        "uvicorn>=0.24.0",
        "pydantic>=2.5.0",
        "networkx>=3.2.1",
        "pytest>=7.4.3",
        "pytest-asyncio>=0.21.1"
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-asyncio>=0.21.1"
        ]
    },
    entry_points={
        "console_scripts": [
            "saul=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Legal Industry",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)