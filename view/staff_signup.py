# view/staff_signup.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox, QApplication, QDialog, QComboBox
)
from PyQt6.QtGui import QFont, QPixmap, QIntValidator
from PyQt6.QtCore import Qt, pyqtSignal
import os
import sys
import re

# Import image utilities
try:
    from .image_utils import get_image_path, load_pixmap_scaled

    IMAGE_UTILS_AVAILABLE = True
except ImportError:
    print("⚠️ image_utils not available")
    IMAGE_UTILS_AVAILABLE = False


class StaffSignupView(QWidget):
    """Signup view for staff"""

    signup_attempted = pyqtSignal(dict)  # user_data
    login_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Staff Sign Up - Smile Hub")
        self.setFixedSize(550, 650)
        self.center_on_screen()
        self.setup_ui()

    def center_on_screen(self):
        """Center window on screen"""
        screen_geometry = QApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen_geometry.center())
        self.move(window_geometry.topLeft())

    def setup_ui(self):
        """Setup the signup UI"""
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll area for signup form
        scroll_area = QFrame()
        scroll_area.setStyleSheet("background-color: #D2D4DA;")
        scroll_layout = QVBoxLayout(scroll_area)
        scroll_layout.setContentsMargins(50, 30, 50, 30)
        scroll_layout.setSpacing(0)
        scroll_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Signup Card
        signup_card = QFrame()
        signup_card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
                border: none;
            }
        """)
        signup_card.setFixedWidth(450)

        card_layout = QVBoxLayout(signup_card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(15)

        # Logo
        logo_label = QLabel()
        try:
            if IMAGE_UTILS_AVAILABLE:
                logo_path = get_image_path("logo.png")
                if logo_path and os.path.exists(logo_path):
                    pixmap = load_pixmap_scaled(logo_path, 50, 50)
                    if not pixmap.isNull():
                        logo_label.setPixmap(pixmap)
                    else:
                        logo_label.setText("🦷")
                        logo_label.setFont(QFont("Arial", 35))
                else:
                    logo_label.setText("🦷")
                    logo_label.setFont(QFont("Arial", 35))
            else:
                logo_label.setText("🦷")
                logo_label.setFont(QFont("Arial", 35))
        except:
            logo_label.setText("🦷")
            logo_label.setFont(QFont("Arial", 35))

        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("border: none; background-color: transparent;")

        # Title
        title_label = QLabel("Create Account")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #0B3558;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Subtitle
        subtitle_label = QLabel("Join Smile Hub as a staff member")
        subtitle_label.setFont(QFont("Arial", 10))
        subtitle_label.setStyleSheet("color: #0B3558; margin-bottom: 10px;")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Full Name field
        name_label = QLabel("Full Name")
        name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558;")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter your full name")
        self.name_input.setFixedHeight(40)
        self.name_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        # Email field
        email_label = QLabel("Email Address")
        email_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558;")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email")
        self.email_input.setFixedHeight(40)
        self.email_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        # Phone field
        phone_label = QLabel("Phone Number")
        phone_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        phone_label.setStyleSheet("color: #0B3558;")

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Enter your phone number")
        self.phone_input.setFixedHeight(40)
        self.phone_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        # Age and Sex in one row
        age_sex_layout = QHBoxLayout()
        age_sex_layout.setSpacing(15)

        # Age field
        age_layout = QVBoxLayout()
        age_label = QLabel("Age")
        age_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        age_label.setStyleSheet("color: #0B3558;")

        self.age_input = QLineEdit()
        self.age_input.setPlaceholderText("Age")
        self.age_input.setFixedHeight(40)
        self.age_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)
        self.age_input.setValidator(QIntValidator(1, 120))

        age_layout.addWidget(age_label)
        age_layout.addWidget(self.age_input)

        # Sex field
        sex_layout = QVBoxLayout()
        sex_label = QLabel("Sex")
        sex_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        sex_label.setStyleSheet("color: #0B3558;")

        self.sex_combo = QComboBox()
        self.sex_combo.addItems(["Select", "Female", "Male", "Other", "Prefer not to say"])
        self.sex_combo.setCurrentIndex(0)
        self.sex_combo.setFixedHeight(40)
        self.sex_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 10px;
                font-size: 11px;
                color: #000000;
            }
            QComboBox:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #000000;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                selection-background-color: #0B3558;
                selection-color: white;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        sex_layout.addWidget(sex_label)
        sex_layout.addWidget(self.sex_combo)

        age_sex_layout.addLayout(age_layout)
        age_sex_layout.addLayout(sex_layout)

        # Password field
        password_label = QLabel("Password")
        password_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        password_label.setStyleSheet("color: #0B3558;")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create a password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setFixedHeight(40)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        # Confirm Password field
        confirm_label = QLabel("Confirm Password")
        confirm_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        confirm_label.setStyleSheet("color: #0B3558;")

        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Confirm your password")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.setFixedHeight(40)
        self.confirm_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 11px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        # Signup button
        signup_btn = QPushButton("SIGN UP")
        signup_btn.setFixedHeight(45)
        signup_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
                border: none;
                margin-top: 10px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
            QPushButton:pressed {
                background-color: #092741;
            }
        """)
        signup_btn.clicked.connect(self.handle_signup)

        # Login link
        login_layout = QHBoxLayout()
        login_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        have_account_label = QLabel("Already have an account?")
        have_account_label.setStyleSheet("color: #0B3558;")

        login_link = QPushButton("Login")
        login_link.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #0B3558;
                text-decoration: underline;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #0d416d;
            }
        """)
        login_link.setCursor(Qt.CursorShape.PointingHandCursor)
        login_link.clicked.connect(self.login_requested.emit)

        login_layout.addWidget(have_account_label)
        login_layout.addWidget(login_link)

        # Add all widgets
        card_layout.addWidget(logo_label)
        card_layout.addWidget(title_label)
        card_layout.addWidget(subtitle_label)
        card_layout.addSpacing(5)
        card_layout.addWidget(name_label)
        card_layout.addWidget(self.name_input)
        card_layout.addWidget(email_label)
        card_layout.addWidget(self.email_input)
        card_layout.addWidget(phone_label)
        card_layout.addWidget(self.phone_input)
        card_layout.addLayout(age_sex_layout)
        card_layout.addWidget(password_label)
        card_layout.addWidget(self.password_input)
        card_layout.addWidget(confirm_label)
        card_layout.addWidget(self.confirm_input)
        card_layout.addSpacing(5)
        card_layout.addWidget(signup_btn)
        card_layout.addSpacing(10)
        card_layout.addLayout(login_layout)

        scroll_layout.addWidget(signup_card, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(scroll_area)
        self.setLayout(main_layout)

    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def handle_signup(self):
        """Handle signup button click"""
        # Get all data
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        age_text = self.age_input.text().strip()
        sex = self.sex_combo.currentText()
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        # Validation
        if not name:
            self.show_message("Error", "Please enter your full name", True)
            return

        if not email:
            self.show_message("Error", "Please enter your email", True)
            return

        if not self.validate_email(email):
            self.show_message("Error", "Please enter a valid email address", True)
            return

        if not phone:
            self.show_message("Error", "Please enter your phone number", True)
            return

        if not age_text:
            self.show_message("Error", "Please enter your age", True)
            return

        try:
            age = int(age_text)
            if age < 1 or age > 120:
                self.show_message("Error", "Please enter a valid age (1-120)", True)
                return
        except ValueError:
            self.show_message("Error", "Please enter a valid age", True)
            return

        if sex == "Select":
            self.show_message("Error", "Please select your sex", True)
            return

        if not password:
            self.show_message("Error", "Please enter a password", True)
            return

        if len(password) < 4:
            self.show_message("Error", "Password must be at least 4 characters", True)
            return

        if password != confirm:
            self.show_message("Error", "Passwords do not match", True)
            return

        # Create user data
        user_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'age': age,
            'sex': sex,
            'password': password
        }

        # Emit signal
        self.signup_attempted.emit(user_data)

    def show_message(self, title, message, is_error=True):
        """Show message dialog"""
        from .staff_login import MessageDialog
        dialog = MessageDialog(title, message, is_error, self)
        dialog.exec()

    def show_success(self, title, message):
        """Show success message"""
        self.show_message(title, message, False)