# main.py
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QPushButton, QMessageBox
)
from PyQt6.QtGui import (
    QFont, QPixmap, QPalette, QBrush, QColor
)
from PyQt6.QtCore import Qt
import sys
import os
import threading

# Add current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import staff controller with proper path
try:
    # Try to import from controller subdirectory
    from controller.staff_controller import staff_controller as StaffController
    STAFF_CONTROLLER_AVAILABLE = True
    print("✓ StaffController imported from controller subdirectory")
except ImportError as e:
    print(f"Warning: StaffController not found in controller subdirectory: {e}")
    # Try direct import
    try:
        from staff_controller import staff_controller as StaffController
        STAFF_CONTROLLER_AVAILABLE = True
        print("✓ StaffController imported from current directory")
    except ImportError:
        print(f"Warning: StaffController not found: {e}")
        STAFF_CONTROLLER_AVAILABLE = False
        StaffController = None

# Import admin controller - FIXED IMPORT
try:
    # First try to import from controller directory
    from controller.admin_controller import AdminController
    ADMIN_MODULE_AVAILABLE = True
    print("✓ AdminController imported successfully")
except ImportError as e:
    print(f"Warning: AdminController not found in controller directory: {e}")
    try:
        # Try direct import
        from admin_controller import AdminController
        ADMIN_MODULE_AVAILABLE = True
        print("✓ AdminController imported from current directory")
    except ImportError as e2:
        print(f"Warning: AdminController not found: {e2}")
        ADMIN_MODULE_AVAILABLE = False
        AdminController = None

# Import data managers
try:
    from data_managers import DatabaseManager, AppointmentManager, ServicesManager, UserManager, ActivityLogManager, PDFExporter
    DATABASE_MANAGER_AVAILABLE = True
    print("✓ Database managers imported successfully")
except ImportError:
    print("Warning: data_managers not found")
    DATABASE_MANAGER_AVAILABLE = False
    # Create dummy classes to prevent errors
    class DatabaseManager:
        @staticmethod
        def initialize():
            pass

    class AppointmentManager:
        @staticmethod
        def load_appointments():
            return []

        @staticmethod
        def get_revenue_statistics():
            return {'total_revenue': 0, 'completed_count': 0, 'revenue_by_service': {}}

        @staticmethod
        def cancel_appointment(appointment_id):
            return True

        @staticmethod
        def get_monthly_appointments():
            return []

    class ServicesManager:
        @staticmethod
        def load_services():
            return []

    class UserManager:
        @staticmethod
        def load_users():
            return []

        @staticmethod
        def register_user(user_data):
            return True

        @staticmethod
        def update_user_profile(user_id, user_data):
            return True

    class ActivityLogManager:
        @staticmethod
        def load_activity_logs():
            return []

        @staticmethod
        def add_activity_log(user_name, user_role, action, category, details=""):
            return True

    class PDFExporter:
        @staticmethod
        def export_reports_to_pdf(pdf_data, file_path):
            return True


class RoleCard(QFrame):
    def __init__(self, icon_path, title, subtitle):
        super().__init__()
        self.setStyleSheet("""
        QFrame {
            background-color: #0B3558;
            border-radius: 20px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
        """)
        self.setFixedSize(180, 140)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(5)

        # Icon
        icon_label = QLabel()
        try:
            # Check if icon exists in images folder
            images_dir = os.path.join(os.path.dirname(__file__), "images")
            full_icon_path = os.path.join(images_dir, icon_path)

            if os.path.exists(full_icon_path):
                icon_pix = QPixmap(full_icon_path).scaled(
                    45, 45, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            else:
                # Try in current directory
                icon_pix = QPixmap(icon_path).scaled(
                    45, 45, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            icon_label.setPixmap(icon_pix)
        except:
            # Fallback to emoji
            if "staff" in icon_path.lower():
                icon_label.setText("👥")
            elif "admin" in icon_path.lower():
                icon_label.setText("👑")
            icon_label.setFont(QFont("Arial", 20))

        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("border: none; background-color: transparent;")

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("border: none; background-color: transparent;")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("Arial", 9))
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setWordWrap(True)
        subtitle_label.setMaximumWidth(160)
        subtitle_label.setStyleSheet("border: none; background-color: transparent;")

        layout.addSpacing(10)
        layout.addWidget(icon_label)
        layout.addSpacing(5)
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(10)
        self.setLayout(layout)


class SmileHubUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smile Hub - Role Selection")

        # Store staff controller reference
        self.staff_controller = None
        # Store admin controller reference
        self.admin_controller = None

        # Initialize database and ensure files exist
        self.initialize_database()
        self.ensure_data_files_exist()

        # Set initial size and allow resizing
        self.setMinimumSize(1000, 600)
        self.resize(1200, 700)

        # Enable window flags for all standard buttons
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowMinimizeButtonHint |
            Qt.WindowType.WindowMaximizeButtonHint |
            Qt.WindowType.WindowCloseButtonHint
        )

        # Center the window on screen
        self.center_window()

        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        main_layout.setContentsMargins(50, 30, 50, 30)
        main_layout.addSpacing(30)

        # Logo
        logo_label = QLabel()
        try:
            images_dir = os.path.join(os.path.dirname(__file__), "images")
            logo_path = os.path.join(images_dir, "logo.png")

            if os.path.exists(logo_path):
                logo_pix = QPixmap(logo_path).scaled(
                    120, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            else:
                logo_pix = QPixmap("logo.png").scaled(
                    120, 120, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
                )
            logo_label.setPixmap(logo_pix)
        except:
            logo_label.setText("🦷")
            logo_label.setFont(QFont("Arial", 50))
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setStyleSheet("border: none; background-color: transparent;")

        # SMILE HUB in dark blue color
        title_label = QLabel("SMILE HUB")
        title_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #0B3558; border: none; background-color: transparent;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Subtitle in dark blue color
        subtitle = QLabel("Select your role to continue")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet("color: #0B3558; border: none; background-color: transparent;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(logo_label)
        main_layout.addWidget(title_label)
        main_layout.addWidget(subtitle)
        main_layout.addSpacing(40)

        cards_layout = QHBoxLayout()
        cards_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cards_layout.setSpacing(50)

        staff = RoleCard("staff.png", "Staff", "Manage appointments and records")
        admin = RoleCard("admin.png", "Admin", "Full system management")

        # Connect staff card click
        def open_staff_login(event):
            self.open_staff_controller()

        # Connect admin card click
        def open_admin_login(event):
            if ADMIN_MODULE_AVAILABLE and AdminController:
                try:
                    # Create admin controller
                    self.admin_controller = AdminController(self)
                    # Show admin login
                    self.admin_controller.show_login()
                    self.hide()
                except Exception as e:
                    QMessageBox.critical(self, "Admin Module Error",
                                        f"Could not open admin module:\n\n{str(e)}")
            else:
                QMessageBox.warning(self, "Admin Module",
                                    "Admin module is not available. Please ensure admin_controller.py exists in controller directory.")

        staff.mousePressEvent = open_staff_login
        admin.mousePressEvent = open_admin_login

        cards_layout.addWidget(staff)
        # Add spacer to center the two cards
        cards_layout.addSpacing(50)
        cards_layout.addWidget(admin)

        main_layout.addLayout(cards_layout)

        # Add spacer to push content to center vertically
        main_layout.addStretch()

        self.setLayout(main_layout)

        # Set background image
        self.set_background_image("background.png")

    def open_staff_controller(self):
        """Open staff module using the MVC controller"""
        print("\n" + "="*50)
        print("Opening staff module via controller...")
        print(f"STAFF_CONTROLLER_AVAILABLE: {STAFF_CONTROLLER_AVAILABLE}")

        if not STAFF_CONTROLLER_AVAILABLE:
            QMessageBox.critical(self, "Module Missing",
                                 "StaffController module is not available.\n\n"
                                 "Please ensure these files exist:\n"
                                 "1. controller/staff_controller.py\n"
                                 "2. model/staff_model.py\n"
                                 "3. view/staff_login.py\n"
                                 "4. view/staff_signup.py\n"
                                 "5. view/staff_dashboard.py")
            return

        try:
            # Create staff controller if not exists
            if not self.staff_controller:
                print("Creating StaffController instance...")
                self.staff_controller = StaffController(self)
                print("✓ Staff controller created")

            # Show staff login
            print("Calling show_login()...")
            self.staff_controller.show_login()

            # Hide main window
            self.hide()
            print("✓ Main window hidden, staff login shown via controller")

        except Exception as e:
            print(f"✗ Error opening staff controller: {e}")
            import traceback
            traceback.print_exc()

            QMessageBox.critical(self, "Error",
                                 f"Could not open staff module:\n\n{str(e)}")

    def ensure_data_files_exist(self):
        """Ensure all data files exist to prevent crashes"""
        files_to_create = [
            "users.txt",
            "appointments.txt",
            "services.txt",
            "activity_logs.txt"
        ]

        for filename in files_to_create:
            if not os.path.exists(filename):
                try:
                    with open(filename, 'w', encoding='utf-8') as f:
                        # Write default data for appointments file
                        if filename == "appointments.txt":
                            # Add a sample appointment
                            sample_appointment = f"100|Princess|princess@gmail.com|2024-01-15|10:00 AM|Dr. Emily White|Dental Cleaning|₱1,200.00|Confirmed|2024-01-10 09:00:00\n"
                            f.write(sample_appointment)
                        elif filename == "users.txt":
                            # Add default users
                            default_users = [
                                "100|Michael Jordan|jordan@gmail.com|N/A|N/A|N/A|36999|Admin|2024-01-10 09:00:00\n",
                                "101|Princess|princess@gmail.com|+63 912 345 6789|19|Female|princess123|Staff|2024-01-10 09:00:00\n",
                                "102|John Doe|john@example.com|+63 912 345 6789|35|Male|john123|Staff|2024-01-10 09:00:00\n"
                            ]
                            f.writelines(default_users)
                        elif filename == "services.txt":
                            # Add default services
                            default_services = [
                                "100|CM-OPH|Oral Prophylaxis|Cleaning & polishing|₱1,200.00\n",
                                "101|CM-FILL|Dental Filling|Composite filling for cavities|₱2,500.00\n",
                                "102|CM-EXT|Tooth Extraction|Simple extraction|₱1,800.00\n"
                            ]
                            f.writelines(default_services)
                        elif filename == "activity_logs.txt":
                            # Add a sample activity log
                            sample_log = f"100|2024-01-10 09:00:00|System|Admin|System Startup|System|Application started\n"
                            f.write(sample_log)
                    print(f"✓ Created {filename}")
                except Exception as e:
                    print(f"✗ Error creating file {filename}: {e}")

    def initialize_database(self):
        """Initialize database connection"""
        if not DATABASE_MANAGER_AVAILABLE:
            print("DatabaseManager not available, skipping database initialization")
            return

        # This runs in background, doesn't block UI
        def init_db():
            try:
                DatabaseManager.initialize()
            except Exception as e:
                print(f"Database initialization error: {e}")

        thread = threading.Thread(target=init_db, daemon=True)
        thread.start()

    def set_background_image(self, image_path):
        """Set a background image for the main window"""
        palette = self.palette()

        try:
            # Try to find image in images folder first
            images_dir = os.path.join(os.path.dirname(__file__), "images")
            full_image_path = os.path.join(images_dir, image_path)

            if os.path.exists(full_image_path):
                pixmap = QPixmap(full_image_path)
            else:
                pixmap = QPixmap(image_path)

            if not pixmap.isNull():
                # Scale the image to fit the window while maintaining aspect ratio
                scaled_pixmap = pixmap.scaled(
                    self.size(),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )
                palette.setBrush(QPalette.ColorRole.Window, QBrush(scaled_pixmap))
            else:
                # Fallback to solid color if image not found
                palette.setColor(QPalette.ColorRole.Window, Qt.GlobalColor.white)
        except Exception as e:
            print(f"Error loading background image: {e}")
            # Fallback to solid color if any error
            palette.setColor(QPalette.ColorRole.Window, Qt.GlobalColor.white)

        self.setPalette(palette)
        self.setAutoFillBackground(True)

    def center_window(self):
        """Center the window on the screen"""
        frame_geometry = self.frameGeometry()
        screen_center = QApplication.primaryScreen().availableGeometry().center()
        frame_geometry.moveCenter(screen_center)
        self.move(frame_geometry.topLeft())

    def resizeEvent(self, event):
        """Handle window resize events to update background"""
        super().resizeEvent(event)
        self.set_background_image("background.png")

    def showEvent(self, event):
        """Handle window show event"""
        super().showEvent(event)
        print("Main window shown")

        # Clean up staff controller reference if window is shown again
        self.staff_controller = None
        self.admin_controller = None

    def closeEvent(self, event):
        """Handle window close event"""
        print("Main window closing...")

        # Clean up controllers
        if self.staff_controller and hasattr(self.staff_controller, 'current_view'):
            try:
                self.staff_controller.current_view.close()
            except:
                pass

        if self.admin_controller and hasattr(self.admin_controller, 'dashboard_view'):
            try:
                self.admin_controller.dashboard_view.close()
            except:
                pass

        event.accept()


# ==================== MAIN ENTRY POINT ====================
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Set application style
    app.setStyle("Fusion")

    # Create and show main window
    window = SmileHubUI()
    window.show()

    sys.exit(app.exec())