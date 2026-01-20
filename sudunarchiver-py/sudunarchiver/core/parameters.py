"""
Configuration parameters for SUD file unpacking.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class SudParams:
    """Parameters for SUD file decompression."""

    sud_file_path: str = ""
    save_folder: Optional[str] = None

    # What to unpack
    unpack_wav: bool = True
    unpack_csv: bool = True
    unpack_xml: bool = True
    unpack_clicks: bool = False
    unpack_mag: bool = False

    # Options
    zero_pad: bool = False

    def __str__(self):
        return (f"SudParams(wav={self.unpack_wav}, csv={self.unpack_csv}, "
                f"xml={self.unpack_xml}, clicks={self.unpack_clicks}, "
                f"mag={self.unpack_mag}, zeroPad={self.zero_pad})")


@dataclass
class UnpackerParams:
    """Parameters for the SUD unpacker control."""

    sud_files: List[Path] = field(default_factory=list)
    save_folder: Optional[Path] = None
    sub_folder: bool = False

    # What to unpack
    unpack_wav: bool = True
    unpack_csv: bool = True
    unpack_xml: bool = True
    unpack_clicks: bool = False
    unpack_mag: bool = False

    # Processing options
    n_threads: int = 1
    zero_pad: bool = False

    def __str__(self):
        return (f"UnpackerParams(files={len(self.sud_files)}, "
                f"threads={self.n_threads}, wav={self.unpack_wav}, "
                f"csv={self.unpack_csv}, xml={self.unpack_xml})")
