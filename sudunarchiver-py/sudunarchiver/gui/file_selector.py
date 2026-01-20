"""
File selector component for selecting SUD files and folders.
"""

from pathlib import Path
from typing import List, Optional

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QLineEdit, QCheckBox, QGroupBox, QListWidget,
    QListWidgetItem, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal


class FolderScanThread(QThread):
    """Thread for scanning folders for SUD files."""

    files_found = pyqtSignal(list)
    scan_complete = pyqtSignal()

    def __init__(self, folder: Path, recursive: bool):
        super().__init__()
        self.folder = folder
        self.recursive = recursive

    def run(self):
        """Scan folder for SUD files."""
        sud_files = []

        if self.recursive:
            # Recursive search
            sud_files = list(self.folder.rglob("*.sud"))
        else:
            # Non-recursive search
            sud_files = list(self.folder.glob("*.sud"))

        # Sort by name
        sud_files.sort()

        self.files_found.emit(sud_files)
        self.scan_complete.emit()


class FileSelector(QWidget):
    """Widget for selecting SUD files and folders."""

    def __init__(self):
        super().__init__()

        self.selected_files: List[Path] = []
        self.save_folder: Optional[Path] = None
        self.scan_thread: Optional[FolderScanThread] = None

        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(10)

        # File selection group
        file_group = QGroupBox("File Selection")
        file_layout = QVBoxLayout(file_group)

        # File selection buttons
        button_layout = QHBoxLayout()

        self.select_files_btn = QPushButton("Select Files...")
        self.select_files_btn.setToolTip("Select individual SUD files")
        self.select_files_btn.clicked.connect(self.select_files)
        button_layout.addWidget(self.select_files_btn)

        self.select_folder_btn = QPushButton("Select Folder...")
        self.select_folder_btn.setToolTip("Select a folder containing SUD files")
        self.select_folder_btn.clicked.connect(self.select_folder)
        button_layout.addWidget(self.select_folder_btn)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setToolTip("Clear selected files")
        self.clear_btn.clicked.connect(self.clear_selection)
        button_layout.addWidget(self.clear_btn)

        file_layout.addLayout(button_layout)

        # Recursive checkbox
        self.recursive_checkbox = QCheckBox("Include sub-folders")
        self.recursive_checkbox.setChecked(False)
        self.recursive_checkbox.setToolTip(
            "When selecting a folder, also search sub-folders for SUD files"
        )
        file_layout.addWidget(self.recursive_checkbox)

        # Progress bar for folder scanning
        self.scan_progress = QProgressBar()
        self.scan_progress.setVisible(False)
        self.scan_progress.setRange(0, 0)  # Indeterminate
        self.scan_progress.setTextVisible(True)
        self.scan_progress.setFormat("Scanning folder for SUD files...")
        file_layout.addWidget(self.scan_progress)

        # Selected files list
        self.file_list = QListWidget()
        self.file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        self.file_list.setToolTip("Selected SUD files to process")
        file_layout.addWidget(self.file_list)

        # File count label
        self.file_count_label = QLabel("No files selected")
        self.file_count_label.setStyleSheet("color: gray;")
        file_layout.addWidget(self.file_count_label)

        layout.addWidget(file_group)

        # Output folder group
        output_group = QGroupBox("Output Location")
        output_layout = QVBoxLayout(output_group)

        output_help = QLabel(
            "Leave empty to save extracted files in the same folder as each SUD file"
        )
        output_help.setStyleSheet("color: gray; font-size: 10px;")
        output_help.setWordWrap(True)
        output_layout.addWidget(output_help)

        output_folder_layout = QHBoxLayout()

        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setPlaceholderText("Same folder as SUD file")
        self.output_folder_edit.setReadOnly(True)
        output_folder_layout.addWidget(self.output_folder_edit)

        self.select_output_btn = QPushButton("Browse...")
        self.select_output_btn.clicked.connect(self.select_output_folder)
        output_folder_layout.addWidget(self.select_output_btn)

        self.clear_output_btn = QPushButton("Clear")
        self.clear_output_btn.clicked.connect(self.clear_output_folder)
        output_folder_layout.addWidget(self.clear_output_btn)

        output_layout.addLayout(output_folder_layout)

        layout.addWidget(output_group)

    def select_files(self):
        """Open file dialog to select SUD files."""
        file_dialog = QFileDialog(self)
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        file_dialog.setNameFilter("SUD Files (*.sud);;All Files (*)")

        if file_dialog.exec():
            file_paths = file_dialog.selectedFiles()
            self.add_files([Path(f) for f in file_paths])

    def select_folder(self):
        """Open folder dialog to select a folder containing SUD files."""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Folder Containing SUD Files"
        )

        if folder:
            self.scan_folder(Path(folder))

    def scan_folder(self, folder: Path):
        """
        Scan a folder for SUD files.

        Args:
            folder: Path to folder to scan
        """
        # Show progress bar
        self.scan_progress.setVisible(True)
        self.select_files_btn.setEnabled(False)
        self.select_folder_btn.setEnabled(False)

        # Create and start scan thread
        self.scan_thread = FolderScanThread(
            folder,
            self.recursive_checkbox.isChecked()
        )
        self.scan_thread.files_found.connect(self.add_files)
        self.scan_thread.scan_complete.connect(self.scan_complete)
        self.scan_thread.start()

    def scan_complete(self):
        """Called when folder scan is complete."""
        self.scan_progress.setVisible(False)
        self.select_files_btn.setEnabled(True)
        self.select_folder_btn.setEnabled(True)

    def add_files(self, files: List[Path]):
        """
        Add files to the selection list.

        Args:
            files: List of file paths to add
        """
        for file in files:
            if file not in self.selected_files:
                self.selected_files.append(file)
                item = QListWidgetItem(str(file))
                item.setData(Qt.ItemDataRole.UserRole, file)
                self.file_list.addItem(item)

        self.update_file_count()

    def clear_selection(self):
        """Clear all selected files."""
        self.selected_files.clear()
        self.file_list.clear()
        self.update_file_count()

    def select_output_folder(self):
        """Select output folder for extracted files."""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder"
        )

        if folder:
            self.save_folder = Path(folder)
            self.output_folder_edit.setText(str(self.save_folder))

    def clear_output_folder(self):
        """Clear output folder selection."""
        self.save_folder = None
        self.output_folder_edit.clear()

    def update_file_count(self):
        """Update the file count label."""
        count = len(self.selected_files)
        if count == 0:
            self.file_count_label.setText("No files selected")
            self.file_count_label.setStyleSheet("color: gray;")
        elif count == 1:
            self.file_count_label.setText("1 file selected")
            self.file_count_label.setStyleSheet("color: green;")
        else:
            self.file_count_label.setText(f"{count} files selected")
            self.file_count_label.setStyleSheet("color: green;")

    def get_selected_files(self) -> List[Path]:
        """
        Get the list of selected files.

        Returns:
            List of selected file paths
        """
        return self.selected_files.copy()

    def get_save_folder(self) -> Optional[Path]:
        """
        Get the selected save folder.

        Returns:
            Save folder path or None
        """
        return self.save_folder

    def get_recursive(self) -> bool:
        """
        Get the recursive folder scan setting.

        Returns:
            True if recursive scanning is enabled
        """
        return self.recursive_checkbox.isChecked()
