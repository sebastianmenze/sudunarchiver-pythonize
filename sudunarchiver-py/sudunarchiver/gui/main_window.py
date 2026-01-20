"""
Main window for the SUDUnarchiver PyQt6 application.
"""

import sys
from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QApplication, QMessageBox, QSplitter
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QAction

from .file_selector import FileSelector
from .options_panel import OptionsPanel
from .progress_view import ProgressView
from ..core.sud_expander import SudExpander
from ..core.parameters import UnpackerParams


class MainWindow(QMainWindow):
    """Main application window for SUDUnarchiver."""

    def __init__(self):
        super().__init__()

        self.unpacker_params = UnpackerParams()
        self.processing = False

        self.init_ui()
        self.setup_connections()

    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("SUDUnarchiver - SUD File Decompression Tool")
        self.setMinimumSize(QSize(900, 700))

        # Set window icon
        icon_path = Path(__file__).parent.parent / "resources" / "icons" / "decompressing_whales_icon.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Create splitter for main content
        splitter = QSplitter(Qt.Orientation.Vertical)

        # File selector panel
        self.file_selector = FileSelector()
        splitter.addWidget(self.file_selector)

        # Options panel
        self.options_panel = OptionsPanel()
        splitter.addWidget(self.options_panel)

        # Progress view
        self.progress_view = ProgressView()
        splitter.addWidget(self.progress_view)

        # Set splitter sizes
        splitter.setSizes([200, 250, 250])

        main_layout.addWidget(splitter)

        # Create menu bar
        self.create_menus()

        # Status bar
        self.statusBar().showMessage("Ready")

    def create_menus(self):
        """Create menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.setStatusTip("Exit application")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.setStatusTip("About SUDUnarchiver")
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def setup_connections(self):
        """Set up signal-slot connections."""
        self.options_panel.run_button.clicked.connect(self.start_processing)
        self.options_panel.stop_button.clicked.connect(self.stop_processing)

    def start_processing(self):
        """Start processing SUD files."""
        # Get parameters from UI
        params = self.get_params_from_ui()

        # Validate parameters
        if not self.validate_params(params):
            return

        # Update UI state
        self.set_processing_state(True)

        # Start processing in progress view
        self.progress_view.start_processing(params)

    def stop_processing(self):
        """Stop processing SUD files."""
        self.progress_view.stop_processing()
        self.set_processing_state(False)

    def get_params_from_ui(self) -> UnpackerParams:
        """
        Get unpacker parameters from UI components.

        Returns:
            UnpackerParams object with current UI settings
        """
        params = UnpackerParams()

        # File selection
        params.sud_files = self.file_selector.get_selected_files()
        params.save_folder = self.file_selector.get_save_folder()
        params.sub_folder = self.file_selector.get_recursive()

        # Options
        params.unpack_wav = self.options_panel.get_unpack_wav()
        params.unpack_csv = self.options_panel.get_unpack_csv()
        params.unpack_xml = self.options_panel.get_unpack_xml()
        params.unpack_clicks = self.options_panel.get_unpack_clicks()
        params.unpack_mag = self.options_panel.get_unpack_mag()
        params.zero_pad = self.options_panel.get_zero_pad()
        params.n_threads = self.options_panel.get_threads()

        return params

    def validate_params(self, params: UnpackerParams) -> bool:
        """
        Validate unpacker parameters.

        Args:
            params: Parameters to validate

        Returns:
            True if valid, False otherwise
        """
        # Check if files are selected
        if not params.sud_files or len(params.sud_files) == 0:
            QMessageBox.warning(
                self,
                "No Files Selected",
                "Please select at least one SUD file or folder to process."
            )
            return False

        # Check if at least one data type is selected
        if not any([params.unpack_wav, params.unpack_csv, params.unpack_xml,
                    params.unpack_clicks, params.unpack_mag]):
            QMessageBox.warning(
                self,
                "No Data Types Selected",
                "Please select at least one type of data to extract "
                "(WAV, CSV, XML, Clicks, or Mag)."
            )
            return False

        # Check thread count
        if params.n_threads > 8:
            result = QMessageBox.question(
                self,
                "High Thread Count",
                f"You've selected {params.n_threads} threads. "
                "High thread counts may not improve performance and could "
                "cause system instability. Continue anyway?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if result == QMessageBox.StandardButton.No:
                return False

        return True

    def set_processing_state(self, processing: bool):
        """
        Update UI state based on processing status.

        Args:
            processing: True if processing, False otherwise
        """
        self.processing = processing

        # Disable/enable UI elements
        self.file_selector.setEnabled(not processing)
        self.options_panel.set_processing_state(processing)

        # Update status bar
        if processing:
            self.statusBar().showMessage("Processing SUD files...")
        else:
            self.statusBar().showMessage("Ready")

    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About SUDUnarchiver",
            "<h3>SUDUnarchiver</h3>"
            "<p>Version 1.0.0</p>"
            "<p>A Python utility for decompressing SUD files from "
            "SoundTrap autonomous recording units.</p>"
            "<p>This application provides fine-grained control over "
            "SUD file decompression, allowing you to extract specific "
            "data types and process multiple files in parallel.</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>Batch processing of multiple files</li>"
            "<li>Selective data extraction (WAV, CSV, XML, Clicks, Mag)</li>"
            "<li>Multi-threaded processing</li>"
            "<li>Cross-platform support</li>"
            "</ul>"
            "<p>Based on the PAMGuard X3 compression library.</p>"
            "<p>Licensed under GPL-3.0</p>"
        )

    def closeEvent(self, event):
        """Handle window close event."""
        if self.processing:
            result = QMessageBox.question(
                self,
                "Processing in Progress",
                "SUD file processing is currently in progress. "
                "Are you sure you want to quit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if result == QMessageBox.StandardButton.No:
                event.ignore()
                return

            # Stop processing
            self.stop_processing()

        # Shutdown JVM if it's running
        try:
            SudExpander.shutdown_jvm()
        except:
            pass

        event.accept()


def main():
    """Main entry point for the application."""
    app = QApplication(sys.argv)

    # Set application metadata
    app.setApplicationName("SUDUnarchiver")
    app.setOrganizationName("SoundNet")
    app.setApplicationVersion("1.0.0")

    # Create and show main window
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
