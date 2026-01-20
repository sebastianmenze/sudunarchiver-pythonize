"""
Progress view for tracking SUD file decompression progress.
"""

import traceback
from pathlib import Path
from typing import List, Optional
from queue import Queue
from threading import Lock

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar,
    QGroupBox, QTreeWidget, QTreeWidgetItem, QPushButton
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor

from ..core.sud_expander import SudExpander
from ..core.parameters import UnpackerParams, SudParams


class ProcessingThread(QThread):
    """Thread for processing a single SUD file."""

    progress_update = pyqtSignal(int, int)  # current, total
    status_update = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)  # success, message

    def __init__(self, sud_file: Path, params: UnpackerParams):
        super().__init__()
        self.sud_file = sud_file
        self.params = params
        self._stop_requested = False
        self.chunk_count = 0
        self.total_chunks = 0

    def run(self):
        """Process the SUD file."""
        try:
            # Create SUD parameters
            sud_params = SudParams(
                sud_file_path=str(self.sud_file),
                save_folder=str(self.params.save_folder) if self.params.save_folder else None,
                unpack_wav=self.params.unpack_wav,
                unpack_csv=self.params.unpack_csv,
                unpack_xml=self.params.unpack_xml,
                unpack_clicks=self.params.unpack_clicks,
                unpack_mag=self.params.unpack_mag,
                zero_pad=self.params.zero_pad
            )

            # Create expander
            self.status_update.emit(f"Opening {self.sud_file.name}")
            expander = SudExpander(self.sud_file)
            expander.set_params(sud_params)

            # Add progress listener
            def on_chunk(chunk_id, chunk):
                if self._stop_requested:
                    return
                self.chunk_count += 1
                if self.chunk_count % 10 == 0:  # Update every 10 chunks
                    self.progress_update.emit(self.chunk_count, self.total_chunks)

            expander.add_progress_listener(on_chunk)

            # Map the file to get total chunks
            self.status_update.emit(f"Mapping {self.sud_file.name}")
            file_map, _ = expander.map_file()
            self.total_chunks = file_map.chunkHeaderMap.size() if hasattr(file_map, 'chunkHeaderMap') else 0

            if self._stop_requested:
                self.finished_signal.emit(False, "Cancelled")
                return

            # Process the file
            self.status_update.emit(f"Processing {self.sud_file.name}")
            success = expander.process_file()

            if success and not self._stop_requested:
                self.progress_update.emit(self.total_chunks, self.total_chunks)
                self.finished_signal.emit(True, "Complete")
            elif self._stop_requested:
                self.finished_signal.emit(False, "Cancelled")
            else:
                self.finished_signal.emit(False, "Failed")

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(f"Processing error for {self.sud_file}: {error_msg}")
            traceback.print_exc()
            self.finished_signal.emit(False, error_msg)

    def stop(self):
        """Request the thread to stop."""
        self._stop_requested = True


class ProgressView(QWidget):
    """Widget for displaying processing progress."""

    def __init__(self):
        super().__init__()

        self.params: Optional[UnpackerParams] = None
        self.file_queue: Queue = Queue()
        self.active_threads: List[ProcessingThread] = []
        self.completed_count = 0
        self.total_count = 0
        self.thread_lock = Lock()

        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(10)

        # Progress group
        progress_group = QGroupBox("Processing Progress")
        progress_layout = QVBoxLayout(progress_group)

        # Overall progress
        overall_layout = QHBoxLayout()
        overall_layout.addWidget(QLabel("Overall:"))

        self.overall_progress = QProgressBar()
        self.overall_progress.setTextVisible(True)
        self.overall_progress.setFormat("%v / %m files (%p%)")
        overall_layout.addWidget(self.overall_progress)

        progress_layout.addLayout(overall_layout)

        # Task tree
        self.task_tree = QTreeWidget()
        self.task_tree.setHeaderLabels(["File", "Status", "Progress"])
        self.task_tree.setColumnWidth(0, 400)
        self.task_tree.setColumnWidth(1, 100)
        self.task_tree.setColumnWidth(2, 200)
        self.task_tree.setAlternatingRowColors(True)
        progress_layout.addWidget(self.task_tree)

        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: gray;")
        progress_layout.addWidget(self.status_label)

        # Open output button
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.open_output_btn = QPushButton("Open Output Folder")
        self.open_output_btn.setEnabled(False)
        self.open_output_btn.clicked.connect(self.open_output_folder)
        button_layout.addWidget(self.open_output_btn)

        progress_layout.addLayout(button_layout)

        layout.addWidget(progress_group)

    def start_processing(self, params: UnpackerParams):
        """
        Start processing SUD files.

        Args:
            params: Processing parameters
        """
        self.params = params
        self.completed_count = 0
        self.total_count = len(params.sud_files)

        # Clear previous tasks
        self.task_tree.clear()
        self.active_threads.clear()

        # Initialize overall progress
        self.overall_progress.setMaximum(self.total_count)
        self.overall_progress.setValue(0)

        # Add files to queue
        for sud_file in params.sud_files:
            self.file_queue.put(sud_file)

        # Add all files to tree
        for sud_file in params.sud_files:
            self.add_task_item(sud_file)

        # Start worker threads
        num_threads = min(params.n_threads, self.total_count)
        for _ in range(num_threads):
            self.start_next_file()

        self.status_label.setText(f"Processing {self.total_count} file(s) with {num_threads} thread(s)...")
        self.status_label.setStyleSheet("color: blue;")
        self.open_output_btn.setEnabled(False)

    def start_next_file(self):
        """Start processing the next file in the queue."""
        if self.file_queue.empty():
            return

        sud_file = self.file_queue.get()

        # Create and start thread
        thread = ProcessingThread(sud_file, self.params)
        thread.progress_update.connect(lambda c, t: self.update_task_progress(sud_file, c, t))
        thread.status_update.connect(lambda s: self.update_task_status(sud_file, s))
        thread.finished_signal.connect(lambda success, msg: self.on_task_finished(sud_file, success, msg))

        with self.thread_lock:
            self.active_threads.append(thread)

        # Update task status
        self.update_task_status(sud_file, "Starting...")

        thread.start()

    def add_task_item(self, sud_file: Path):
        """
        Add a task item to the tree.

        Args:
            sud_file: SUD file path
        """
        item = QTreeWidgetItem(self.task_tree)
        item.setText(0, str(sud_file))
        item.setText(1, "Pending")
        item.setText(2, "0%")
        item.setData(0, Qt.ItemDataRole.UserRole, sud_file)

        # Set color
        item.setForeground(1, QColor("gray"))

    def find_task_item(self, sud_file: Path) -> Optional[QTreeWidgetItem]:
        """
        Find a task item by file path.

        Args:
            sud_file: SUD file path

        Returns:
            Tree widget item or None
        """
        root = self.task_tree.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            if item.data(0, Qt.ItemDataRole.UserRole) == sud_file:
                return item
        return None

    def update_task_status(self, sud_file: Path, status: str):
        """
        Update task status.

        Args:
            sud_file: SUD file path
            status: Status message
        """
        item = self.find_task_item(sud_file)
        if item:
            item.setText(1, status)

    def update_task_progress(self, sud_file: Path, current: int, total: int):
        """
        Update task progress.

        Args:
            sud_file: SUD file path
            current: Current progress
            total: Total progress
        """
        item = self.find_task_item(sud_file)
        if item and total > 0:
            percentage = int((current / total) * 100)
            item.setText(2, f"{percentage}%")

    def on_task_finished(self, sud_file: Path, success: bool, message: str):
        """
        Handle task completion.

        Args:
            sud_file: SUD file path
            success: Whether the task succeeded
            message: Status message
        """
        # Update task item
        item = self.find_task_item(sud_file)
        if item:
            item.setText(1, message)
            item.setText(2, "100%" if success else "-")

            if success:
                item.setForeground(1, QColor("green"))
            elif message == "Cancelled":
                item.setForeground(1, QColor("orange"))
            else:
                item.setForeground(1, QColor("red"))

        # Update overall progress
        self.completed_count += 1
        self.overall_progress.setValue(self.completed_count)

        # Remove thread from active threads
        with self.thread_lock:
            self.active_threads = [t for t in self.active_threads if t.sud_file != sud_file]

        # Start next file or finish
        if not self.file_queue.empty():
            self.start_next_file()
        elif len(self.active_threads) == 0:
            # All done
            self.on_all_finished()

    def on_all_finished(self):
        """Called when all processing is complete."""
        self.status_label.setText(f"Complete! Processed {self.completed_count} of {self.total_count} file(s)")
        self.status_label.setStyleSheet("color: green;")
        self.open_output_btn.setEnabled(True)

    def stop_processing(self):
        """Stop all processing threads."""
        with self.thread_lock:
            for thread in self.active_threads:
                thread.stop()

        # Clear queue
        while not self.file_queue.empty():
            try:
                self.file_queue.get_nowait()
            except:
                break

        self.status_label.setText("Stopped")
        self.status_label.setStyleSheet("color: orange;")

    def open_output_folder(self):
        """Open the output folder in file explorer."""
        if self.params and self.params.save_folder:
            import subprocess
            import sys

            folder = self.params.save_folder

            try:
                if sys.platform == 'win32':
                    subprocess.run(['explorer', str(folder)])
                elif sys.platform == 'darwin':
                    subprocess.run(['open', str(folder)])
                else:
                    subprocess.run(['xdg-open', str(folder)])
            except Exception as e:
                print(f"Error opening folder: {e}")
