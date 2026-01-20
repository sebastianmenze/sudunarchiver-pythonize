"""
SUD file expander using JPype to interface with the PAMGuard X3 Java library.
"""

import os
from pathlib import Path
from typing import Callable, Optional
import jpype
import jpype.imports
from jpype.types import JClass

from .parameters import SudParams


class SudExpander:
    """
    Wrapper around the PAMGuard X3 SudFileExpander Java class.

    This class provides a Python interface to decompress SUD files using
    the X3 Java library via JPype.
    """

    _jvm_started = False
    _x3_jar_path = None

    @classmethod
    def initialize_jvm(cls, x3_jar_path: Optional[str] = None):
        """
        Initialize the Java Virtual Machine for JPype.

        Args:
            x3_jar_path: Path to the X3 JAR file. If None, will try to find it
                        in the sudunarchiver/lib directory.
        """
        if cls._jvm_started:
            return

        if x3_jar_path is None:
            # Try to find X3 jar in the package directory
            package_dir = Path(__file__).parent.parent
            lib_dir = package_dir / "lib"

            if lib_dir.exists():
                jar_files = list(lib_dir.glob("X3-*.jar"))
                if jar_files:
                    x3_jar_path = str(jar_files[0])

        if x3_jar_path is None:
            # Try to use the Maven compiled jar from the Java project
            maven_target = Path(__file__).parent.parent.parent.parent / "sudunarchiver" / "target"
            if maven_target.exists():
                jar_files = list(maven_target.glob("sudunarchiver-*.jar"))
                if jar_files:
                    x3_jar_path = str(jar_files[0])

        if x3_jar_path is None or not Path(x3_jar_path).exists():
            raise FileNotFoundError(
                f"Could not find X3 JAR file. Please provide the path to the X3 JAR file.\n"
                f"You can download it from: https://github.com/PAMGuard/x3/releases\n"
                f"Or build the Java project first using: cd sudunarchiver && mvn clean package"
            )

        cls._x3_jar_path = x3_jar_path

        # Start JVM
        jpype.startJVM(classpath=[x3_jar_path])
        cls._jvm_started = True
        print(f"JVM started with X3 library: {x3_jar_path}")

    @classmethod
    def shutdown_jvm(cls):
        """Shutdown the Java Virtual Machine."""
        if cls._jvm_started:
            jpype.shutdownJVM()
            cls._jvm_started = False

    def __init__(self, sud_file: Path, x3_jar_path: Optional[str] = None):
        """
        Initialize the SUD file expander.

        Args:
            sud_file: Path to the SUD file to decompress
            x3_jar_path: Optional path to the X3 JAR file
        """
        # Initialize JVM if not already done
        if not self._jvm_started:
            self.initialize_jvm(x3_jar_path)

        # Import Java classes
        from org.pamguard.x3.sud import SudFileExpander as JavaSudFileExpander
        from org.pamguard.x3.sud import SudParams as JavaSudParams
        from org.pamguard.x3.sud import SudAudioInputStream
        from java.io import File as JavaFile

        self.JavaSudFileExpander = JavaSudFileExpander
        self.JavaSudParams = JavaSudParams
        self.SudAudioInputStream = SudAudioInputStream
        self.JavaFile = JavaFile

        self.sud_file = Path(sud_file)
        if not self.sud_file.exists():
            raise FileNotFoundError(f"SUD file not found: {sud_file}")

        # Create Java File object and expander
        self.java_file = self.JavaFile(str(self.sud_file.absolute()))
        self.file_expander = self.JavaSudFileExpander(self.java_file)

        self.progress_callback: Optional[Callable[[int, int], None]] = None

    def set_params(self, params: SudParams):
        """
        Set the decompression parameters.

        Args:
            params: SudParams object with decompression options
        """
        sud_params = self.JavaSudParams()

        # Set what to enable and save
        sud_params.setSudEnable(
            params.unpack_wav,
            params.unpack_csv,
            params.unpack_clicks,
            params.unpack_mag
        )

        sud_params.setFileSave(
            params.unpack_wav,
            params.unpack_csv,
            params.unpack_xml,
            params.unpack_clicks,
            params.unpack_mag
        )

        sud_params.setSudFilePath(str(self.sud_file.absolute()))

        if params.save_folder:
            sud_params.saveFolder = str(Path(params.save_folder).absolute())
        else:
            sud_params.saveFolder = None

        sud_params.zeroPad = params.zero_pad

        self.file_expander.setSudParams(sud_params)

    def map_file(self) -> tuple[object, Path]:
        """
        Create or load a map file for the SUD file.

        Returns:
            Tuple of (SudFileMap object, Path to .sudx file)
        """
        sudx_file = Path(str(self.sud_file.absolute()) + "x")

        if sudx_file.exists():
            # Load existing map
            file_map = self.SudAudioInputStream.loadSudMap(self.JavaFile(str(sudx_file)))

            if file_map is None:
                # Old format, recreate
                file_map = self.SudAudioInputStream.mapSudFile(self.file_expander, None, True)
                self.SudAudioInputStream.saveSudMap(file_map, self.JavaFile(str(sudx_file)))
        else:
            # Create new map
            file_map = self.SudAudioInputStream.mapSudFile(self.file_expander, None, True)
            try:
                self.SudAudioInputStream.saveSudMap(file_map, self.JavaFile(str(sudx_file)))
            except Exception as e:
                print(f"Warning: Could not save map file (possibly read-only drive): {e}")

        return file_map, sudx_file

    def add_progress_listener(self, callback: Callable[[int, object], None]):
        """
        Add a progress listener callback.

        Args:
            callback: Function that takes (chunk_id, sud_chunk) as arguments
        """
        # Create a Java listener using JPype's JProxy
        from org.pamguard.x3.sud import SudFileListener

        class PythonSudFileListener(SudFileListener):
            def __init__(self, py_callback):
                super().__init__()
                self.py_callback = py_callback

            def newChunk(self, chunk_id, sud_chunk):
                self.py_callback(chunk_id, sud_chunk)

        listener = PythonSudFileListener(callback)
        self.file_expander.addSudFileListener(listener)

    def process_file(self) -> bool:
        """
        Process the SUD file and extract data according to the parameters.

        Returns:
            True if successful, False otherwise
        """
        try:
            # Map the file first
            file_map, sudx_path = self.map_file()

            # Get input stream and close it after mapping
            sud_input_stream = self.file_expander.getSudInputStream()
            if sud_input_stream:
                sud_input_stream.close()

            # Process the file
            self.file_expander.processFile()

            return True
        except Exception as e:
            print(f"Error processing SUD file: {e}")
            import traceback
            traceback.print_exc()
            return False


def decompress_sud_file(
    sud_file: Path,
    save_folder: Optional[Path] = None,
    unpack_wav: bool = True,
    unpack_csv: bool = True,
    unpack_xml: bool = True,
    unpack_clicks: bool = False,
    unpack_mag: bool = False,
    zero_pad: bool = False,
    x3_jar_path: Optional[str] = None,
    progress_callback: Optional[Callable[[int, int], None]] = None
) -> bool:
    """
    Convenience function to decompress a single SUD file.

    Args:
        sud_file: Path to the SUD file
        save_folder: Optional folder to save extracted files
        unpack_wav: Extract WAV audio files
        unpack_csv: Extract CSV metadata
        unpack_xml: Extract XML metadata
        unpack_clicks: Extract click detection files
        unpack_mag: Extract magnetometer/accelerometer files
        zero_pad: Fill dropped samples in audio
        x3_jar_path: Optional path to X3 JAR file
        progress_callback: Optional callback for progress updates

    Returns:
        True if successful, False otherwise
    """
    params = SudParams(
        sud_file_path=str(sud_file),
        save_folder=str(save_folder) if save_folder else None,
        unpack_wav=unpack_wav,
        unpack_csv=unpack_csv,
        unpack_xml=unpack_xml,
        unpack_clicks=unpack_clicks,
        unpack_mag=unpack_mag,
        zero_pad=zero_pad
    )

    expander = SudExpander(sud_file, x3_jar_path)
    expander.set_params(params)

    if progress_callback:
        expander.add_progress_listener(lambda chunk_id, chunk: progress_callback(chunk_id, chunk))

    return expander.process_file()
