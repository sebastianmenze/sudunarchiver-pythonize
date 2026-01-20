"""
SUDUnarchiver - A Python utility for decompressing SUD files from SoundTrap recorders.

This package provides both a GUI application and a Python API for unarchiving
SUD (SoundTrap) files, extracting audio, metadata, and sensor data.
"""

__version__ = "1.0.0"
__author__ = "SUDUnarchiver Contributors"
__license__ = "GPL-3.0"

from .core.sud_expander import SudExpander, SudParams
from .core.parameters import UnpackerParams

__all__ = ['SudExpander', 'SudParams', 'UnpackerParams']
