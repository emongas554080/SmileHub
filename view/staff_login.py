# view/staff_login.py
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QLineEdit,
    QPushButton, QMessageBox, QApplication, QDialog
)
from PyQt6.QtGui import QFont, QPixmap, QIcon, QIntValidator, QPalette, QBrush
from PyQt6.QtCore import Qt, QDate, QSize, pyqtSignal
import os
import sys

# Import image utilities from the same directory
try:
    from .image_utils import get_image_path, load_icon, load_pixmap, load_pixmap_scaled
    IMAGE_UTILS_AVAILABLE = True
except ImportError:
    print("⚠️ image_utils not available in staff_login")
    IMAGE_UTILS_AVAILABLE = False


# ==================== CUSTOM MESSAGE DIALOGS ====================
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

        # Load icon using image_utils
        icon_label = QLabel()
        try:
            if is_error:
                icon_path = get_image_path("error_icon.png") if IMAGE_UTILS_AVAILABLE else None
                if icon_path and os.path.exists(icon_path):
                    icon_pix = QPixmap(icon_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio,
                                                         Qt.TransformationMode.SmoothTransformation)
                    icon_label.setPixmap(icon_pix)
                else:
                    icon_label.setText("❌")
                    icon_label.setFont(QFont("Arial", 20))
            else:
                icon_path = get_image_path("success_icon.png") if IMAGE_UTILS_AVAILABLE else None
                if icon_path and os.path.exists(icon_path):
                    icon_pix = QPixmap(icon_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio,
                                                         Qt.TransformationMode.SmoothTransformation)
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


# ==================== STAFF LOGIN VIEW ====================
class StaffLoginView(QWidget):
    """View for staff login (Desktop version - No Signup)"""

    # Signals
    login_attempted = pyqtSignal(str, str)  # email, password
    back_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Staff Login - Smile Hub")
        self.setFixedSize(1000, 600)
        self.setStyleSheet("""
            background-color: white;
            font-family: Arial;
        """)
        self.init_ui()

    def center_on_screen(self):
        """Center the window on the screen"""
        screen_geometry = QApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen_geometry.center())
        self.move(window_geometry.topLeft())

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Left side - Logo and Welcome
        left_frame = QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background-color: #0B3558;
                border: none;
            }
            QLabel {
                color: white;
                background-color: transparent;
                border: none;
            }
        """)
        left_frame.setFixedWidth(400)

        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setSpacing(30)

        # Logo - UPDATED with image_utils
        logo_label = QLabel()
        try:
            logo_path = get_image_path("logo.png") if IMAGE_UTILS_AVAILABLE else None
            if logo_path and os.path.exists(logo_path):
                logo_pix = QPixmap(logo_path).scaled(
                    100, 100, Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                logo_label.setPixmap(logo_pix)
            else:
                # Fallback to emoji
                logo_label.setText("👥")
                logo_label.setFont(QFont("Arial", 40))
        except Exception as e:
            print(f"Error loading logo: {e}")
            logo_label.setText("👥")
            logo_label.setFont(QFont("Arial", 40))

        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        welcome_label = QLabel("Staff Access")
        welcome_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setStyleSheet("background-color: transparent; border: none;")

        subtitle = QLabel("Please login with your staff credentials")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("background-color: transparent; border: none;")

        left_layout.addWidget(logo_label)
        left_layout.addWidget(welcome_label)
        left_layout.addWidget(subtitle)
        left_layout.addStretch()
        left_frame.setLayout(left_layout)

        # Right side - Login Form
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: none;
            }
            QLabel {
                background-color: transparent;
                border: none;
            }
        """)

        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.setSpacing(20)

        # Login Frame with Border
        login_frame = QFrame()
        login_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
                border-radius: 15px;
            }
            QLabel {
                color: #333333;
                background-color: transparent;
                border: none;
            }
        """)
        login_frame.setFixedSize(400, 380)

        login_layout = QVBoxLayout()
        login_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_layout.setSpacing(20)
        login_layout.setContentsMargins(40, 40, 40, 40)

        # Title with NO BORDER
        title = QLabel("Staff Login")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: #0B3558;
                background-color: transparent;
                border: none;
                padding: 0;
                margin: 0;
            }
        """)

        # Form fields with grey background
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.email_input.setFixedHeight(45)
        self.email_input.setStyleSheet("""
            QLineEdit {
                background-color: #E8E8E8;
                border: 1px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 14px;
                color: #333333;
            }
            QLineEdit:focus {
                background-color: #F5F5F5;
                border: 1px solid #0B3558;
            }
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        # Password field with eye icon INSIDE
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setFixedHeight(45)

        # Create a custom style for password field with right padding for eye icon
        password_style = """
            QLineEdit {
                background-color: #E8E8E8;
                border: 1px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 45px 0 15px;
                font-size: 14px;
                color: #333333;
            }
            QLineEdit:focus {
                background-color: #F5F5F5;
                border: 1px solid #0B3558;
            }
            QLineEdit::placeholder {
                color: #666666;
            }
        """
        self.password_input.setStyleSheet(password_style)

        # Eye icon button INSIDE the password field - UPDATED with image_utils
        self.eye_button = QPushButton()
        self.eye_button.setFixedSize(30, 30)
        self.eye_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 0;
                margin: 0;
            }
            QPushButton:hover {
                background-color: #D8D8D8;
                border-radius: 4px;
            }
        """)

        # Set eye icon images using image_utils
        try:
            if IMAGE_UTILS_AVAILABLE:
                eye_open_icon = load_icon("eye_open.png")
                eye_closed_icon = load_icon("eye_closed.png")

                # Initially, password is hidden, so show closed eye icon
                if not eye_closed_icon.isNull():
                    self.eye_button.setIcon(eye_closed_icon)
                    self.eye_button.setIconSize(QSize(20, 20))
                else:
                    self.eye_button.setText("Show")
                    self.eye_button.setFont(QFont("Arial", 9))
            else:
                self.eye_button.setText("Show")
                self.eye_button.setFont(QFont("Arial", 9))
        except:
            # Fallback if images not found
            self.eye_button.setText("Show")
            self.eye_button.setFont(QFont("Arial", 9))

        self.eye_button.clicked.connect(self.toggle_password_visibility)

        # Set the eye button as a child of the password input
        self.eye_button.setParent(self.password_input)
        # Position the eye button in the right side of the password field
        self.eye_button.move(self.password_input.width() - 40, 7)

        login_button = QPushButton("Login")
        login_button.setFixedHeight(45)
        login_button.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #0A2E4D;
            }
            QPushButton:pressed {
                background-color: #092741;
            }
        """)
        login_button.clicked.connect(self.attempt_login)

        # Note for staff (no signup option - desktop only)
        note_label = QLabel("Note: Staff accounts are created by administrator only")
        note_label.setFont(QFont("Arial", 9))
        note_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note_label.setStyleSheet("color: #999999; background-color: transparent; border: none;")

        login_layout.addWidget(title)
        login_layout.addWidget(self.email_input)
        login_layout.addWidget(self.password_input)
        login_layout.addWidget(login_button)
        login_layout.addWidget(note_label)

        login_frame.setLayout(login_layout)

        # Back button
        back_button = QPushButton("← Back to Role Selection")
        back_button.setStyleSheet("""
            QPushButton {
                color: #0B3558;
                background: transparent;
                border: none;
                font-weight: bold;
                text-decoration: underline;
            }
            QPushButton:hover {
                color: #092741;
            }
        """)
        back_button.clicked.connect(self.back_to_main)

        right_layout.addWidget(login_frame)
        right_layout.addWidget(back_button)
        right_frame.setLayout(right_layout)

        layout.addWidget(left_frame)
        layout.addWidget(right_frame)
        self.setLayout(layout)

        # Update eye button position when window is shown
        self.password_input.resizeEvent = self.update_eye_button_position

    def update_eye_button_position(self, event):
        """Update eye button position when password field is resized"""
        # Position the eye button in the right side of the password field
        self.eye_button.move(self.password_input.width() - 40, 7)
        if event:
            super().resizeEvent(event)

    def toggle_password_visibility(self):
        """Toggle password visibility with CORRECT eye icon positioning"""
        try:
            if IMAGE_UTILS_AVAILABLE:
                eye_open_icon = load_icon("eye_open.png")
                eye_closed_icon = load_icon("eye_closed.png")

                if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
                    # Show password, show open eye
                    self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
                    if not eye_open_icon.isNull():
                        self.eye_button.setIcon(eye_open_icon)
                        self.eye_button.setText("")
                    else:
                        self.eye_button.setText("Hide")
                else:
                    # Hide password, show closed eye
                    self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
                    if not eye_closed_icon.isNull():
                        self.eye_button.setIcon(eye_closed_icon)
                        self.eye_button.setText("")
                    else:
                        self.eye_button.setText("Show")
            else:
                # Fallback if image_utils not available
                if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
                    # Show password
                    self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
                    self.eye_button.setText("Hide")
                else:
                    # Hide password
                    self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
                    self.eye_button.setText("Show")
        except:
            # Fallback on any error
            if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
                self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
                self.eye_button.setText("Hide")
            else:
                self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
                self.eye_button.setText("Show")

    def attempt_login(self):
        """Emit login signal"""
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email or not password:
            self.show_error("Error", "Please fill in all fields")
            return

        self.login_attempted.emit(email, password)

    def back_to_main(self):
        """Emit back signal"""
        self.back_requested.emit()

    def show_error(self, title, message):
        """Show error dialog"""
        dialog = MessageDialog(title, message, is_error=True, parent=self)
        dialog.exec()

    def show_success(self, title, message):
        """Show success dialog"""
        dialog = MessageDialog(title, message, is_error=False, parent=self)
        dialog.exec()

    def clear_form(self):
        """Clear the login form"""
        self.email_input.clear()
        self.password_input.clear()