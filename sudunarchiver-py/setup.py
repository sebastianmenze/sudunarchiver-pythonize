"""
Setup script for SUDUnarchiver Python package.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="sudunarchiver",
    version="1.0.0",
    author="SUDUnarchiver Contributors",
    author_email="",
    description="A Python utility for decompressing SUD files from SoundTrap recorders",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Sound-Net/sudunarchiver",
    packages=find_packages(),
    package_data={
        "sudunarchiver": [
            "resources/icons/*",
            "lib/*.jar",
        ],
    },
    include_package_data=True,
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.4.0",
        "JPype1>=1.4.1",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "black>=22.0",
            "flake8>=4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "sudunarchiver=sudunarchiver.gui.main_window:main",
        ],
    },
)
