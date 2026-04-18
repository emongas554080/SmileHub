# view/staff_dashboard.py
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QFrame, QLineEdit,
    QPushButton, QMessageBox, QScrollArea, QComboBox, QStackedWidget,
    QGridLayout, QDialog, QDateEdit, QTextEdit, QTabWidget, QGroupBox,
    QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
    QSpacerItem, QApplication, QCalendarWidget, QFormLayout
)
from PyQt6.QtGui import QFont, QPixmap, QColor, QIcon, QIntValidator, QPalette, QBrush, QDoubleValidator, QRegularExpressionValidator
from PyQt6.QtCore import Qt, QDate, QSize, pyqtSignal, QRegularExpression
import os
import sys
import functools
from datetime import datetime

# Import image utilities from the same directory
try:
    from .image_utils import get_image_path, load_icon, load_pixmap, load_pixmap_scaled
    from .staff_login import MessageDialog
    IMAGE_UTILS_AVAILABLE = True
except ImportError:
    print("⚠️ image_utils not available in staff_dashboard")
    IMAGE_UTILS_AVAILABLE = False
    class MessageDialog(QDialog):
        def __init__(self, title, message, is_error=True, parent=None):
            super().__init__(parent)
            self.setWindowTitle(title)
            QMessageBox.information(self, title, message)


# ==================== STAFF DASHBOARD VIEW ====================
class StaffDashboardView(QWidget):
    """View for staff dashboard"""

    # Signals
    dashboard_selected = pyqtSignal()
    schedule_selected = pyqtSignal()
    appointments_selected = pyqtSignal()
    patients_selected = pyqtSignal()
    profile_selected = pyqtSignal()
    logout_requested = pyqtSignal()
    refresh_dashboard = pyqtSignal()
    book_service = pyqtSignal(str)
    confirm_appointment = pyqtSignal(dict)
    cancel_appointment_signal = pyqtSignal(int)
    delete_appointment_signal = pyqtSignal(int)
    edit_appointment_signal = pyqtSignal(dict)
    save_profile = pyqtSignal(dict)
    refresh_appointments = pyqtSignal()
    refresh_patients = pyqtSignal()
    view_patient_details_signal = pyqtSignal(dict)
    edit_patient_signal = pyqtSignal(dict)
    delete_patient_signal = pyqtSignal(int)
    add_patient_signal = pyqtSignal()

    def __init__(self, staff_data):
        super().__init__()
        self.staff_data = staff_data
        self.is_fullscreen = False
        self.current_status_filter = "All"
        self.setWindowTitle(f"Staff Dashboard - Smile Hub ({staff_data.get('name', 'Staff')})")

        self.setGeometry(100, 100, 1200, 700)
        self.setMinimumSize(1000, 600)

        self.setStyleSheet("""
            background-color: #D2D4DA;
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
        main_h_layout = QHBoxLayout()
        main_h_layout.setContentsMargins(10, 10, 10, 10)
        main_h_layout.setSpacing(15)

        # -------------------- SIDEBAR --------------------
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("""
            QFrame { 
                background-color: #0B3558; 
                border: none;
                border-radius: 12px;
            }
            QLabel { 
                color: white; 
            }
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 15, 20)
        sidebar_layout.setSpacing(15)

        # Logo
        logo_label = QLabel()
        try:
            logo_path = get_image_path("logo.png") if IMAGE_UTILS_AVAILABLE else None
            if logo_path and os.path.exists(logo_path):
                pix = QPixmap(logo_path).scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation)
                logo_label.setPixmap(pix)
            else:
                logo_label.setText("🦷")
                logo_label.setStyleSheet("font-size: 30px; color: white; qproperty-alignment: AlignCenter;")
        except Exception:
            logo_label.setText("🦷")
            logo_label.setStyleSheet("font-size: 30px; color: white; qproperty-alignment: AlignCenter;")

        logo_label.setFixedHeight(50)

        hub_title = QLabel("SMILE HUB")
        hub_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        hub_title.setStyleSheet("font-size: 14px; color: white;")
        sidebar_layout.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(hub_title, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addSpacing(15)

        def menu_label(text, icon_path, callback=None):
            lbl = QPushButton()
            lbl.setText(text)
            lbl.setFont(QFont("Arial", 12))

            try:
                if IMAGE_UTILS_AVAILABLE:
                    icon = load_icon(icon_path)
                    if not icon.isNull():
                        lbl.setIcon(icon)
                        lbl.setIconSize(QSize(20, 20))
            except:
                pass

            lbl.setStyleSheet("""
                QPushButton {
                    color: white;
                    padding: 12px 18px;
                    border-radius: 8px;
                    font-size: 12px;
                    margin: 3px 8px;
                    text-align: left;
                    background-color: transparent;
                    border: none;
                }
                QPushButton:hover {
                    background-color: rgba(255, 255, 255, 0.15);
                    border-radius: 8px;
                }
            """)
            lbl.setCursor(Qt.CursorShape.PointingHandCursor)
            lbl.setFixedHeight(40)

            if callback:
                lbl.clicked.connect(callback)
            return lbl

        # Menu items - EXACTLY like admin (removed My Appointments, using Appointments)
        self.dashboard_label = menu_label("Dashboard", "dashboard_icon.png", callback=lambda: self.switch_to_page(0))
        self.appointments_label = menu_label("Appointments", "appointments_icon.png", callback=lambda: self.switch_to_page(1))
        self.patients_label = menu_label("Patients", "patients_icon.png", callback=lambda: self.switch_to_page(2))
        self.profile_label = menu_label("Profile", "profile_icon.png", callback=lambda: self.switch_to_page(3))

        sidebar_layout.addWidget(self.dashboard_label)
        sidebar_layout.addWidget(self.appointments_label)
        sidebar_layout.addWidget(self.patients_label)
        sidebar_layout.addWidget(self.profile_label)
        sidebar_layout.addStretch()

        # Logout button
        logout_btn = QPushButton("Logout")
        logout_btn.setFixedHeight(40)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff0000;
                color: white;
                border-radius: 10px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
                margin: 3px 8px;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """)
        logout_btn.clicked.connect(self.logout_requested.emit)
        sidebar_layout.addWidget(logout_btn)

        # -------------------- MAIN CONTENT --------------------
        main_content_widget = QWidget()
        main_content_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_content_layout = QVBoxLayout(main_content_widget)
        main_content_layout.setContentsMargins(0, 0, 0, 0)
        main_content_layout.setSpacing(0)

        # Create stacked widget
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        # Create the pages
        self.create_dashboard_page()
        self.create_appointments_page()  # EXACT COPY FROM ADMIN
        self.create_patients_page()       # EXACT COPY FROM ADMIN
        self.create_profile_page()

        main_content_layout.addWidget(self.stacked_widget)

        main_h_layout.addWidget(sidebar)
        main_h_layout.addWidget(main_content_widget)
        main_h_layout.setStretch(1, 1)
        self.setLayout(main_h_layout)

        self.set_active_menu(0)

    def set_active_menu(self, index):
        """Set active menu style"""
        menus = [self.dashboard_label, self.appointments_label, self.patients_label, self.profile_label]

        for i, menu in enumerate(menus):
            if i == index:
                menu.setStyleSheet("""
                    QPushButton {
                        color: white;
                        padding: 12px 18px;
                        border-radius: 8px;
                        background-color: rgba(255, 255, 255, 0.25);
                        font-size: 12px;
                        margin: 3px 8px;
                        text-align: left;
                        border: none;
                    }
                """)
            else:
                menu.setStyleSheet("""
                    QPushButton {
                        color: white;
                        padding: 12px 18px;
                        border-radius: 8px;
                        font-size: 12px;
                        margin: 3px 8px;
                        text-align: left;
                        background-color: transparent;
                        border: none;
                    }
                    QPushButton:hover {
                        background-color: rgba(255, 255, 255, 0.15);
                        border-radius: 8px;
                    }
                """)

    def switch_to_page(self, index):
        """Switch to a different page"""
        self.stacked_widget.setCurrentIndex(index)
        if index < 4:
            self.set_active_menu(index)

        if index == 0:
            self.refresh_dashboard.emit()
        elif index == 1:
            self.refresh_appointments.emit()
        elif index == 2:
            self.refresh_patients.emit()

    # ==================== DASHBOARD PAGE ====================
    def create_dashboard_page(self):
        """Create the staff dashboard page"""
        dashboard_widget = QWidget()
        dashboard_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        dashboard_layout = QVBoxLayout(dashboard_widget)
        dashboard_layout.setContentsMargins(20, 0, 20, 15)
        dashboard_layout.setSpacing(20)

        # Welcome Panel
        welcome_panel = QWidget()
        welcome_panel.setFixedHeight(80)
        welcome_panel.setStyleSheet("""
            QWidget {
                background-color: #0B3558;
                border: none;
                border-radius: 12px;
            }
        """)

        panel_layout = QHBoxLayout(welcome_panel)
        panel_layout.setContentsMargins(30, 0, 30, 0)

        welcome_container = QVBoxLayout()
        welcome_container.setSpacing(5)
        welcome_container.setContentsMargins(0, 0, 0, 0)

        welcome_title = QLabel(f"Welcome, {self.staff_data.get('name', 'Staff')}!")
        welcome_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        welcome_title.setStyleSheet("color: white; margin-bottom: 3px;")

        welcome_subtitle = QLabel("Manage dental appointments, services, and patient records")
        welcome_subtitle.setFont(QFont("Arial", 9))
        welcome_subtitle.setStyleSheet("color: white;")

        welcome_container.addWidget(welcome_title)
        welcome_container.addWidget(welcome_subtitle)

        panel_layout.addLayout(welcome_container)
        panel_layout.addStretch()

        self.profile_icon_btn = QPushButton()
        self.profile_icon_btn.setFixedSize(50, 50)
        self.profile_icon_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                border: 2px solid white;
                border-radius: 25px;
                padding: 0px;
            }
            QPushButton:hover {
                background-color: #0A2D4B;
                border: 2px solid white;
                border-radius: 25px;
            }
        """)
        self.profile_icon_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.profile_icon_btn.setToolTip("Profile")
        self.profile_icon_btn.clicked.connect(lambda: self.switch_to_page(3))

        try:
            if IMAGE_UTILS_AVAILABLE:
                profile_icon = load_icon("profile_icon.png")
                if not profile_icon.isNull():
                    self.profile_icon_btn.setIcon(profile_icon)
                    self.profile_icon_btn.setIconSize(QSize(28, 28))
                else:
                    self.profile_icon_btn.setText("👤")
                    self.profile_icon_btn.setFont(QFont("Arial", 16))
            else:
                self.profile_icon_btn.setText("👤")
                self.profile_icon_btn.setFont(QFont("Arial", 16))
        except:
            self.profile_icon_btn.setText("👤")
            self.profile_icon_btn.setFont(QFont("Arial", 16))

        panel_layout.addWidget(self.profile_icon_btn)
        dashboard_layout.addWidget(welcome_panel)

        # 3-CARD SUMMARY BAR
        summary_container = QWidget()
        summary_container.setStyleSheet("background-color: #D2D4DA;")
        summary_layout = QHBoxLayout(summary_container)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(15)

        self.card1_appointments = self.create_summary_card_compact("Total Appointments", "#4F46E5")
        self.card2_patients = self.create_summary_card_compact("Total Patients", "#10B981")
        self.card3_revenue = self.create_summary_card_compact("Total Revenue", "#F59E0B")

        summary_layout.addWidget(self.card1_appointments)
        summary_layout.addWidget(self.card2_patients)
        summary_layout.addWidget(self.card3_revenue)

        dashboard_layout.addWidget(summary_container)

        # Services Catalog Section
        section_widget = QWidget()
        section_widget.setStyleSheet("background-color: #D2D4DA;")
        section_layout = QVBoxLayout(section_widget)
        section_layout.setContentsMargins(0, 0, 0, 0)
        section_layout.setSpacing(15)

        section_header = QHBoxLayout()
        section_title = QLabel("Services Catalog")
        section_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        section_title.setStyleSheet("color: #0B3558;")
        section_header.addWidget(section_title)
        section_header.addStretch()
        section_layout.addLayout(section_header)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #D2D4DA;
            }
            QScrollBar:vertical {
                background-color: #EAECEE;
                width: 8px;
                border-radius: 4px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #0B3558;
                border-radius: 4px;
                min-height: 20px;
            }
        """)

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background-color: #D2D4DA;")
        self.services_grid = QGridLayout(self.grid_container)
        self.services_grid.setSpacing(15)
        self.services_grid.setContentsMargins(0, 0, 0, 0)
        self.services_grid.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.grid_container)
        section_layout.addWidget(scroll_area)
        dashboard_layout.addWidget(section_widget, 1)

        self.stacked_widget.addWidget(dashboard_widget)

    def create_summary_card_compact(self, title, color):
        """Create a COMPACT summary card"""
        card = QFrame()
        card.setMinimumHeight(120)
        card.setMinimumWidth(180)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }}
            QLabel {{
                color: #0B3558;
                background-color: transparent;
            }}
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        title_container = QVBoxLayout()
        title_container.setSpacing(3)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 10, QFont.Weight.Medium))
        title_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        value_label = QLabel("0")
        value_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color}; background-color: transparent;")
        value_label.setObjectName("value_label")

        subtitle_label = QLabel("Loading...")
        subtitle_label.setFont(QFont("Arial", 9))
        subtitle_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle_label.setObjectName("subtitle_label")

        title_container.addWidget(title_label)
        title_container.addWidget(value_label)
        title_container.addWidget(subtitle_label)

        layout.addLayout(title_container)
        return card

    def update_dashboard_cards(self, total_appointments, total_patients, total_revenue, completed_count):
        """Update dashboard cards"""
        if hasattr(self, 'card1_appointments'):
            value_label = self.card1_appointments.findChild(QLabel, "value_label")
            subtitle_label = self.card1_appointments.findChild(QLabel, "subtitle_label")
            if value_label:
                value_label.setText(f"{total_appointments}")
            if subtitle_label:
                subtitle_label.setText(f"Total appointments")

        if hasattr(self, 'card2_patients'):
            value_label = self.card2_patients.findChild(QLabel, "value_label")
            subtitle_label = self.card2_patients.findChild(QLabel, "subtitle_label")
            if value_label:
                value_label.setText(f"{total_patients}")
            if subtitle_label:
                subtitle_label.setText(f"Registered patients")

        if hasattr(self, 'card3_revenue'):
            value_label = self.card3_revenue.findChild(QLabel, "value_label")
            subtitle_label = self.card3_revenue.findChild(QLabel, "subtitle_label")
            if value_label:
                value_label.setText(f"₱{total_revenue:,.2f}")
            if subtitle_label:
                subtitle_label.setText(f"From {completed_count} completed")

    def load_appointment_cards_grid(self, services_data):
        """Load service cards into grid"""
        while self.services_grid.count():
            item = self.services_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        row = 0
        col = 0
        max_cols = 3

        for service in services_data:
            service_card = self.create_service_card(
                service["name"],
                service["description"],
                service["price"],
                service["image"]
            )
            self.services_grid.addWidget(service_card, row, col)

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    def create_service_card(self, name, description, price, image_file):
        """Create a service card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 12px;
                border: none;
            }
        """)
        card.setMinimumWidth(250)
        card.setMaximumWidth(270)
        card.setMinimumHeight(360)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        image_frame = QFrame()
        image_frame.setStyleSheet("""
            QFrame {
                background-color: #D2D4DA;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
        """)
        image_frame.setFixedHeight(180)

        image_layout = QVBoxLayout(image_frame)
        image_layout.setContentsMargins(0, 0, 0, 0)
        image_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        try:
            if IMAGE_UTILS_AVAILABLE:
                image_path = get_image_path(image_file)
                if image_path and os.path.exists(image_path):
                    pixmap = QPixmap(image_path)
                    scaled_pixmap = pixmap.scaled(270, 180, Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                                                  Qt.TransformationMode.SmoothTransformation)
                    image_label = QLabel()
                    image_label.setPixmap(scaled_pixmap)
                    image_label.setScaledContents(True)
                else:
                    image_label = QLabel()
                    image_label.setStyleSheet("background-color: #E8F4FD; border-radius: 12px;")
                    image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            else:
                image_label = QLabel()
                image_label.setStyleSheet("background-color: #E8F4FD; border-radius: 12px;")
                image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        except:
            image_label = QLabel()
            image_label.setStyleSheet("background-color: #E8F4FD; border-radius: 12px;")
            image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        image_layout.addWidget(image_label)

        content_frame = QFrame()
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(15, 12, 15, 12)
        content_layout.setSpacing(10)

        name_label = QLabel(name)
        name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558;")
        name_label.setWordWrap(True)

        desc_label = QLabel(description)
        desc_label.setFont(QFont("Arial", 9))
        desc_label.setStyleSheet("color: #666666;")
        desc_label.setWordWrap(True)

        price_label = QLabel(price)
        price_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        price_label.setStyleSheet("color: #0B3558;")

        book_btn = QPushButton("Book Now")
        book_btn.setFixedHeight(32)
        book_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 6px;
                font-size: 10px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        book_btn.clicked.connect(lambda checked, s=name: self.book_service.emit(s))

        content_layout.addWidget(name_label)
        content_layout.addWidget(desc_label)
        content_layout.addWidget(price_label)
        content_layout.addStretch()
        content_layout.addWidget(book_btn)

        layout.addWidget(image_frame)
        layout.addWidget(content_frame)

        return card

    # ==================== APPOINTMENTS PAGE - EXACT COPY FROM ADMIN ====================
    def create_appointments_page(self):
        """Create the appointments management page - EXACT COPY FROM ADMIN"""
        appointments_widget = QWidget()
        appointments_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(appointments_widget)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(12)

        # Title
        title = QLabel("Appointments Management")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(title)

        subtitle = QLabel("View and manage all appointments. Search by patient name, service, or status.")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle.setWordWrap(True)
        main_layout.addWidget(subtitle)

        # Search bar
        search_container = QWidget()
        search_container.setStyleSheet("background-color: #D2D4DA;")
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(10)

        self.appointment_search_input = QLineEdit()
        self.appointment_search_input.setPlaceholderText(
            "Search appointments by patient, service, dentist, or status...")
        self.appointment_search_input.setFixedHeight(35)
        self.appointment_search_input.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        self.appointment_search_input.textChanged.connect(self.search_appointments_cards)

        search_btn = QPushButton()
        search_btn.setFixedSize(35, 35)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        try:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        except:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        search_btn.clicked.connect(lambda: self.search_appointments_cards(self.appointment_search_input.text()))

        add_appointment_btn = QPushButton()
        add_appointment_btn.setFixedSize(35, 35)
        add_appointment_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        try:
            add_appointment_btn.setText("+")
            add_appointment_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        except:
            add_appointment_btn.setText("+")
            add_appointment_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        add_appointment_btn.setToolTip("Add New Appointment")
        add_appointment_btn.clicked.connect(self.show_add_appointment_dialog)

        search_layout.addWidget(self.appointment_search_input)
        search_layout.addWidget(search_btn)
        search_layout.addWidget(add_appointment_btn)
        search_layout.addStretch()

        main_layout.addWidget(search_container)

        # Status Filter Buttons
        filter_container = QWidget()
        filter_container.setStyleSheet("background-color: #D2D4DA;")
        filter_layout = QHBoxLayout(filter_container)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(10)

        all_btn = QPushButton("All")
        all_btn.setFixedSize(80, 30)
        all_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        all_btn.clicked.connect(lambda: self.filter_appointments_by_status("All"))

        pending_btn = QPushButton("Pending")
        pending_btn.setFixedSize(80, 30)
        pending_btn.setStyleSheet("""
            QPushButton {
                background-color: #856404;
                color: white;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #a17c04;
            }
        """)
        pending_btn.clicked.connect(lambda: self.filter_appointments_by_status("Pending"))

        confirmed_btn = QPushButton("Confirmed")
        confirmed_btn.setFixedSize(80, 30)
        confirmed_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #34ce57;
            }
        """)
        confirmed_btn.clicked.connect(lambda: self.filter_appointments_by_status("Confirmed"))

        completed_btn = QPushButton("Completed")
        completed_btn.setFixedSize(80, 30)
        completed_btn.setStyleSheet("""
            QPushButton {
                background-color: #0c5460;
                color: white;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0e6474;
            }
        """)
        completed_btn.clicked.connect(lambda: self.filter_appointments_by_status("Completed"))

        cancelled_btn = QPushButton("Cancelled")
        cancelled_btn.setFixedSize(80, 30)
        cancelled_btn.setStyleSheet("""
            QPushButton {
                background-color: #721c24;
                color: white;
                border-radius: 8px;
                font-size: 9px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #8a232c;
            }
        """)
        cancelled_btn.clicked.connect(lambda: self.filter_appointments_by_status("Cancelled"))

        filter_layout.addWidget(QLabel("Filter by Status:"))
        filter_layout.addWidget(all_btn)
        filter_layout.addWidget(pending_btn)
        filter_layout.addWidget(confirmed_btn)
        filter_layout.addWidget(completed_btn)
        filter_layout.addWidget(cancelled_btn)
        filter_layout.addStretch()

        main_layout.addWidget(filter_container)

        # Appointments cards scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #D2D4DA;
            }
            QScrollBar:vertical {
                background-color: #EAECEE;
                width: 8px;
                border-radius: 4px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #0B3558;
                border-radius: 4px;
                min-height: 20px;
            }
        """)

        self.appointments_cards_container = QWidget()
        self.appointments_cards_container.setStyleSheet("background-color: #D2D4DA;")
        self.appointments_cards_layout = QVBoxLayout(self.appointments_cards_container)
        self.appointments_cards_layout.setSpacing(15)
        self.appointments_cards_layout.setContentsMargins(5, 5, 5, 5)
        self.appointments_cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.appointments_cards_container)
        main_layout.addWidget(scroll_area, 1)

        self.stacked_widget.addWidget(appointments_widget)

    def filter_appointments_by_status(self, status_filter):
        """Filter appointments by status"""
        self.current_status_filter = status_filter
        self.refresh_appointments.emit()

    def load_appointments_cards(self, appointments=None):
        """Load appointments as CARDS"""
        while self.appointments_cards_layout.count():
            item = self.appointments_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if appointments is None:
            appointments = []

        if not appointments:
            no_appointments_label = QLabel("No appointments found")
            no_appointments_label.setFont(QFont("Arial", 14))
            no_appointments_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_appointments_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_appointments_label)
            return

        if hasattr(self, 'current_status_filter') and self.current_status_filter != "All":
            filtered_appointments = [appt for appt in appointments if appt.get('status') == self.current_status_filter]
        else:
            filtered_appointments = appointments

        if not filtered_appointments:
            status_text = self.current_status_filter if hasattr(self, 'current_status_filter') else "matching"
            no_results_label = QLabel(f"No {status_text.lower()} appointments found")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_results_label)
            return

        for appointment in filtered_appointments:
            card = self.create_appointment_card(appointment)
            self.appointments_cards_layout.addWidget(card)

        self.appointments_cards_layout.addStretch()

    def create_appointment_card(self, appointment_data):
        """Create an appointment card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Top row: Patient, Date, Time
        top_row = QHBoxLayout()

        patient_label = QLabel(f"Patient: {appointment_data.get('patient', 'N/A')}")
        patient_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        patient_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        patient_label.setWordWrap(True)

        date_str = appointment_data.get('date', 'N/A')
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            formatted_date = date_obj.strftime("%b %d, %Y")
        except:
            try:
                date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                formatted_date = date_obj.strftime("%b %d, %Y")
            except:
                formatted_date = date_str

        date_label = QLabel(f"Date: {formatted_date}")
        date_label.setFont(QFont("Arial", 10))
        date_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        time_label = QLabel(f"Time: {appointment_data.get('time', 'N/A')}")
        time_label.setFont(QFont("Arial", 10))
        time_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        top_row.addWidget(patient_label, 1)
        top_row.addSpacing(20)
        top_row.addWidget(date_label)
        top_row.addSpacing(20)
        top_row.addWidget(time_label)

        layout.addLayout(top_row)

        # Middle row: Dentist, Service, Status
        middle_row = QHBoxLayout()

        dentist_label = QLabel(f"Dentist: {appointment_data.get('dentist', 'N/A')}")
        dentist_label.setFont(QFont("Arial", 10))
        dentist_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        service_label = QLabel(f"Service: {appointment_data.get('service', 'N/A')}")
        service_label.setFont(QFont("Arial", 10))
        service_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        service_label.setWordWrap(True)

        status = appointment_data.get('status', 'Pending')
        status_label = QLabel(status)
        status_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))

        if status == 'Confirmed':
            status_label.setStyleSheet("""
                QLabel {
                    color: #155724;
                    background-color: #D4EDDA;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)
        elif status == 'Pending':
            status_label.setStyleSheet("""
                QLabel {
                    color: #856404;
                    background-color: #FFF3CD;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)
        elif status == 'Cancelled':
            status_label.setStyleSheet("""
                QLabel {
                    color: #721C24;
                    background-color: #F8D7DA;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)
        elif status == 'Completed':
            status_label.setStyleSheet("""
                QLabel {
                    color: #0C5460;
                    background-color: #D1ECF1;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)

        middle_row.addWidget(dentist_label, 1)
        middle_row.addSpacing(20)
        middle_row.addWidget(service_label, 1)
        middle_row.addSpacing(20)
        middle_row.addWidget(status_label)

        layout.addLayout(middle_row)

        # Bottom row: Action buttons
        bottom_row = QHBoxLayout()

        buttons_container = QHBoxLayout()
        buttons_container.setSpacing(5)

        action_buttons = [
            ("view", functools.partial(self.view_appointment_details, appointment_data)),
            ("edit", functools.partial(self.edit_appointment_details, appointment_data)),
        ]

        if status in ['Confirmed', 'Pending']:
            action_buttons.append(("cancel", functools.partial(self.cancel_appointment, appointment_data.get('id'))))

        action_buttons.append(("delete", functools.partial(self.delete_appointment, appointment_data.get('id'))))

        for btn_type, callback in action_buttons:
            btn = QPushButton()
            btn.setFixedSize(35, 35)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            if btn_type == "view":
                btn.setToolTip("View Details")
            elif btn_type == "edit":
                btn.setToolTip("Edit Appointment")
            elif btn_type == "cancel":
                btn.setToolTip("Cancel Appointment")
            elif btn_type == "delete":
                btn.setToolTip("Delete Appointment")

            self.load_icon_for_button(btn_type, btn)
            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addStretch()
        bottom_row.addLayout(buttons_container)

        layout.addLayout(bottom_row)

        return card

    def load_icon_for_button(self, btn_type, button, size=20):
        """Load icon for button"""
        try:
            if IMAGE_UTILS_AVAILABLE:
                icon = load_icon(f"{btn_type}_icon.png")
                if not icon.isNull():
                    button.setIcon(icon)
                    button.setIconSize(QSize(size, size))
                    button.setStyleSheet("""
                        QPushButton {
                            background-color: #F0F0F0;
                            border-radius: 5px;
                            border: none;
                        }
                        QPushButton:hover {
                            background-color: #E0E0E0;
                        }
                    """)
                else:
                    button.setText(btn_type.capitalize()[:1])
                    button.setStyleSheet("""
                        QPushButton {
                            background-color: #F0F0F0;
                            border-radius: 5px;
                            font-size: 9px;
                            color: #0B3558;
                            font-weight: bold;
                        }
                        QPushButton:hover {
                            background-color: #E0E0E0;
                        }
                    """)
            else:
                button.setText(btn_type.capitalize()[:1])
                button.setStyleSheet("""
                    QPushButton {
                        background-color: #F0F0F0;
                        border-radius: 5px;
                        font-size: 9px;
                        color: #0B3558;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #E0E0E0;
                    }
                """)
        except:
            button.setText(btn_type.capitalize()[:1])
            button.setStyleSheet("""
                QPushButton {
                    background-color: #F0F0F0;
                    border-radius: 5px;
                    font-size: 9px;
                    color: #0B3558;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #E0E0E0;
                }
            """)

    def search_appointments_cards(self, search_text=""):
        """Search appointments"""
        self.refresh_appointments.emit()

    def view_appointment_details(self, appointment):
        """View appointment details"""
        details = f"""
        <b>Appointment Details</b><br><br>
        <b>Patient:</b> {appointment.get('patient', 'N/A')}<br>
        <b>Email:</b> {appointment.get('email', 'N/A')}<br>
        <b>Date:</b> {appointment.get('date', 'N/A')}<br>
        <b>Time:</b> {appointment.get('time', 'N/A')}<br>
        <b>Dentist:</b> {appointment.get('dentist', 'N/A')}<br>
        <b>Service:</b> {appointment.get('service', 'N/A')}<br>
        <b>Cost:</b> {appointment.get('cost', 'N/A')}<br>
        <b>Status:</b> {appointment.get('status', 'N/A')}<br>
        <b>Created:</b> {appointment.get('created_at', 'N/A')}
        """

        msg = QMessageBox()
        msg.setWindowTitle("Appointment Details")
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(details)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def edit_appointment_details(self, appointment):
        """Edit appointment details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Appointment: {appointment.get('patient', 'N/A')}")
        dialog.setFixedSize(400, 550)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLabel {
                background-color: transparent;
                color: #0B3558;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel(f"Edit Appointment")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Patient field
        patient_field_layout = QVBoxLayout()
        patient_field_layout.setSpacing(8)
        patient_label = QLabel("Patient Name *")
        patient_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        patient_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        patient_input = QLineEdit()
        patient_input.setText(appointment.get('patient', ''))
        patient_input.setFixedHeight(38)
        patient_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        patient_field_layout.addWidget(patient_label)
        patient_field_layout.addWidget(patient_input)
        form_layout.addLayout(patient_field_layout)

        # Email field
        email_field_layout = QVBoxLayout()
        email_field_layout.setSpacing(8)
        email_label = QLabel("Email *")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        email_input = QLineEdit()
        email_input.setText(appointment.get('email', ''))
        email_input.setFixedHeight(38)
        email_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        email_field_layout.addWidget(email_label)
        email_field_layout.addWidget(email_input)
        form_layout.addLayout(email_field_layout)

        # Date field
        date_field_layout = QVBoxLayout()
        date_field_layout.setSpacing(8)
        date_label = QLabel("Date *")
        date_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        date_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        date_input = QLineEdit()
        date_input.setText(appointment.get('date', ''))
        date_input.setPlaceholderText("YYYY-MM-DD")
        date_input.setFixedHeight(38)
        date_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        date_field_layout.addWidget(date_label)
        date_field_layout.addWidget(date_input)
        form_layout.addLayout(date_field_layout)

        # Time field
        time_field_layout = QVBoxLayout()
        time_field_layout.setSpacing(8)
        time_label = QLabel("Time *")
        time_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        time_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        time_input = QLineEdit()
        time_input.setText(appointment.get('time', ''))
        time_input.setPlaceholderText("HH:MM AM/PM")
        time_input.setFixedHeight(38)
        time_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        time_field_layout.addWidget(time_label)
        time_field_layout.addWidget(time_input)
        form_layout.addLayout(time_field_layout)

        # Cost field
        cost_field_layout = QVBoxLayout()
        cost_field_layout.setSpacing(8)
        cost_label = QLabel("Cost *")
        cost_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        cost_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        cost_input = QLineEdit()
        cost_input.setText(appointment.get('cost', '').replace('₱', ''))
        cost_input.setPlaceholderText("0.00")
        cost_input.setFixedHeight(38)
        cost_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)
        cost_validator = QDoubleValidator(0, 999999.99, 2)
        cost_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        cost_input.setValidator(cost_validator)

        cost_field_layout.addWidget(cost_label)
        cost_field_layout.addWidget(cost_input)
        form_layout.addLayout(cost_field_layout)

        # Status field
        status_field_layout = QVBoxLayout()
        status_field_layout.setSpacing(8)
        status_label = QLabel("Status *")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_combo = QComboBox()
        status_combo.addItems(["Pending", "Confirmed", "Completed", "Cancelled"])
        status_combo.setCurrentText(appointment.get('status', 'Pending'))
        status_combo.setFixedHeight(38)
        status_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QComboBox:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        status_field_layout.addWidget(status_label)
        status_field_layout.addWidget(status_combo)
        form_layout.addLayout(status_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(100, 38)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #B0B0B0;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #8C8C8C;
            }
        """)
        cancel_btn.clicked.connect(dialog.reject)

        save_btn = QPushButton("Save Changes")
        save_btn.setFixedSize(120, 38)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        save_btn.clicked.connect(lambda: self.save_appointment_changes(
            appointment.get('id'),
            {
                'patient': patient_input.text().strip(),
                'email': email_input.text().strip(),
                'date': date_input.text().strip(),
                'time': time_input.text().strip(),
                'cost': f"₱{cost_input.text().strip()}",
                'status': status_combo.currentText(),
                'service': appointment.get('service', ''),
                'dentist': appointment.get('dentist', '')
            },
            dialog
        ))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_appointment_changes(self, appointment_id, appointment_data, dialog):
        """Save edited appointment changes"""
        if not appointment_data['patient'] or not appointment_data['email']:
            QMessageBox.warning(self, "Validation Error", "Patient name and email are required.")
            return

        if not appointment_data['date']:
            QMessageBox.warning(self, "Validation Error", "Date is required.")
            return

        if not appointment_data['time']:
            QMessageBox.warning(self, "Validation Error", "Time is required.")
            return

        if not appointment_data['cost'] or appointment_data['cost'] == '₱':
            QMessageBox.warning(self, "Validation Error", "Cost is required.")
            return

        self.edit_appointment_signal.emit(appointment_data)
        dialog.accept()

    def cancel_appointment(self, appointment_id):
        """Cancel an appointment"""
        self.cancel_appointment_signal.emit(appointment_id)

    def delete_appointment(self, appointment_id):
        """Delete an appointment"""
        self.delete_appointment_signal.emit(appointment_id)

    def show_add_appointment_dialog(self):
        """Show dialog to add new appointment"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Appointment")
        dialog.setFixedSize(400, 700)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLabel {
                background-color: transparent;
                color: #0B3558;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("Add New Appointment")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Patient Name
        patient_field_layout = QVBoxLayout()
        patient_field_layout.setSpacing(8)
        patient_label = QLabel("Patient Name *")
        patient_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        patient_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        patient_input = QLineEdit()
        patient_input.setPlaceholderText("Enter patient's full name")
        patient_input.setFixedHeight(38)
        patient_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        patient_field_layout.addWidget(patient_label)
        patient_field_layout.addWidget(patient_input)
        form_layout.addLayout(patient_field_layout)

        # Email
        email_field_layout = QVBoxLayout()
        email_field_layout.setSpacing(8)
        email_label = QLabel("Email *")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        email_input = QLineEdit()
        email_input.setPlaceholderText("patient@example.com")
        email_input.setFixedHeight(38)
        email_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        email_field_layout.addWidget(email_label)
        email_field_layout.addWidget(email_input)
        form_layout.addLayout(email_field_layout)

        # Date
        date_field_layout = QVBoxLayout()
        date_field_layout.setSpacing(8)
        date_label = QLabel("Date *")
        date_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        date_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        date_input = QLineEdit()
        date_input.setPlaceholderText("YYYY-MM-DD")
        date_input.setFixedHeight(38)
        date_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        date_field_layout.addWidget(date_label)
        date_field_layout.addWidget(date_input)
        form_layout.addLayout(date_field_layout)

        # Time
        time_field_layout = QVBoxLayout()
        time_field_layout.setSpacing(8)
        time_label = QLabel("Time *")
        time_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        time_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        time_input = QLineEdit()
        time_input.setPlaceholderText("HH:MM AM/PM")
        time_input.setFixedHeight(38)
        time_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        time_field_layout.addWidget(time_label)
        time_field_layout.addWidget(time_input)
        form_layout.addLayout(time_field_layout)

        # Service
        service_field_layout = QVBoxLayout()
        service_field_layout.setSpacing(8)
        service_label = QLabel("Service *")
        service_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        service_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        service_combo = QComboBox()
        services = [
            "Dental Filling", "Dental Implant", "Emergency Visit", "Orthodontic Braces",
            "Root Canal", "Veneers", "Dental X-Ray", "Gum Treatment",
            "Pediatric Check-Up", "Teeth Whitening", "Wisdom Tooth Removal"
        ]
        for service in services:
            service_combo.addItem(service)
        service_combo.setFixedHeight(38)
        service_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QComboBox:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        service_field_layout.addWidget(service_label)
        service_field_layout.addWidget(service_combo)
        form_layout.addLayout(service_field_layout)

        # Dentist
        dentist_field_layout = QVBoxLayout()
        dentist_field_layout.setSpacing(8)
        dentist_label = QLabel("Dentist *")
        dentist_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        dentist_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        dentist_combo = QComboBox()
        dentist_combo.addItems(["Dr. Emily White", "Dr. James Smith", "Dr. Sarah Johnson", "Dr. Michael Brown"])
        dentist_combo.setFixedHeight(38)
        dentist_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QComboBox:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        dentist_field_layout.addWidget(dentist_label)
        dentist_field_layout.addWidget(dentist_combo)
        form_layout.addLayout(dentist_field_layout)

        # Cost field
        cost_field_layout = QVBoxLayout()
        cost_field_layout.setSpacing(8)
        cost_label = QLabel("Cost *")
        cost_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        cost_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        cost_input = QLineEdit()
        cost_input.setPlaceholderText("0.00")
        cost_input.setFixedHeight(38)
        cost_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)
        cost_validator = QDoubleValidator(0, 999999.99, 2)
        cost_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        cost_input.setValidator(cost_validator)

        cost_field_layout.addWidget(cost_label)
        cost_field_layout.addWidget(cost_input)
        form_layout.addLayout(cost_field_layout)

        # Status
        status_field_layout = QVBoxLayout()
        status_field_layout.setSpacing(8)
        status_label = QLabel("Status *")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_combo = QComboBox()
        status_combo.addItems(["Pending", "Confirmed", "Completed"])
        status_combo.setCurrentText("Pending")
        status_combo.setFixedHeight(38)
        status_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QComboBox:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
        """)

        status_field_layout.addWidget(status_label)
        status_field_layout.addWidget(status_combo)
        form_layout.addLayout(status_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(100, 40)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #E15554;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        cancel_btn.clicked.connect(dialog.reject)

        save_btn = QPushButton("Save Appointment")
        save_btn.setFixedSize(130, 40)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        save_btn.clicked.connect(lambda: self.save_new_appointment(
            {
                'patient': patient_input.text().strip(),
                'email': email_input.text().strip(),
                'date': date_input.text().strip(),
                'time': time_input.text().strip(),
                'service': service_combo.currentText(),
                'dentist': dentist_combo.currentText(),
                'cost': f"₱{cost_input.text().strip()}",
                'status': status_combo.currentText()
            },
            dialog
        ))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_new_appointment(self, appointment_data, dialog):
        """Save new appointment"""
        if not appointment_data['patient'] or not appointment_data['email']:
            QMessageBox.warning(self, "Validation Error", "Patient name and email are required.")
            return

        if not appointment_data['date']:
            QMessageBox.warning(self, "Validation Error", "Date is required.")
            return

        if not appointment_data['time']:
            QMessageBox.warning(self, "Validation Error", "Time is required.")
            return

        if not appointment_data['cost'] or appointment_data['cost'] == '₱':
            QMessageBox.warning(self, "Validation Error", "Cost is required.")
            return

        self.confirm_appointment.emit(appointment_data)
        dialog.accept()

    # ==================== PATIENTS PAGE - EXACT COPY FROM ADMIN ====================
    def create_patients_page(self):
        """Create the patients management page - EXACT COPY FROM ADMIN"""
        patients_widget = QWidget()
        patients_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(patients_widget)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(12)

        title = QLabel("Patient Management")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(title)

        subtitle = QLabel("View and manage patient records. Search by name, email, or phone.")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle.setWordWrap(True)
        main_layout.addWidget(subtitle)

        # Search and buttons
        top_buttons_container = QWidget()
        top_buttons_container.setStyleSheet("background-color: #D2D4DA;")
        top_buttons_layout = QHBoxLayout(top_buttons_container)
        top_buttons_layout.setContentsMargins(0, 0, 0, 0)
        top_buttons_layout.setSpacing(10)

        self.patient_search_input = QLineEdit()
        self.patient_search_input.setPlaceholderText("Search patients by name, email, phone, age, or sex...")
        self.patient_search_input.setFixedHeight(35)
        self.patient_search_input.setStyleSheet("""
            QLineEdit {
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 2px solid #CCCCCC;
                padding: 0 12px;
                font-size: 11px;
                color: #0B3558;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 2px solid #0B3558;
            }
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        self.patient_search_input.textChanged.connect(self.search_patients_cards)

        search_btn = QPushButton()
        search_btn.setFixedSize(35, 35)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        try:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        except:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        search_btn.clicked.connect(lambda: self.search_patients_cards(self.patient_search_input.text()))

        add_patient_btn = QPushButton()
        add_patient_btn.setFixedSize(35, 35)
        add_patient_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        try:
            add_patient_btn.setText("+")
            add_patient_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        except:
            add_patient_btn.setText("+")
            add_patient_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        add_patient_btn.setToolTip("Add New Patient")
        add_patient_btn.clicked.connect(self.add_patient_signal.emit)

        top_buttons_layout.addWidget(self.patient_search_input)
        top_buttons_layout.addWidget(search_btn)
        top_buttons_layout.addWidget(add_patient_btn)
        top_buttons_layout.addStretch()

        main_layout.addWidget(top_buttons_container)

        # Patients cards scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #D2D4DA;
            }
            QScrollBar:vertical {
                background-color: #EAECEE;
                width: 8px;
                border-radius: 4px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #0B3558;
                border-radius: 4px;
                min-height: 20px;
            }
        """)

        self.patients_cards_container = QWidget()
        self.patients_cards_container.setStyleSheet("background-color: #D2D4DA;")
        self.patients_cards_layout = QVBoxLayout(self.patients_cards_container)
        self.patients_cards_layout.setSpacing(15)
        self.patients_cards_layout.setContentsMargins(5, 5, 5, 5)
        self.patients_cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.patients_cards_container)
        main_layout.addWidget(scroll_area, 1)

        self.stacked_widget.addWidget(patients_widget)

    def load_patients_cards(self, patients=None):
        """Load patients as CARDS"""
        while self.patients_cards_layout.count():
            item = self.patients_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if patients is None:
            patients = []

        if not patients:
            no_patients_label = QLabel("No patients found")
            no_patients_label.setFont(QFont("Arial", 14))
            no_patients_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_patients_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.patients_cards_layout.addWidget(no_patients_label)
            return

        for patient in patients:
            card = self.create_patient_card(patient)
            self.patients_cards_layout.addWidget(card)

        self.patients_cards_layout.addStretch()

    def create_patient_card(self, patient_data):
        """Create a patient card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Top row: Name
        top_row = QHBoxLayout()

        name_label = QLabel(f"Name: {patient_data.get('name', 'N/A')}")
        name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        name_label.setWordWrap(True)

        top_row.addWidget(name_label, 1)
        layout.addLayout(top_row)

        # Middle row: Age, Sex, Email
        middle_row = QHBoxLayout()

        age_sex_label = QLabel(f"Age: {patient_data.get('age', 'N/A')} | Sex: {patient_data.get('sex', 'N/A')}")
        age_sex_label.setFont(QFont("Arial", 9))
        age_sex_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        email_label = QLabel(f"Email: {patient_data.get('email', 'N/A')}")
        email_label.setFont(QFont("Arial", 9))
        email_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        email_label.setWordWrap(True)

        middle_row.addWidget(age_sex_label)
        middle_row.addSpacing(20)
        middle_row.addWidget(email_label, 1)
        layout.addLayout(middle_row)

        # Bottom row: Phone, Action buttons
        bottom_row = QHBoxLayout()

        phone_label = QLabel(f"Phone: {patient_data.get('phone', 'N/A')}")
        phone_label.setFont(QFont("Arial", 9))
        phone_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        phone_label.setWordWrap(True)

        bottom_row.addWidget(phone_label, 1)

        buttons_container = QHBoxLayout()
        buttons_container.setSpacing(5)

        action_buttons = [
            ("view", functools.partial(self.view_patient_details, patient_data)),
            ("edit", functools.partial(self.edit_patient_details, patient_data)),
            ("delete", functools.partial(self.delete_patient, patient_data))
        ]

        for btn_type, callback in action_buttons:
            btn = QPushButton()
            btn.setFixedSize(35, 35)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            if btn_type == "view":
                btn.setToolTip("View Details")
            elif btn_type == "edit":
                btn.setToolTip("Edit Patient")
            elif btn_type == "delete":
                btn.setToolTip("Delete Patient")

            self.load_icon_for_button(btn_type, btn)
            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addLayout(buttons_container)
        layout.addLayout(bottom_row)

        return card

    def search_patients_cards(self, search_text=""):
        """Search patients"""
        self.refresh_patients.emit()

    def view_patient_details(self, patient):
        """View patient details"""
        self.view_patient_details_signal.emit(patient)

    def edit_patient_details(self, patient):
        """Edit patient details"""
        self.edit_patient_signal.emit(patient)

    def delete_patient(self, patient):
        """Delete a patient"""
        self.delete_patient_signal.emit(patient.get('id'))

    # ==================== PROFILE PAGE ====================
    def create_profile_page(self):
        """Create the profile page"""
        profile_widget = QWidget()
        profile_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(profile_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        center_widget = QWidget()
        center_widget.setStyleSheet("background-color: transparent;")
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 50, 0, 0)
        center_layout.setSpacing(0)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        profile_frame = QFrame()
        profile_frame.setFixedSize(450, 550)
        profile_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
                border: none;
            }
        """)

        frame_layout = QVBoxLayout(profile_frame)
        frame_layout.setContentsMargins(40, 40, 40, 40)
        frame_layout.setSpacing(25)
        frame_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Edit Profile")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame_layout.addWidget(title)

        subtitle = QLabel("Edit My Profile")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet("color: #0B3558;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame_layout.addWidget(subtitle)

        frame_layout.addSpacing(20)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(20)

        # Full Name field
        name_layout = QVBoxLayout()
        name_layout.setSpacing(8)

        name_label = QLabel("Full Name:")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558;")

        self.profile_name_input = QLineEdit()
        self.profile_name_input.setText(self.staff_data.get('name', ''))
        self.profile_name_input.setFixedHeight(45)
        self.profile_name_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 10px;
                padding: 0 15px;
                font-size: 12px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        name_layout.addWidget(name_label)
        name_layout.addWidget(self.profile_name_input)
        form_layout.addLayout(name_layout)

        # Email field
        email_layout = QVBoxLayout()
        email_layout.setSpacing(8)

        email_label = QLabel("Email:")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558;")

        self.profile_email_input = QLineEdit()
        self.profile_email_input.setText(self.staff_data.get('email', ''))
        self.profile_email_input.setFixedHeight(45)
        self.profile_email_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 10px;
                padding: 0 15px;
                font-size: 12px;
                color: #000000;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        email_layout.addWidget(email_label)
        email_layout.addWidget(self.profile_email_input)
        form_layout.addLayout(email_layout)

        # Age and Sex in one row
        age_sex_layout = QHBoxLayout()
        age_sex_layout.setSpacing(20)

        # Age field
        age_layout = QVBoxLayout()
        age_layout.setSpacing(8)

        age_label = QLabel("Age / Sex:")
        age_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        age_label.setStyleSheet("color: #0B3558;")

        self.profile_age_input = QLineEdit()
        self.profile_age_input.setText(str(self.staff_data.get('age', '')))
        self.profile_age_input.setFixedHeight(45)
        self.profile_age_input.setStyleSheet("""
            QLineEdit {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 10px;
                padding: 0 15px;
                font-size: 12px;
                color: #000000;
                width: 100px;
            }
            QLineEdit:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)
        self.profile_age_input.setValidator(QIntValidator(1, 120))

        age_layout.addWidget(age_label)
        age_layout.addWidget(self.profile_age_input)
        age_sex_layout.addLayout(age_layout)

        dots_label = QLabel("·  ·")
        dots_label.setFont(QFont("Arial", 16))
        dots_label.setStyleSheet("color: #0B3558;")
        dots_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        age_sex_layout.addWidget(dots_label)

        # Sex field
        sex_layout = QVBoxLayout()
        sex_layout.setSpacing(8)

        sex_label = QLabel("Sex:")
        sex_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        sex_label.setStyleSheet("color: #0B3558;")

        self.profile_sex_combo = QComboBox()
        self.profile_sex_combo.addItems(["Female", "Male", "Other", "Prefer not to say"])
        self.profile_sex_combo.setCurrentText(self.staff_data.get('sex', 'Female'))
        self.profile_sex_combo.setFixedHeight(45)
        self.profile_sex_combo.setStyleSheet("""
            QComboBox {
                background-color: #F0F0F0;
                border: 2px solid #CCCCCC;
                border-radius: 10px;
                padding: 0 15px;
                font-size: 12px;
                color: #000000;
            }
            QComboBox:focus {
                border: 2px solid #0B3558;
                background-color: #E0E0E0;
            }
        """)

        sex_layout.addWidget(sex_label)
        sex_layout.addWidget(self.profile_sex_combo)
        age_sex_layout.addLayout(sex_layout)

        form_layout.addLayout(age_sex_layout)
        frame_layout.addLayout(form_layout)

        frame_layout.addSpacing(40)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        save_btn = QPushButton("Save")
        save_btn.setFixedSize(120, 45)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
                padding: 10px;
                border: none;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        save_btn.clicked.connect(self.save_profile_clicked)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(120, 45)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff0000;
                color: white;
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
                padding: 10px;
                border: none;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """)
        cancel_btn.clicked.connect(lambda: self.dashboard_selected.emit())

        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        frame_layout.addLayout(button_layout)

        center_layout.addWidget(profile_frame, alignment=Qt.AlignmentFlag.AlignCenter)
        center_layout.addStretch()

        main_layout.addWidget(center_widget)
        self.stacked_widget.addWidget(profile_widget)

    def save_profile_clicked(self):
        """Handle save profile button click"""
        name = self.profile_name_input.text().strip()
        email = self.profile_email_input.text().strip()
        age = self.profile_age_input.text().strip()
        sex = self.profile_sex_combo.currentText()

        user_data = {
            'name': name,
            'email': email,
            'age': int(age) if age.isdigit() else 19,
            'sex': sex,
            'phone': self.staff_data.get('phone', ''),
            'id': self.staff_data.get('id')
        }

        self.save_profile.emit(user_data)

    def update_profile_data(self, staff_data):
        """Update profile data in form"""
        self.staff_data = staff_data
        self.profile_name_input.setText(staff_data.get('name', ''))
        self.profile_email_input.setText(staff_data.get('email', ''))
        self.profile_age_input.setText(str(staff_data.get('age', '')))
        self.profile_sex_combo.setCurrentText(staff_data.get('sex', 'Female'))

    def show_message(self, title, message, is_error=True):
        """Show message dialog"""
        dialog = MessageDialog(title, message, is_error, self)
        dialog.exec()

    def show_confirmation(self, title, message):
        """Show confirmation dialog"""
        reply = QMessageBox.question(self, title, message,
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return reply == QMessageBox.StandardButton.Yes