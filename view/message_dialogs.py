# view/message_dialogs.py
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QApplication
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt

from view.image_utils import load_pixmap_scaled


class MessageDialog(QDialog):
    def __init__(self, title, message, is_error=True, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(350, 200)
        self.setStyleSheet("""
            QDialog {
                background-color: white;
                border: 1px solid #CCCCCC;
                border-radius: 8px;
            }
        """)
        self.init_ui(title, message, is_error)
        self.center_on_screen()

    def center_on_screen(self):
        """Center the dialog on the screen"""
        screen_geometry = QApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen_geometry.center())
        self.move(window_geometry.topLeft())

    def init_ui(self, title, message, is_error):
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(15)

        # Load icon
        icon_label = QLabel()
        try:
            if is_error:
                icon_pix = load_pixmap_scaled("error_icon.png", 40, 40)
                if not icon_pix.isNull():
                    icon_label.setPixmap(icon_pix)
                else:
                    icon_label.setText("❌")
                    icon_label.setFont(QFont("Arial", 20))
            else:
                icon_pix = load_pixmap_scaled("success_icon.png", 40, 40)
                if not icon_pix.isNull():
                    icon_label.setPixmap(icon_pix)
                else:
                    icon_label.setText("✅")
                    icon_label.setFont(QFont("Arial", 20))
        except:
            icon_label.setText("❌" if is_error else "✅")
            icon_label.setFont(QFont("Arial", 20))

        title_text = QLabel(title)
        title_text.setStyleSheet("""
            QLabel {
                color: #0B3558;
                font-weight: bold;
                font-size: 16px;
                background-color: transparent;
                border: none;
            }
        """)

        title_layout.addWidget(icon_label)
        title_layout.addWidget(title_text)
        title_layout.addStretch()

        # Message
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("""
            QLabel {
                color: #000000;
                font-size: 14px;
                background-color: transparent;
                border: none;
                padding: 10px 0;
            }
        """)
        message_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # OK button
        ok_button = QPushButton("OK")
        ok_button.setFixedHeight(40)
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #0A2E4D;
            }
            QPushButton:pressed {
                background-color: #092741;
            }
        """)
        ok_button.clicked.connect(self.accept)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addStretch()

        layout.addLayout(title_layout)
        layout.addWidget(message_label)
        layout.addStretch()
        layout.addLayout(button_layout)

        self.setLayout(layout)


def show_error_dialog(parent, title, message):
    """Show a custom error dialog"""
    dialog = MessageDialog(title, message, is_error=True, parent=parent)
    dialog.exec()

def show_success_dialog(parent, title, message):
    """Show a custom success dialog"""
    dialog = MessageDialog(title, message, is_error=False, parent=parent)
    dialog.exec()