#!/usr/bin/env python3
"""
Example of batch processing multiple SUD files using SUDUnarchiver.
"""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from sudunarchiver import decompress_sud_file

def process_sud_file(sud_file: Path, output_folder: Path) -> tuple[Path, bool]:
    """
    Process a single SUD file.

    Args:
        sud_file: Path to SUD file
        output_folder: Output folder for extracted files

    Returns:
        Tuple of (sud_file, success)
    """
    print(f"Processing: {sud_file.name}")

    success = decompress_sud_file(
        sud_file=sud_file,
        save_folder=output_folder,
        unpack_wav=True,
        unpack_csv=True,
        unpack_xml=True,
        unpack_clicks=False,
        unpack_mag=False,
        zero_pad=False
    )

    if success:
        print(f"  ✓ {sud_file.name} - Complete")
    else:
        print(f"  ✗ {sud_file.name} - Failed")

    return (sud_file, success)


def main():
    # Configure paths
    input_folder = Path("/path/to/sud/files")
    output_folder = Path("/path/to/output")

    # Check if input folder exists
    if not input_folder.exists():
        print(f"Error: Input folder not found: {input_folder}")
        print("Please update the paths in this script.")
        return

    # Create output folder if it doesn't exist
    output_folder.mkdir(parents=True, exist_ok=True)

    # Find all SUD files
    sud_files = list(input_folder.glob("*.sud"))

    if not sud_files:
        print(f"No SUD files found in: {input_folder}")
        return

    print(f"Found {len(sud_files)} SUD files")
    print(f"Output folder: {output_folder}")
    print()

    # Process files in parallel (4 threads)
    num_threads = 4
    print(f"Processing with {num_threads} threads...")
    print()

    results = []
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        # Submit all tasks
        futures = {
            executor.submit(process_sud_file, sud_file, output_folder): sud_file
            for sud_file in sud_files
        }

        # Collect results as they complete
        for future in as_completed(futures):
            sud_file, success = future.result()
            results.append(success)

    # Print summary
    print()
    print("=" * 60)
    successful = sum(results)
    failed = len(results) - successful
    print(f"Complete: {successful}/{len(results)} files processed successfully")
    if failed > 0:
        print(f"Failed: {failed} files")
    print("=" * 60)


if __name__ == "__main__":
    main()
