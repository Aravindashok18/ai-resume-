"""Compatibility entry point for older pip versions."""

from pathlib import Path

from setuptools import find_packages, setup


ROOT = Path(__file__).parent

setup(
    name="resume-screening",
    version="1.0.0",
    description="Explainable NLP-based resume and job-description matching",
    long_description=(ROOT / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    package_dir={"": "src"},
    packages=find_packages("src"),
    python_requires=">=3.9",
    extras_require={
        "app": ["streamlit>=1.50"],
        "files": ["pypdf>=4.0", "python-docx>=1.1"],
        "dev": ["pytest>=8.0"],
        "all": [
            "streamlit>=1.50",
            "pypdf>=4.0",
            "python-docx>=1.1",
            "pytest>=8.0",
        ],
    },
    entry_points={"console_scripts": ["resume-screen=resume_screening.cli:main"]},
)
