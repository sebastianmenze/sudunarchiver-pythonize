#!/usr/bin/env python3
"""
Simple example of using SUDUnarchiver to decompress a single SUD file.
"""

from pathlib import Path
from sudunarchiver import decompress_sud_file

def main():
    # Path to your SUD file
    sud_file = Path("/path/to/your/file.sud")

    # Check if file exists
    if not sud_file.exists():
        print(f"Error: SUD file not found: {sud_file}")
        print("Please update the path in this script to point to your SUD file.")
        return

    print(f"Decompressing: {sud_file}")

    # Decompress the file
    # By default, output will be saved in the same folder as the SUD file
    success = decompress_sud_file(
        sud_file=sud_file,
        unpack_wav=True,       # Extract WAV audio
        unpack_csv=True,       # Extract CSV sensor data
        unpack_xml=True,       # Extract XML metadata
        unpack_clicks=False,   # Don't extract clicks
        unpack_mag=False,      # Don't extract magnetometer data
        zero_pad=False         # Don't zero-pad audio
    )

    if success:
        print("✓ Decompression successful!")
        print(f"Output files saved in: {sud_file.parent}")
    else:
        print("✗ Decompression failed!")


if __name__ == "__main__":
    main()
