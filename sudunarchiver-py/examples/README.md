# SUDUnarchiver Examples

This directory contains example scripts demonstrating how to use SUDUnarchiver.

## Examples

### 1. simple_example.py

Basic example showing how to decompress a single SUD file.

```bash
python simple_example.py
```

**What it does:**
- Decompresses one SUD file
- Extracts WAV, CSV, and XML data
- Saves output in the same folder as the input file

**Usage:**
1. Edit the script to set your SUD file path
2. Run the script

### 2. batch_example.py

Advanced example showing how to batch process multiple SUD files with parallel processing.

```bash
python batch_example.py
```

**What it does:**
- Finds all .sud files in a folder
- Processes them in parallel using 4 threads
- Saves all output to a specified folder
- Shows progress and summary

**Usage:**
1. Edit the script to set your input and output folders
2. Adjust the number of threads if needed
3. Run the script

## Before Running Examples

1. **Install SUDUnarchiver:**
   ```bash
   cd ..
   pip install -r requirements.txt
   pip install -e .
   ```

2. **Build the Java library:**
   ```bash
   cd ..
   ./build_java.sh
   ```

3. **Update the paths** in the example scripts to point to your SUD files

## Customization

You can customize the examples by changing:

- `unpack_wav`: Extract WAV audio files (True/False)
- `unpack_csv`: Extract CSV sensor data (True/False)
- `unpack_xml`: Extract XML metadata (True/False)
- `unpack_clicks`: Extract click detection files (True/False)
- `unpack_mag`: Extract magnetometer data (True/False)
- `zero_pad`: Fill dropped samples with zeros (True/False)
- `save_folder`: Where to save extracted files (Path or None for same location)

## More Information

See the main README.md for complete documentation and API reference.
