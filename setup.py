"""Setup script for XI-Smooth."""

from setuptools import setup, find_packages
import os

# Read README for long description
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="xi-smooth",
    version="1.0.0",
    author="Mohammed Mediani",
    author_email="",
    description="XI-Smooth: Continuous-count language model smoothing toolkit with parametric ξ discount functions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/medmediani/xi-smooth",
    project_urls={
        "Bug Tracker": "https://github.com/medmediani/xi-smooth/issues",
        "Documentation": "https://github.com/medmediani/xi-smooth/docs",
        "Source Code": "https://github.com/medmediani/xi-smooth",
    },
    package_dir={"": "src/python"},
    packages=find_packages(where="src/python"),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: Linguistic",
        "License :: OSI Approved :: BSD License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.10",
            "black>=20.8b1",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "newlm-train=scripts.train_lm:main",
            "newlm-query=scripts.query_lm:main",
            "newlm-assoc=scripts.compute_assoc:main",
        ],
    },
    include_package_data=True,
    keywords="language-model nlp smoothing kneser-ney n-gram machine-translation",
    license="BSD 3-Clause",
)
