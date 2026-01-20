# SUDUnarchiver (Python/PyQt6)

A Python utility for decompressing SUD files from SoundTrap autonomous recording units.

## Overview

SUDUnarchiver is a powerful, user-friendly application for decompressing SUD files - the proprietary data format used by SoundTrap/Ocean Instruments autonomous recording units. This Python implementation provides:

- **Selective Data Extraction**: Choose which data types to extract (WAV audio, CSV sensor data, XML metadata, click detections, magnetometer/accelerometer data)
- **Batch Processing**: Process multiple files or entire folders at once
- **Multi-threaded Processing**: Leverage multi-core processors for faster decompression
- **Cross-platform**: Works on Windows, macOS, and Linux
- **Modern GUI**: Built with PyQt6 for a responsive, intuitive interface
- **Python API**: Use as a library in your own Python scripts

## Features

### GUI Application

- Select individual files or entire folders (with recursive sub-folder scanning)
- Configure which data types to extract
- Multi-threaded parallel processing (1-16 threads)
- Real-time progress tracking for each file
- Zero-padding option for audio to maintain time consistency
- Custom output folder selection

### Python API

```python
from sudunarchiver import decompress_sud_file
from pathlib import Path

# Decompress a single file
success = decompress_sud_file(
    sud_file=Path("/path/to/file.sud"),
    unpack_wav=True,
    unpack_csv=True,
    unpack_xml=True,
    zero_pad=False
)
```

## Installation

### Prerequisites

1. **Python 3.8 or higher**
2. **Java Runtime Environment (JRE) 11 or higher** (required for JPype to interface with the X3 library)
3. **X3 JAR file** (PAMGuard X3 compression library)

### Step 1: Install Python Dependencies

```bash
# Clone the repository
git clone https://github.com/Sound-Net/sudunarchiver.git
cd sudunarchiver/sudunarchiver-py

# Install the package and dependencies
pip install -r requirements.txt
pip install -e .
```

Or install directly:

```bash
pip install sudunarchiver
```

### Step 2: Obtain the X3 Library

You have two options:

#### Option A: Build from the Java project (Recommended)

```bash
# Navigate to the Java project
cd ../sudunarchiver

# Build with Maven (requires Maven to be installed)
mvn clean package

# The JAR file will be created in: sudunarchiver/target/sudunarchiver-*.jar
```

#### Option B: Download X3 library

Download the X3 library from the [PAMGuard X3 releases](https://github.com/PAMGuard/x3/releases) and place it in:
- `sudunarchiver-py/sudunarchiver/lib/X3-*.jar`, or
- Provide the path when initializing the expander

### Step 3: Verify Java Installation

```bash
# Check Java version (should be 11 or higher)
java -version
```

## Usage

### GUI Application

Launch the GUI application:

```bash
# If installed via pip
sudunarchiver

# Or run directly
python -m sudunarchiver.gui.main_window
```

#### Using the GUI

1. **Select Files**: Click "Select Files..." or "Select Folder..." to choose SUD files to process
2. **Configure Options**:
   - Check which data types you want to extract
   - Set the number of threads (recommended: 1-4)
   - Optionally enable zero-padding for audio
3. **Choose Output** (Optional): Select a custom output folder, or leave empty to save in the same location as each SUD file
4. **Run**: Click the "Run" button to start processing

### Python API

#### Basic Usage

```python
from sudunarchiver import decompress_sud_file
from pathlib import Path

# Decompress a single file
decompress_sud_file(
    sud_file=Path("/data/soundtrap/file001.sud"),
    save_folder=Path("/data/output"),  # Optional
    unpack_wav=True,
    unpack_csv=True,
    unpack_xml=True,
    unpack_clicks=False,
    unpack_mag=False,
    zero_pad=False
)
```

#### Advanced Usage

```python
from sudunarchiver.core import SudExpander, SudParams
from pathlib import Path

# Initialize JVM with custom JAR path
SudExpander.initialize_jvm("/path/to/X3-library.jar")

# Create expander
sud_file = Path("/data/soundtrap/file001.sud")
expander = SudExpander(sud_file)

# Configure parameters
params = SudParams(
    sud_file_path=str(sud_file),
    save_folder="/data/output",
    unpack_wav=True,
    unpack_csv=True,
    unpack_xml=True,
    zero_pad=False
)

# Set parameters and process
expander.set_params(params)
success = expander.process_file()

# Shutdown JVM when done
SudExpander.shutdown_jvm()
```

#### Batch Processing

```python
from sudunarchiver import decompress_sud_file
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

# Find all SUD files
sud_files = list(Path("/data/soundtrap").glob("*.sud"))

# Process in parallel
def process_file(sud_file):
    return decompress_sud_file(
        sud_file=sud_file,
        unpack_wav=True,
        unpack_csv=True,
        unpack_xml=True
    )

with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(process_file, sud_files))

print(f"Processed {sum(results)} of {len(sud_files)} files successfully")
```

## Data Types

### WAV Files (Audio)
Decompressed audio data in standard WAV format. Option to zero-pad dropped samples.

### CSV Files (Sensor Data)
Temperature, accelerometer, and other sensor readings in CSV format.

### XML Files (Metadata)
Recording metadata including device configuration and timestamps.

### Click Detection Files
Click detection data if available in the SUD file.

### Magnetometer/Accelerometer Files
Detailed magnetometer and accelerometer data files.

## Performance Tips

- **Thread Count**: Start with 1-4 threads. Higher values don't always improve performance.
- **Disk Speed**: Processing speed is often limited by disk I/O, not CPU.
- **Memory**: Each thread requires memory to load and process files.
- **SSD vs HDD**: SSD storage significantly improves processing speed.

## Troubleshooting

### "Could not find X3 JAR file"

**Solution**: Either:
1. Build the Java project first: `cd sudunarchiver && mvn clean package`
2. Download X3 library and place in `sudunarchiver-py/sudunarchiver/lib/`
3. Provide the JAR path: `SudExpander.initialize_jvm("/path/to/jar")`

### "JVM not started" or JPype errors

**Solution**:
1. Verify Java is installed: `java -version`
2. Ensure Java 11 or higher is installed
3. On some systems, you may need to set `JAVA_HOME` environment variable

### "Could not save map file"

**Solution**: The drive may be read-only. The .sudx map file will still be created in memory, but won't be cached for future use.

### GUI doesn't start

**Solution**:
1. Verify PyQt6 is installed: `pip install PyQt6`
2. On Linux, you may need: `sudo apt-get install python3-pyqt6`

## System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux
- **Python**: 3.8 or higher
- **Java**: JRE 11 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: Sufficient space for decompressed files (typically 2-3x the size of SUD files)

## Architecture

This Python implementation uses:
- **PyQt6**: Modern GUI framework
- **JPype**: Python-Java bridge to interface with the X3 library
- **PAMGuard X3**: Java library for SUD decompression (developed by Mark Johnson)

The architecture maintains compatibility with the original Java implementation while providing a Pythonic API.

## License

This program is open source under the **GNU General Public License v3.0**.

This is a viral open source license which means you can use or modify the code in any way you wish, however, if you use this source code, your derived code must also be open source under GPL-3.0.

**Note**: Using the program to decompress data has no effect on whether your data or analysis code needs to be open source.

## Credits

- **Original Java Implementation**: Jamie Macaulay and the SoundNet team
- **X3 Compression Algorithm**: Mark Johnson (Woods Hole Oceanographic Institution)
- **PAMGuard Project**: For the X3 Java library

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues.

## Related Projects

- [PAMGuard](https://www.pamguard.org/) - Passive Acoustic Monitoring software
- [PAMGuard X3 Library](https://github.com/PAMGuard/x3) - X3 compression implementation
- [Original Java SUDUnarchiver](https://github.com/Sound-Net/sudunarchiver) - Java/JavaFX version

## Citation

If you use this software in your research, please cite:

Johnson, M., Madsen, P. T., Zimmer, W. M., De Soto, N. A., & Tyack, P. L. (2006). Foraging Blainville's beaked whales (Mesoplodon densirostris) produce distinct click types matched to different phases of echolocation. Journal of Experimental Biology, 209(24), 5038-5050.

## Support

For issues, questions, or contributions:
- GitHub Issues: https://github.com/Sound-Net/sudunarchiver/issues
- PAMGuard Support: https://www.pamguard.org/

---

**Sources:**
- [GitHub - PAMGuard/x3](https://github.com/PAMGuard/x3)
- [PAMGuard Website](https://www.pamguard.org/)
- [SUD Files Documentation](https://www.pamguard.org/olhelp/sound_processing/AcquisitionHelp/docs/sudfiles.html)
