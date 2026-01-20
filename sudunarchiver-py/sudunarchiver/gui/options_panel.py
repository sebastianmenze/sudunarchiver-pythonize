"""
Options panel for configuring SUD decompression options.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QSpinBox, QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt


class OptionsPanel(QWidget):
    """Widget for configuring decompression options."""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(10)

        # Data types group
        data_group = QGroupBox("Data Types to Extract")
        data_layout = QGridLayout(data_group)

        # WAV checkbox
        self.wav_checkbox = QCheckBox("WAV Files (Audio)")
        self.wav_checkbox.setChecked(True)
        self.wav_checkbox.setToolTip("Extract decompressed audio as WAV files")
        data_layout.addWidget(self.wav_checkbox, 0, 0)

        # Zero-pad checkbox (sub-option of WAV)
        self.zeropad_checkbox = QCheckBox("Zero-pad dropped samples")
        self.zeropad_checkbox.setChecked(False)
        self.zeropad_checkbox.setToolTip(
            "Fill gaps from dropped samples with zeros to maintain time consistency"
        )
        self.zeropad_checkbox.setEnabled(True)
        data_layout.addWidget(self.zeropad_checkbox, 0, 1)

        # CSV checkbox
        self.csv_checkbox = QCheckBox("CSV Files (Sensor Data)")
        self.csv_checkbox.setChecked(True)
        self.csv_checkbox.setToolTip(
            "Extract CSV files containing temperature and accelerometer data"
        )
        data_layout.addWidget(self.csv_checkbox, 1, 0)

        # XML checkbox
        self.xml_checkbox = QCheckBox("XML Files (Metadata)")
        self.xml_checkbox.setChecked(True)
        self.xml_checkbox.setToolTip("Extract XML metadata files")
        data_layout.addWidget(self.xml_checkbox, 1, 1)

        # Clicks checkbox
        self.clicks_checkbox = QCheckBox("Click Detection Files")
        self.clicks_checkbox.setChecked(False)
        self.clicks_checkbox.setToolTip("Extract click detection files")
        data_layout.addWidget(self.clicks_checkbox, 2, 0)

        # Mag/Accel checkbox
        self.mag_checkbox = QCheckBox("Magnetometer/Accelerometer")
        self.mag_checkbox.setChecked(False)
        self.mag_checkbox.setToolTip(
            "Extract magnetometer and accelerometer data files"
        )
        data_layout.addWidget(self.mag_checkbox, 2, 1)

        layout.addWidget(data_group)

        # Processing options group
        processing_group = QGroupBox("Processing Options")
        processing_layout = QVBoxLayout(processing_group)

        # Thread count
        thread_layout = QHBoxLayout()

        thread_label = QLabel("Number of threads:")
        thread_label.setToolTip(
            "Number of parallel threads for processing multiple files. "
            "Higher values may improve performance on multi-core systems."
        )
        thread_layout.addWidget(thread_label)

        self.thread_spinbox = QSpinBox()
        self.thread_spinbox.setMinimum(1)
        self.thread_spinbox.setMaximum(16)
        self.thread_spinbox.setValue(1)
        self.thread_spinbox.setToolTip(
            "Recommended: 1-4 threads. Higher values may not improve performance."
        )
        self.thread_spinbox.valueChanged.connect(self.on_thread_count_changed)
        thread_layout.addWidget(self.thread_spinbox)

        self.thread_warning_label = QLabel()
        self.thread_warning_label.setStyleSheet("color: orange;")
        self.thread_warning_label.setVisible(False)
        thread_layout.addWidget(self.thread_warning_label)

        thread_layout.addStretch()

        processing_layout.addLayout(thread_layout)

        layout.addWidget(processing_group)

        # Control buttons
        button_layout = QHBoxLayout()

        self.run_button = QPushButton("Run")
        self.run_button.setMinimumHeight(40)
        self.run_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.run_button.setToolTip("Start decompressing selected SUD files")
        button_layout.addWidget(self.run_button)

        self.stop_button = QPushButton("Stop")
        self.stop_button.setMinimumHeight(40)
        self.stop_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:pressed {
                background-color: #c41200;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
        """)
        self.stop_button.setToolTip("Stop processing")
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)

        layout.addLayout(button_layout)

        # Connect signals
        self.wav_checkbox.stateChanged.connect(self.on_wav_changed)

    def on_wav_changed(self, state):
        """Handle WAV checkbox state change."""
        # Enable/disable zero-pad option based on WAV selection
        self.zeropad_checkbox.setEnabled(state == Qt.CheckState.Checked.value)

    def on_thread_count_changed(self, value):
        """Handle thread count change."""
        if value > 8:
            self.thread_warning_label.setText("⚠ High thread count may not improve performance")
            self.thread_warning_label.setVisible(True)
        else:
            self.thread_warning_label.setVisible(False)

    def set_processing_state(self, processing: bool):
        """
        Update UI state based on processing status.

        Args:
            processing: True if processing, False otherwise
        """
        # Disable options during processing
        self.wav_checkbox.setEnabled(not processing)
        self.csv_checkbox.setEnabled(not processing)
        self.xml_checkbox.setEnabled(not processing)
        self.clicks_checkbox.setEnabled(not processing)
        self.mag_checkbox.setEnabled(not processing)
        self.zeropad_checkbox.setEnabled(not processing and self.wav_checkbox.isChecked())
        self.thread_spinbox.setEnabled(not processing)

        # Enable/disable run/stop buttons
        self.run_button.setEnabled(not processing)
        self.stop_button.setEnabled(processing)

    # Getters for option values
    def get_unpack_wav(self) -> bool:
        """Get WAV extraction setting."""
        return self.wav_checkbox.isChecked()

    def get_unpack_csv(self) -> bool:
        """Get CSV extraction setting."""
        return self.csv_checkbox.isChecked()

    def get_unpack_xml(self) -> bool:
        """Get XML extraction setting."""
        return self.xml_checkbox.isChecked()

    def get_unpack_clicks(self) -> bool:
        """Get clicks extraction setting."""
        return self.clicks_checkbox.isChecked()

    def get_unpack_mag(self) -> bool:
        """Get magnetometer extraction setting."""
        return self.mag_checkbox.isChecked()

    def get_zero_pad(self) -> bool:
        """Get zero-pad setting."""
        return self.zeropad_checkbox.isChecked() and self.wav_checkbox.isChecked()

    def get_threads(self) -> int:
        """Get thread count setting."""
        return self.thread_spinbox.value()
