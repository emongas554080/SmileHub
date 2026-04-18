from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame,
    QLineEdit, QPushButton
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt
import os


class AdminLoginWindow(QWidget):
    """View for Admin Login"""

    def __init__(self, main_window, controller):
        super().__init__()
        self.main_window = main_window
        self.controller = controller
        self.setWindowTitle("Admin Login - Smile Hub")
        self.setFixedSize(1000, 600)
        self.setStyleSheet("""
            background-color: white;
            font-family: Arial;
        """)

        # Track password visibility state
        self.password_visible = False
        self.init_ui()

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
            }
        """)
        left_frame.setFixedWidth(400)

        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setSpacing(30)

        # Logo
        logo_label = QLabel()
        try:
            images_dir = os.path.join(os.path.dirname(__file__), "../images")
            logo_path = os.path.join(images_dir, "logo.png")

            if os.path.exists(logo_path):
                logo_pix = QPixmap(logo_path).scaled(
                    100, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
                logo_label.setPixmap(logo_pix)
            else:
                logo_label.setText("🦷")
                logo_label.setFont(QFont("Arial", 40))
        except:
            logo_label.setText("🦷")
            logo_label.setFont(QFont("Arial", 40))
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        welcome_label = QLabel("Welcome Admin!")
        welcome_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Please login to access admin dashboard")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        left_layout.addWidget(logo_label)
        left_layout.addWidget(welcome_label)
        left_layout.addWidget(subtitle)
        left_layout.addStretch()
        left_frame.setLayout(left_layout)

        # Right side - Login Form
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: white;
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
                background-color: white;
                border: 2px solid #0B3558;
                border-radius: 15px;
            }
            QLabel {
                color: #0B3558;
            }
        """)
        login_frame.setFixedSize(400, 400)

        login_layout = QVBoxLayout()
        login_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        login_layout.setSpacing(20)
        login_layout.setContentsMargins(40, 40, 40, 40)

        # Title with NO BORDER
        title = QLabel("Admin Login")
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

        # Email field with border box and grey background
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email Address")
        self.email_input.setFixedHeight(45)
        self.email_input.setStyleSheet("""
            QLineEdit {
                background-color: #E8E8E8;
                border: 1px solid #CCCCCC;
                border-radius: 8px;
                padding: 0 15px;
                font-size: 14px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #F5F5F5;
                border: 1px solid #0B3558;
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
                padding: 0 45px 0 15px;  /* Right padding for eye icon */
                font-size: 14px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #F5F5F5;
                border: 1px solid #0B3558;
            }
        """
        self.password_input.setStyleSheet(password_style)

        # Eye icon button INSIDE the password field - GREY BACKGROUND TO MATCH TEXTFIELD
        self.eye_button = QPushButton()
        self.eye_button.setFixedSize(30, 30)
        self.eye_button.setStyleSheet("""
            QPushButton {
                background-color: #E8E8E8;  /* Same as textfield background */
                border: none;
                padding: 0;
                margin: 0;
                border-radius: 0;
            }
            QPushButton:hover {
                background-color: #D8D8D8;  /* Slightly darker on hover */
            }
        """)

        # Load PNG icons if available
        self.eye_open_icon = None
        self.eye_closed_icon = None

        try:
            images_dir = os.path.join(os.path.dirname(__file__), "../images")
            eye_open_path = os.path.join(images_dir, "eye_open.png")
            eye_closed_path = os.path.join(images_dir, "eye_closed.png")

            if os.path.exists(eye_open_path) and os.path.exists(eye_closed_path):
                self.eye_open_icon = QPixmap(eye_open_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                                   Qt.TransformationMode.SmoothTransformation)
                self.eye_closed_icon = QPixmap(eye_closed_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                                       Qt.TransformationMode.SmoothTransformation)

                # Set initial icon (eye open for hidden password)
                eye_label = QLabel()
                eye_label.setPixmap(self.eye_open_icon)
                eye_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                eye_label.setStyleSheet("""
                    QLabel {
                        background-color: transparent;
                        border: none;
                    }
                """)

                eye_button_layout = QVBoxLayout(self.eye_button)
                eye_button_layout.setContentsMargins(0, 0, 0, 0)
                eye_button_layout.addWidget(eye_label)
            else:
                # Fallback to emoji
                self.eye_button.setText("👁️")
                self.eye_button.setFont(QFont("Arial", 12))

        except:
            # Fallback to emoji
            self.eye_button.setText("👁️")
            self.eye_button.setFont(QFont("Arial", 12))

        self.eye_button.clicked.connect(self.toggle_password_visibility)

        # Set the eye button as a child of the password input
        self.eye_button.setParent(self.password_input)
        # Position the eye button in the right side of the password field
        self.eye_button.move(self.password_input.width() - 40, 7)  # Adjusted position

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
        login_button.clicked.connect(self.on_login_button_click)

        login_layout.addWidget(title)
        login_layout.addWidget(self.email_input)
        login_layout.addWidget(self.password_input)
        login_layout.addWidget(login_button)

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
        back_button.clicked.connect(self.on_back_button_click)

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
        super().resizeEvent(event)

    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.password_visible:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            if self.eye_open_icon:
                # Update the icon in the existing button
                for child in self.eye_button.children():
                    if isinstance(child, QLabel):
                        child.setPixmap(self.eye_open_icon)
            else:
                self.eye_button.setText("👁️")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            if self.eye_closed_icon:
                # Update the icon in the existing button
                for child in self.eye_button.children():
                    if isinstance(child, QLabel):
                        child.setPixmap(self.eye_closed_icon)
            else:
                self.eye_button.setText("🙈")
        self.password_visible = not self.password_visible

    def on_back_button_click(self):
        """Go back to main window"""
        self.close()
        self.main_window.show()

    def on_login_button_click(self):
        """Handle admin login button click"""
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email or not password:
            from view.admin_login import show_error_dialog
            show_error_dialog(self, "Login Failed", "Please enter both email and password.")
            return

        # Use controller to handle login
        success, result = self.controller.handle_login(email, password)

        if success:
            admin_data = result
            self.controller.show_dashboard(admin_data)
        else:
            from view.admin_login import show_error_dialog
            show_error_dialog(self, "Login Failed", result)