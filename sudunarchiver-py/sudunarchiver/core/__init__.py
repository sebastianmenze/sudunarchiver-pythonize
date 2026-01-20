"""
Core functionality for SUD file decompression.

This module provides the main decompression logic using JPype to interface
with the PAMGuard X3 Java library.
"""

from .sud_expander import SudExpander, SudParams
from .parameters import UnpackerParams

__all__ = ['SudExpander', 'SudParams', 'UnpackerParams']
