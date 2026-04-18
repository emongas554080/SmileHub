import os
import functools
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QFrame, QLineEdit, QPushButton, QGridLayout,
    QCalendarWidget, QMessageBox, QScrollArea, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit,
    QCheckBox, QGroupBox, QTextEdit, QTabWidget, QStackedWidget, QDialog, QSizePolicy,
    QFileDialog, QApplication
)
from PyQt6.QtGui import QFont, QPixmap, QColor, QIcon, QPainter, QBrush, QPen, QConicalGradient, QIntValidator, \
    QRegularExpressionValidator, QDoubleValidator
from PyQt6.QtCore import Qt, QDate, QRect, QRegularExpression, QSize


class AdminDashboardWindow(QWidget):
    def __init__(self, controller, admin_data):
        super().__init__()
        self.controller = controller
        self.admin_data = admin_data
        self.setWindowTitle(f"Admin Dashboard - Smile Hub ({admin_data.get('name', 'Admin')})")

        # Set initial position and size
        self.setGeometry(100, 100, 1200, 700)
        self.setMinimumSize(1000, 600)

        # Center the window on screen
        self.center_on_screen()

        # GLOBAL STYLE SHEET
        self.setStyleSheet("""
            QLabel {
                background-color: transparent;
                color: #0B3558;
            }
            QWidget {
                background-color: #D2D4DA;
                font-family: Arial;
            }
        """)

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
            images_dir = os.path.join(os.path.dirname(__file__), "../images")
            logo_path = os.path.join(images_dir, "logo.png")

            if os.path.exists(logo_path):
                pixmap = QPixmap(logo_path).scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                                   Qt.TransformationMode.SmoothTransformation)
            else:
                pixmap = QPixmap("logo.png").scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
                                                    Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap)
        except:
            logo_label.setText("🦷")
            logo_label.setStyleSheet("font-size: 30px; color: white; qproperty-alignment: AlignCenter;")
        logo_label.setFixedHeight(50)

        hub_title = QLabel("SMILE HUB")
        hub_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        hub_title.setStyleSheet("font-size: 14px; color: white;")
        sidebar_layout.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(hub_title, alignment=Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addSpacing(15)

## report menu_label Step2 Detects when the user clicks the Reports button and triggers the page switching mechanism.
        def menu_label(text, icon_path, callback=None):
            lbl = QPushButton()
            lbl.setText(text)
            lbl.setFont(QFont("Arial", 12))

            # Try to load PNG icon
            try:
                icon_full_path = os.path.join(os.path.dirname(__file__), "../images", icon_path)
                if os.path.exists(icon_full_path):
                    icon = QIcon(icon_full_path)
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

        # Menu items
        self.dashboard_label = menu_label("Dashboard", "dashboard_icon.png", callback=lambda: self.switch_to_page(0))
        self.user_management_label = menu_label("User Management", "users_icon.png",
                                                callback=lambda: self.switch_to_page(1))
        self.appointments_label = menu_label("Appointments", "appointments_icon.png",
                                             callback=lambda: self.switch_to_page(2))
        self.services_label = menu_label("Services", "services_icon.png", callback=lambda: self.switch_to_page(3))
        self.patients_label = menu_label("Patients", "patients_icon.png", callback=lambda: self.switch_to_page(4))
        self.activity_log_label = menu_label("Activity Log", "activity_icon.png",
                                             callback=lambda: self.switch_to_page(5))
        # report button Step1 Creates a clickable "Reports" button in the sidebar menu that users can interact with.
        self.reports_label = menu_label("Reports", "reports_icon.png", callback=lambda: self.switch_to_page(6))
        # Profile tab removed from sidebar

        sidebar_layout.addWidget(self.dashboard_label)
        sidebar_layout.addWidget(self.user_management_label)
        sidebar_layout.addWidget(self.appointments_label)
        sidebar_layout.addWidget(self.services_label)
        sidebar_layout.addWidget(self.patients_label)
        sidebar_layout.addWidget(self.activity_log_label)
        sidebar_layout.addWidget(self.reports_label)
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
        logout_btn.clicked.connect(self.show_logout_confirmation)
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
        self.create_user_management_page()
        self.create_appointments_page()
        self.create_services_page()
        self.create_patients_page()
        self.create_activity_log_page()
        self.create_reports_page()
        self.create_profile_page()

        main_content_layout.addWidget(self.stacked_widget)

        # Add widgets to main layout
        main_h_layout.addWidget(sidebar)
        main_h_layout.addWidget(main_content_widget)
        main_h_layout.setStretch(1, 1)
        self.setLayout(main_h_layout)

        # Set initial active menu
        self.set_active_menu(0)

    def center_on_screen(self):
        """Center the window on the screen"""
        screen_geometry = QApplication.primaryScreen().geometry()
        window_geometry = self.frameGeometry()
        window_geometry.moveCenter(screen_geometry.center())
        self.move(window_geometry.topLeft())

    def show_logout_confirmation(self):
        """Show logout confirmation dialog"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Confirm Logout")
        dialog.setFixedSize(350, 150)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
                border-radius: 10px;
                border: 2px solid #0B3558;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Message
        message = QLabel("Are you sure you want to logout?")
        message.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        message.setStyleSheet("color: #000000; background-color: transparent;")
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(100, 35)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #B0B0B0;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #8C8C8C;
            }
        """)
        cancel_btn.clicked.connect(dialog.reject)

        ok_btn = QPushButton("OK")
        ok_btn.setFixedSize(100, 35)
        ok_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff0000;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """)
        ok_btn.clicked.connect(lambda: self.confirm_logout(dialog))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(ok_btn)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        dialog.exec()

    def confirm_logout(self, dialog):
        """Handle logout confirmation"""
        dialog.accept()
        self.controller.logout()

    def set_active_menu(self, index):
        """Set active menu style"""
        menus = [
            self.dashboard_label,
            self.user_management_label,
            self.appointments_label,
            self.services_label,
            self.patients_label,
            self.activity_log_label,
            self.reports_label
            # profile_label removed from sidebar
        ]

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
## Step3 report switch page_method Changes the main content area from the current page to the Reports page (index 6) and calls the data loading method.
    def switch_to_page(self, index):
        """Switch to a different page"""
        self.stacked_widget.setCurrentIndex(index)

        # Update active menu only for sidebar items (0-6)
        if index < 7:
            self.set_active_menu(index)
        else:
            # If switching to profile page (index 7), clear all menu highlights
            self.set_active_menu(-1)

        # Refresh data when switching to pages
        if index == 0:  # Dashboard page
            self.load_dashboard_data()
        elif index == 1:  # User Management page
            self.load_users_cards()
        elif index == 2:  # Appointments page
            self.load_appointments_cards()
        elif index == 3:  # Services page
            self.load_services_cards()
        elif index == 4:  # Patients page
            self.load_patients_cards()
        elif index == 5:  # Activity Log page
            self.load_activity_logs_cards()
        elif index == 6:  # Reports page
            self.load_reports_data()
        elif index == 7:  # Profile page
            self.load_profile_data()

    # ---------------------------------------------------------
    # PAGE 0: DASHBOARD
    # ---------------------------------------------------------
    def create_dashboard_page(self):
        """Create the admin dashboard page"""
        dashboard_widget = QWidget()
        dashboard_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        dashboard_layout = QVBoxLayout(dashboard_widget)
        dashboard_layout.setContentsMargins(20, 0, 20, 15)
        dashboard_layout.setSpacing(20)

        # ==================== WELCOME PANEL ====================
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

        welcome_title = QLabel(f"Welcome, {self.admin_data.get('name', 'Admin')}!")
        welcome_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        welcome_title.setStyleSheet("color: white; margin-bottom: 3px;")

        welcome_subtitle = QLabel("Manage dental appointments, services, and patient records")
        welcome_subtitle.setFont(QFont("Arial", 9))
        welcome_subtitle.setStyleSheet("color: white;")

        welcome_container.addWidget(welcome_title)
        welcome_container.addWidget(welcome_subtitle)

        panel_layout.addLayout(welcome_container)
        panel_layout.addStretch()

        # Profile icon button INSIDE the welcome panel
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
        self.profile_icon_btn.clicked.connect(lambda: self.switch_to_page(7))  # Profile is now page 7

        # Load profile icon
        try:
            images_dir = os.path.join(os.path.dirname(__file__), "../images")
            icon_path = os.path.join(images_dir, "profile_icon.png")
            if os.path.exists(icon_path):
                icon = QIcon(icon_path)
                self.profile_icon_btn.setIcon(icon)
                self.profile_icon_btn.setIconSize(QSize(28, 28))
            else:
                # Fallback to text icon
                self.profile_icon_btn.setText("👤")
                self.profile_icon_btn.setFont(QFont("Arial", 16))
                self.profile_icon_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0B3558;
                        color: white;
                        border: 2px solid white;
                        border-radius: 25px;
                        padding: 0px;
                        font-size: 18px;
                    }
                    QPushButton:hover {
                        background-color: #0A2D4B;
                        border: 2px solid white;
                        border-radius: 25px;
                    }
                """)
        except:
            # Fallback to text icon
            self.profile_icon_btn.setText("👤")
            self.profile_icon_btn.setFont(QFont("Arial", 16))
            self.profile_icon_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0B3558;
                    color: white;
                    border: 2px solid white;
                    border-radius: 25px;
                    padding: 0px;
                    font-size: 18px;
                }
                QPushButton:hover {
                    background-color: #0A2D4B;
                    border: 2px solid white;
                    border-radius: 25px;
                }
            """)

        panel_layout.addWidget(self.profile_icon_btn)

        dashboard_layout.addWidget(welcome_panel)

        # ==================== 3-CARD SUMMARY BAR ====================
        summary_container = QWidget()
        summary_container.setStyleSheet("background-color: #D2D4DA;")
        summary_layout = QHBoxLayout(summary_container)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(15)

        # Card 1: Total Appointments (from reports page)
        self.card1_appointments = self.create_report_summary_card_compact(
            "Total Appointments",
            "#4F46E5"  # Indigo color
        )
        summary_layout.addWidget(self.card1_appointments)

        # Card 2: Total Patients (from reports page)
        self.card2_patients = self.create_report_summary_card_compact(
            "Total Patients",
            "#10B981"  # Emerald color
        )
        summary_layout.addWidget(self.card2_patients)

        # Card 3: Total Revenue - With pie chart visualization
        self.card3_revenue = self.create_revenue_card_with_pie_chart()
        summary_layout.addWidget(self.card3_revenue)

        dashboard_layout.addWidget(summary_container)

        # ==================== REVENUE BY SERVICE SECTION ====================
        revenue_widget = QWidget()
        revenue_widget.setStyleSheet("""
            background-color: #FFFFFF;
            border-radius: 10px;
            border: none;
        """)
        revenue_widget.setMinimumHeight(350)

        revenue_layout = QVBoxLayout(revenue_widget)
        revenue_layout.setContentsMargins(15, 15, 15, 15)
        revenue_layout.setSpacing(12)

        # Section header
        section_header = QHBoxLayout()
        section_title = QLabel("Revenue by Service")
        section_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        section_title.setStyleSheet("color: #0B3558; margin-top: 10px;")

        self.revenue_label = QLabel("Total Revenue: ₱0.00")
        self.revenue_label.setFont(QFont("Arial", 9))
        self.revenue_label.setStyleSheet("""
            QLabel {
                color: #0B3558;
                background-color: #F3F4F6;
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 9px;
            }
        """)

        view_reports_btn = QPushButton("View Reports →")
        view_reports_btn.setFixedSize(100, 30)
        view_reports_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                font-size: 11px;
                font-weight: bold;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
        """)
        view_reports_btn.clicked.connect(lambda: self.switch_to_page(6))

        section_header.addWidget(section_title)
        section_header.addWidget(self.revenue_label)
        section_header.addStretch()
        section_header.addWidget(view_reports_btn)

        revenue_layout.addLayout(section_header)

        # Create revenue pie chart
        self.revenue_chart_container = self.create_revenue_pie_chart_compact()
        revenue_layout.addWidget(self.revenue_chart_container, 1)

        dashboard_layout.addWidget(revenue_widget, 1)

        self.stacked_widget.addWidget(dashboard_widget)

        # Load initial data
        self.load_dashboard_data()

    def load_dashboard_data(self):
        """Load and update dashboard data"""
        try:
            # Get revenue statistics from controller
            revenue_stats = self.controller.get_revenue_statistics()
            total_revenue = revenue_stats['total_revenue']
            completed_count = revenue_stats['completed_count']

            # Get appointments and users from controller
            appointments = self.controller.get_all_appointments()
            users = self.controller.get_all_users()

            # Calculate statistics
            total_appointments = len(appointments)
            total_patients = len([u for u in users if u.get('role') == 'Patient'])

            # Count appointments by status - UPDATED to include Pending
            confirmed_count = len([a for a in appointments if a.get('status') == 'Confirmed'])
            pending_count = len([a for a in appointments if a.get('status') == 'Pending'])
            cancelled_count = len([a for a in appointments if a.get('status') == 'Cancelled'])
            completed_count_appointments = len([a for a in appointments if a.get('status') == 'Completed'])

            # Update Total Appointments card
            if hasattr(self, 'card1_appointments'):
                value_label = self.card1_appointments.findChild(QLabel, "value_label")
                subtitle_label = self.card1_appointments.findChild(QLabel, "subtitle_label")
                if value_label:
                    value_label.setText(f"{total_appointments}")
                if subtitle_label:
                    subtitle_label.setText(f"{confirmed_count} confirmed, {pending_count} pending")

            # Update Total Patients card
            if hasattr(self, 'card2_patients'):
                value_label = self.card2_patients.findChild(QLabel, "value_label")
                subtitle_label = self.card2_patients.findChild(QLabel, "subtitle_label")
                if value_label:
                    value_label.setText(f"{total_patients}")
                if subtitle_label:
                    # Count patients with appointments
                    patients_with_appointments = set()
                    for appointment in appointments:
                        patient_name = appointment.get('patient', '')
                        if patient_name:
                            patients_with_appointments.add(patient_name)
                    patients_with_appointments_count = len(patients_with_appointments)
                    subtitle_label.setText(f"{patients_with_appointments_count} have appointments")

            # Update Total Revenue card with pie chart visualization
            if hasattr(self, 'card3_revenue'):
                # Update the pie chart in revenue card
                self.update_revenue_card_pie_chart(total_revenue, completed_count_appointments)

            # Update revenue label in chart section
            if hasattr(self, 'revenue_label'):
                self.revenue_label.setText(f"Total Revenue: ₱{total_revenue:,.2f}")

            # Update the detailed revenue pie chart
            self.update_revenue_pie_chart_details(revenue_stats)

            # Show notification for pending appointments
            if pending_count > 0:
                # Create notification message
                notification_msg = QLabel(f"⚠️ {pending_count} appointments pending confirmation")
                notification_msg.setFont(QFont("Arial", 10, QFont.Weight.Bold))
                notification_msg.setStyleSheet("""
                    color: #856404; 
                    background-color: #FFF3CD; 
                    padding: 5px 10px; 
                    border-radius: 5px;
                    margin-top: 10px;
                """)
                notification_msg.setAlignment(Qt.AlignmentFlag.AlignCenter)

                # Add notification to dashboard if not already there
                if not hasattr(self, 'pending_notification_added'):
                    self.dashboard_widget.layout().insertWidget(3, notification_msg)
                    self.pending_notification_added = True

        except Exception as e:
            print(f"Error loading dashboard data: {e}")

    def create_report_summary_card_compact(self, title, color):
        """Create a COMPACT summary card for dashboard"""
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

    def create_revenue_card_with_pie_chart(self):
        """Create a revenue card with mini pie chart visualization"""
        card = QFrame()
        card.setMinimumHeight(120)
        card.setMinimumWidth(180)
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
            QLabel {
                color: #0B3558;
                background-color: transparent;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Title
        title_label = QLabel("Total Revenue")
        title_label.setFont(QFont("Arial", 10, QFont.Weight.Medium))
        title_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        # Content container
        content_layout = QHBoxLayout()
        content_layout.setSpacing(10)

        # Mini pie chart container
        self.mini_pie_chart_container = QWidget()
        self.mini_pie_chart_container.setFixedSize(50, 50)
        self.mini_pie_chart_container.setStyleSheet("background-color: transparent;")

        # Revenue value
        value_container = QVBoxLayout()
        value_container.setSpacing(3)

        self.revenue_value_label = QLabel("₱0.00")
        self.revenue_value_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.revenue_value_label.setStyleSheet("color: #F59E0B; background-color: transparent;")
        self.revenue_value_label.setObjectName("revenue_value_label")

        self.revenue_subtitle_label = QLabel("From 0 completed")
        self.revenue_subtitle_label.setFont(QFont("Arial", 9))
        self.revenue_subtitle_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        self.revenue_subtitle_label.setObjectName("revenue_subtitle_label")

        value_container.addWidget(self.revenue_value_label)
        value_container.addWidget(self.revenue_subtitle_label)

        content_layout.addWidget(self.mini_pie_chart_container)
        content_layout.addLayout(value_container, 1)

        layout.addWidget(title_label)
        layout.addLayout(content_layout)

        return card

    def update_revenue_card_pie_chart(self, total_revenue, completed_count):
        """Update the mini pie chart in revenue card"""
        # Update labels
        if hasattr(self, 'revenue_value_label'):
            self.revenue_value_label.setText(f"₱{total_revenue:,.2f}")

        if hasattr(self, 'revenue_subtitle_label'):
            self.revenue_subtitle_label.setText(f"From {completed_count} completed")

        # Create a mini pie chart
        if total_revenue > 0 and hasattr(self, 'mini_pie_chart_container'):
            # Create a simple pie chart representation
            class MiniPieChart(QWidget):
                def __init__(self, revenue, parent=None):
                    super().__init__(parent)
                    self.revenue = revenue
                    self.setFixedSize(50, 50)

                def paintEvent(self, event):
                    if self.revenue <= 0:
                        return

                    painter = QPainter(self)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

                    # Draw background circle
                    painter.setBrush(QBrush(QColor("#F0F0F0")))
                    painter.setPen(QPen(QColor("#CCCCCC"), 1))
                    painter.drawEllipse(5, 5, 40, 40)

                    # Draw revenue arc (gold color)
                    painter.setBrush(QBrush(QColor("#F59E0B")))
                    painter.setPen(QPen(QColor("#F59E0B"), 1))

                    # Calculate angle based on revenue (normalized for visualization)
                    # Use a fixed angle for visual effect since we don't have comparison
                    span_angle = 270 * 16  # 270 degrees for visual appeal
                    painter.drawPie(5, 5, 40, 40, 0, span_angle)

            # Clear existing widget
            for i in reversed(
                    range(
                        self.mini_pie_chart_container.layout().count() if self.mini_pie_chart_container.layout() else 0)):
                self.mini_pie_chart_container.layout().itemAt(i).widget().setParent(None)

            # Create and add new pie chart
            pie_chart = MiniPieChart(total_revenue, self.mini_pie_chart_container)
            self.mini_pie_chart_container.layout = QVBoxLayout(self.mini_pie_chart_container)
            self.mini_pie_chart_container.layout.setContentsMargins(0, 0, 0, 0)
            self.mini_pie_chart_container.layout.addWidget(pie_chart)

    def create_revenue_pie_chart_compact(self):
        """Create a COMPACT revenue pie chart"""
        # Main container
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        container.setMinimumHeight(350)

        main_layout = QVBoxLayout(container)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # Title section
        title_section = QVBoxLayout()
        title_section.setSpacing(5)

        title_label = QLabel("Revenue by Service")
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        subtitle_label = QLabel("Distribution of revenue across services")
        subtitle_label.setFont(QFont("Arial", 10))
        subtitle_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        title_section.addWidget(title_label)
        title_section.addWidget(subtitle_label)
        main_layout.addLayout(title_section)

        # Content area - will be populated by update_revenue_pie_chart_details
        self.revenue_chart_content = QWidget()
        self.revenue_chart_content.setStyleSheet("background-color: transparent;")
        self.revenue_chart_layout = QVBoxLayout(self.revenue_chart_content)
        self.revenue_chart_layout.setContentsMargins(0, 0, 0, 0)
        self.revenue_chart_layout.setSpacing(10)

        # Add placeholder
        placeholder = QLabel("Loading revenue data...")
        placeholder.setFont(QFont("Arial", 12))
        placeholder.setStyleSheet("color: #0B3558; background-color: transparent;")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setMinimumHeight(200)
        self.revenue_chart_layout.addWidget(placeholder)

        main_layout.addWidget(self.revenue_chart_content, 1)

        return container
## Step12
    def update_revenue_pie_chart_details(self, revenue_stats):
        """Update the detailed revenue pie chart with actual data"""
        # Clear existing content
        while self.revenue_chart_layout.count():
            item = self.revenue_chart_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Get revenue by service from stats
        revenue_by_service = revenue_stats.get('revenue_by_service', {})
        total_revenue = revenue_stats.get('total_revenue', 0.0)
        completed_count = revenue_stats.get('completed_count', 0)

        if revenue_by_service and total_revenue > 0:
            # Convert dict to list and sort by revenue
            service_list = [(name, data['revenue'], data['count']) for name, data in revenue_by_service.items()]
            top_services = sorted(service_list, key=lambda x: x[1], reverse=True)[:5]

            # Content area
            content_widget = QWidget()
            content_widget.setStyleSheet("background-color: transparent;")
            content_layout = QHBoxLayout(content_widget)
            content_layout.setContentsMargins(0, 0, 0, 0)
            content_layout.setSpacing(20)

            # Create a custom widget to draw the pie chart
            class PieChartWidget(QWidget):
                def __init__(self, data, colors, parent=None):
                    super().__init__(parent)
                    self.data = data
                    self.colors = colors
                    self.total = sum(item[1] for item in data)

                def paintEvent(self, event):
                    painter = QPainter(self)
                    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

                    rect = QRect(10, 10, 180, 180)

                    start_angle = 0
                    for i, (name, value, count) in enumerate(self.data):
                        span_angle = int(360 * 16 * (value / self.total))
                        color_index = i % len(self.colors)
                        painter.setBrush(QBrush(QColor(self.colors[color_index])))
                        painter.setPen(QPen(QColor(self.colors[color_index]), 1))
                        painter.drawPie(rect, start_angle, span_angle)
                        start_angle += span_angle

            colors = ['#4F46E5', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899']

            # Create and add the pie chart widget
            pie_widget = QWidget()
            pie_widget.setFixedSize(200, 200)
            pie_widget.setStyleSheet("background-color: transparent;")

            pie_chart = PieChartWidget(top_services, colors, pie_widget)
            pie_chart.setGeometry(0, 0, 200, 200)

            pie_container = QWidget()
            pie_container.setStyleSheet("background-color: transparent;")
            pie_layout = QVBoxLayout(pie_container)
            pie_layout.setContentsMargins(0, 0, 0, 0)
            pie_layout.setSpacing(10)

            pie_layout.addWidget(pie_widget, 0, Qt.AlignmentFlag.AlignCenter)

            # Total revenue label
            total_label = QLabel(f"Total Revenue: ₱{total_revenue:,.2f}")
            total_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            total_label.setStyleSheet("""
                color: #0B3558;
                background-color: #F3F4F6;
                border-radius: 6px;
                padding: 8px 12px;
            """)
            total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            total_label.setMinimumHeight(40)

            pie_layout.addWidget(total_label, 0, Qt.AlignmentFlag.AlignCenter)

            # Legend Container
            legend_container = QWidget()
            legend_container.setStyleSheet("background-color: transparent;")
            legend_layout = QVBoxLayout(legend_container)
            legend_layout.setContentsMargins(0, 0, 0, 0)
            legend_layout.setSpacing(8)

            legend_title = QLabel("Service Breakdown")
            legend_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            legend_title.setStyleSheet("color: #0B3558; margin-bottom: 8px;")
            legend_layout.addWidget(legend_title)

            # Create legend items
            for i, (service_name, revenue, count) in enumerate(top_services):
                legend_item = QWidget()
                legend_item.setStyleSheet("background-color: transparent;")
                item_layout = QHBoxLayout(legend_item)
                item_layout.setContentsMargins(0, 0, 0, 0)
                item_layout.setSpacing(10)

                color_index = i % len(colors)
                color_indicator = QLabel()
                color_indicator.setFixedSize(12, 12)
                color_indicator.setStyleSheet(f"background-color: {colors[color_index]}; border-radius: 2px;")

                percentage = (revenue / total_revenue * 100) if total_revenue > 0 else 0
                service_label = QLabel(f"{service_name} ({percentage:.1f}%)")
                service_label.setFont(QFont("Arial", 9))
                service_label.setStyleSheet("color: #0B3558;")
                service_label.setWordWrap(True)

                revenue_label = QLabel(f"₱{revenue:,.0f}")
                revenue_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))
                revenue_label.setStyleSheet(f"color: {colors[color_index]};")

                item_layout.addWidget(color_indicator)
                item_layout.addWidget(service_label, 1)
                item_layout.addWidget(revenue_label)

                legend_layout.addWidget(legend_item)

            legend_layout.addStretch()

            content_layout.addWidget(pie_container)
            content_layout.addWidget(legend_container, 1)

            self.revenue_chart_layout.addWidget(content_widget)

            note = QLabel(f"* Based on {completed_count} completed appointments")
            note.setFont(QFont("Arial", 8))
            note.setStyleSheet("color: #0B3558; margin-top: 10px; background-color: transparent;")
            note.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.revenue_chart_layout.addWidget(note)
        else:
            # No data message
            no_data_widget = QWidget()
            no_data_layout = QVBoxLayout(no_data_widget)
            no_data_layout.setContentsMargins(0, 0, 0, 0)

            no_data_label = QLabel("No revenue data available")
            no_data_label.setFont(QFont("Arial", 14))
            no_data_label.setStyleSheet("color: #0B3558; background-color: transparent;")
            no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_data_label.setMinimumHeight(200)

            no_data_layout.addWidget(no_data_label)
            self.revenue_chart_layout.addWidget(no_data_widget)

    # ---------------------------------------------------------
    # PAGE 1: USER MANAGEMENT
    # ---------------------------------------------------------
    def create_user_management_page(self):
        """Create the user management page with CARDS"""
        user_widget = QWidget()
        user_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(user_widget)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(12)

        # Title
        title = QLabel("User Management")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(title)

        subtitle = QLabel("Manage all users (Patients and Admins). Add, edit, or delete users.")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle.setWordWrap(True)
        main_layout.addWidget(subtitle)

        # ==================== SEARCH AND ADD BUTTONS ====================
        top_buttons_container = QWidget()
        top_buttons_container.setStyleSheet("background-color: #D2D4DA;")
        top_buttons_layout = QHBoxLayout(top_buttons_container)
        top_buttons_layout.setContentsMargins(0, 0, 0, 0)
        top_buttons_layout.setSpacing(10)

        # Search input
        self.user_search_input = QLineEdit()
        self.user_search_input.setPlaceholderText("Search users by name, email, or role...")
        self.user_search_input.setFixedHeight(35)
        self.user_search_input.setStyleSheet("""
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
        self.user_search_input.textChanged.connect(self.search_users_cards)

        # Search button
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
        # Try to load search icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "search_icon.png")
            if os.path.exists(icon_path):
                search_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(search_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(search_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                search_btn.setText("🔍")
                search_btn.setFont(QFont("Arial", 12))
        except:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        search_btn.clicked.connect(lambda: self.search_users_cards(self.user_search_input.text()))

        # ADD USER BUTTON
        add_user_btn = QPushButton()
        add_user_btn.setFixedSize(35, 35)
        add_user_btn.setStyleSheet("""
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
        # Try to load add icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "add_icon.png")
            if os.path.exists(icon_path):
                add_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                     Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(add_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(add_user_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                add_user_btn.setText("+")
                add_user_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        except:
            add_user_btn.setText("+")
            add_user_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        add_user_btn.setToolTip("Add New User")
        add_user_btn.clicked.connect(self.show_add_user_dialog)

        top_buttons_layout.addWidget(self.user_search_input)
        top_buttons_layout.addWidget(search_btn)
        top_buttons_layout.addWidget(add_user_btn)
        top_buttons_layout.addStretch()

        main_layout.addWidget(top_buttons_container)

        # ==================== USERS CARDS SCROLL AREA ====================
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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
            }
        """)

        # Container widget for cards
        self.users_cards_container = QWidget()
        self.users_cards_container.setStyleSheet("background-color: #D2D4DA;")
        self.users_cards_layout = QVBoxLayout(self.users_cards_container)
        self.users_cards_layout.setSpacing(15)
        self.users_cards_layout.setContentsMargins(5, 5, 5, 5)
        self.users_cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.users_cards_container)
        main_layout.addWidget(scroll_area, 1)

        self.stacked_widget.addWidget(user_widget)

    def load_users_cards(self):
        """Load users as CARDS"""
        # Clear existing cards
        while self.users_cards_layout.count():
            item = self.users_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Load all users from controller
        users = self.controller.get_all_users()

        if not users:
            # Show message when no users
            no_users_label = QLabel("No users found")
            no_users_label.setFont(QFont("Arial", 14))
            no_users_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_users_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.users_cards_layout.addWidget(no_users_label)
            return

        # Format user data for cards
        all_users = []
        for user in users:
            role = user.get('role', 'Patient')
            all_users.append({
                'id': user.get('id'),
                'name': user.get('name', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'age': user.get('age', ''),
                'sex': user.get('sex', ''),
                'role': role,
                'status': 'Active',
                'type': 'admin' if role == 'Admin' else 'patient',
                'data': user
            })

        # Add user cards
        for user in all_users:
            card = self.create_user_card(user)
            self.users_cards_layout.addWidget(card)

        # Add stretch at the end
        self.users_cards_layout.addStretch()

    def create_user_card(self, user_data):
        """Create a user card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(100)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Top row: Name and Role
        top_row = QHBoxLayout()

        # User Name
        name_label = QLabel(f"Name: {user_data.get('name', 'N/A')}")
        name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        name_label.setWordWrap(True)

        # Role with color coding
        role = user_data.get('role', 'N/A')
        role_label = QLabel(role)
        role_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))

        if role == 'Admin':
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #FFD700;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)
        elif role == 'Patient':
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #4CAF50;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)
        else:
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #757575;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)

        top_row.addWidget(name_label, 1)
        top_row.addWidget(role_label)
        layout.addLayout(top_row)

        # Middle row: Email and Status
        middle_row = QHBoxLayout()

        # Email
        email_label = QLabel(f"Email: {user_data.get('email', 'N/A')}")
        email_label.setFont(QFont("Arial", 9))
        email_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        email_label.setWordWrap(True)

        # Status with color coding
        status = user_data.get('status', 'Active')
        status_label = QLabel(status)
        status_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))

        if status == 'Active':
            status_label.setStyleSheet("""
                QLabel {
                    color: #155724;
                    background-color: #D4EDDA;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)
        elif status == 'Inactive':
            status_label.setStyleSheet("""
                QLabel {
                    color: #721C24;
                    background-color: #F8D7DA;
                    padding: 3px 10px;
                    border-radius: 5px;
                }
            """)

        middle_row.addWidget(email_label, 1)
        middle_row.addSpacing(20)
        middle_row.addWidget(status_label)
        layout.addLayout(middle_row)

        # Bottom row: Type and Action buttons
        bottom_row = QHBoxLayout()

        # User Type
        user_type = user_data.get('type', 'N/A').capitalize()
        type_label = QLabel(f"Type: {user_type}")
        type_label.setFont(QFont("Arial", 9))
        type_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        bottom_row.addWidget(type_label, 1)

        # Action buttons container
        buttons_container = QHBoxLayout()
        buttons_container.setSpacing(5)

        # Create buttons with icon loading
        action_buttons = [
            ("view", functools.partial(self.view_user_details, user_data)),
            ("edit", functools.partial(self.edit_user_details, user_data)),
            ("delete", functools.partial(self.delete_user, user_data))
        ]

        for btn_type, callback in action_buttons:
            btn = QPushButton()
            btn.setFixedSize(35, 35)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            # Set tooltip
            if btn_type == "view":
                btn.setToolTip("View Details")
            elif btn_type == "edit":
                btn.setToolTip("Edit User")
            elif btn_type == "delete":
                btn.setToolTip("Delete User")

            # Try to load PNG icon with fallback
            self.load_icon_for_button(btn_type, btn)

            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addLayout(buttons_container)
        layout.addLayout(bottom_row)

        return card

    def load_icon_for_button(self, btn_type, button, size=20):
        """Load icon for button with fallback"""
        try:
            images_dir = os.path.join(os.path.dirname(__file__), "../images")
            icon_path = os.path.join(images_dir, f"{btn_type}_icon.png")

            if os.path.exists(icon_path):
                pixmap = QPixmap(icon_path).scaled(size, size,
                                                   Qt.AspectRatioMode.KeepAspectRatio,
                                                   Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(pixmap)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(button)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)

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
                # Fallback to text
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
            # Fallback to text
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

    def search_users_cards(self, search_text=""):
        """Search users based on input"""
        # Clear existing cards
        while self.users_cards_layout.count():
            item = self.users_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Search users through controller
        users = self.controller.search_users(search_text)

        if not users:
            # Show message when no results
            no_results_label = QLabel(f"No users found for '{search_text}'")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.users_cards_layout.addWidget(no_results_label)
            return

        # Format user data for cards
        all_users = []
        for user in users:
            role = user.get('role', 'Patient')
            all_users.append({
                'id': user.get('id'),
                'name': user.get('name', ''),
                'email': user.get('email', ''),
                'phone': user.get('phone', ''),
                'age': user.get('age', ''),
                'sex': user.get('sex', ''),
                'role': role,
                'status': 'Active',
                'type': 'admin' if role == 'Admin' else 'patient',
                'data': user
            })

        # Add filtered user cards
        for user in all_users:
            card = self.create_user_card(user)
            self.users_cards_layout.addWidget(card)

        # Add stretch at the end
        self.users_cards_layout.addStretch()

    def show_add_user_dialog(self):
        """Show dialog to add new user"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New User")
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

        title = QLabel("Add New User")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        # Form fields
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Full Name field
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Full Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter user's full name")
        self.name_input.setFixedHeight(38)
        self.name_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        name_field_layout.addWidget(name_label)
        name_field_layout.addWidget(self.name_input)
        form_layout.addLayout(name_field_layout)

        # Email field
        email_field_layout = QVBoxLayout()
        email_field_layout.setSpacing(8)
        email_label = QLabel("Email Address *")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.email_input_dialog = QLineEdit()
        self.email_input_dialog.setPlaceholderText("user@example.com")
        self.email_input_dialog.setFixedHeight(38)
        self.email_input_dialog.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        email_field_layout.addWidget(email_label)
        email_field_layout.addWidget(self.email_input_dialog)
        form_layout.addLayout(email_field_layout)

        # Phone field
        phone_field_layout = QVBoxLayout()
        phone_field_layout.setSpacing(8)
        phone_label = QLabel("Phone Number")
        phone_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        phone_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("09123456789")
        self.phone_input.setFixedHeight(38)
        self.phone_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        phone_field_layout.addWidget(phone_label)
        phone_field_layout.addWidget(self.phone_input)
        form_layout.addLayout(phone_field_layout)

        # Password field
        password_field_layout = QVBoxLayout()
        password_field_layout.setSpacing(8)
        password_label = QLabel("Password *")
        password_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        password_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.password_input_dialog = QLineEdit()
        self.password_input_dialog.setPlaceholderText("Enter password")
        self.password_input_dialog.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input_dialog.setFixedHeight(38)
        self.password_input_dialog.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        password_field_layout.addWidget(password_label)
        password_field_layout.addWidget(self.password_input_dialog)
        form_layout.addLayout(password_field_layout)

        # Confirm Password field
        confirm_password_field_layout = QVBoxLayout()
        confirm_password_field_layout.setSpacing(8)
        confirm_password_label = QLabel("Confirm Password *")
        confirm_password_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        confirm_password_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm password")
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setFixedHeight(38)
        self.confirm_password_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        confirm_password_field_layout.addWidget(confirm_password_label)
        confirm_password_field_layout.addWidget(self.confirm_password_input)
        form_layout.addLayout(confirm_password_field_layout)

        # Age field - NUMBER ONLY with validator
        age_field_layout = QVBoxLayout()
        age_field_layout.setSpacing(8)
        age_label = QLabel("Age (for patients)")
        age_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        age_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.age_input_dialog = QLineEdit()
        self.age_input_dialog.setPlaceholderText("Enter age (e.g., 25)")
        self.age_input_dialog.setFixedHeight(38)
        self.age_input_dialog.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        # Add number-only validator for age
        age_validator = QIntValidator(1, 120, self)
        self.age_input_dialog.setValidator(age_validator)

        age_field_layout.addWidget(age_label)
        age_field_layout.addWidget(self.age_input_dialog)
        form_layout.addLayout(age_field_layout)

        # Sex/Gender field
        sex_field_layout = QVBoxLayout()
        sex_field_layout.setSpacing(8)
        sex_label = QLabel("Sex/Gender (for patients)")
        sex_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        sex_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.sex_combo_dialog = QComboBox()
        self.sex_combo_dialog.addItems(["Select Sex/Gender", "Male", "Female", "Other", "Prefer not to say"])
        self.sex_combo_dialog.setCurrentIndex(0)
        self.sex_combo_dialog.setFixedHeight(38)
        self.sex_combo_dialog.setStyleSheet("""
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        sex_field_layout.addWidget(sex_label)
        sex_field_layout.addWidget(self.sex_combo_dialog)
        form_layout.addLayout(sex_field_layout)

        # Role selection
        role_field_layout = QVBoxLayout()
        role_field_layout.setSpacing(8)
        role_label = QLabel("User Role *")
        role_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        role_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        self.role_combo_dialog = QComboBox()
        self.role_combo_dialog.addItems(["Select Role", "Patient"])
        self.role_combo_dialog.setCurrentIndex(0)
        self.role_combo_dialog.setFixedHeight(38)
        self.role_combo_dialog.setStyleSheet("""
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        role_field_layout.addWidget(role_label)
        role_field_layout.addWidget(self.role_combo_dialog)
        form_layout.addLayout(role_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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

        save_btn = QPushButton("Save User")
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
        save_btn.clicked.connect(lambda: self.save_new_user(dialog))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_new_user(self, dialog):
        """Save new user data"""
        # Get form data
        name = self.name_input.text().strip()
        email = self.email_input_dialog.text().strip()
        phone = self.phone_input.text().strip()
        password = self.password_input_dialog.text()
        confirm_password = self.confirm_password_input.text()
        age = self.age_input_dialog.text().strip()
        sex = self.sex_combo_dialog.currentText()
        role = self.role_combo_dialog.currentText()

        # Validation
        if not name or not email:
            QMessageBox.warning(self, "Validation Error", "Name and email are required.")
            return

        if not password:
            QMessageBox.warning(self, "Validation Error", "Password is required.")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Validation Error", "Passwords do not match.")
            return

        if role == "Select Role":
            QMessageBox.warning(self, "Validation Error", "Please select a role.")
            return

        # Email validation
        if "@" not in email or "." not in email:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid email address.")
            return

        # Create user data
        if role == "Patient":
            if not age:
                QMessageBox.warning(self, "Validation Error", "Age is required for patients.")
                return

            if not age.isdigit() or int(age) <= 0 or int(age) > 120:
                QMessageBox.warning(self, "Validation Error", "Please enter a valid age (1-120).")
                return

            if sex == "Select Sex/Gender":
                QMessageBox.warning(self, "Validation Error", "Please select sex/gender for patients.")
                return

            user_data = {
                'name': name,
                'email': email,
                'phone': phone,
                'age': int(age),
                'sex': sex,
                'password': password
            }

            # Register patient using controller
            success, result = self.controller.register_user(user_data)
            if success:
                QMessageBox.information(self, "Success",
                                        f"Patient added successfully!\n\n"
                                        f"Name: {name}\n"
                                        f"Role: {role}")
                dialog.accept()
                # AUTO-REFRESH: Refresh user cards after successful save
                self.load_users_cards()
            else:
                QMessageBox.warning(self, "Error", result)

    def view_user_details(self, user):
        """View user details"""
        details = f"""
        <b>User Details</b><br><br>
        <b>Name:</b> {user.get('name', 'N/A')}<br>
        <b>Email:</b> {user.get('email', 'N/A')}<br>
        <b>Phone:</b> {user.get('phone', 'N/A')}<br>
        <b>Age:</b> {user.get('age', 'N/A')}<br>
        <b>Sex:</b> {user.get('sex', 'N/A')}<br>
        <b>Role:</b> {user.get('role', 'N/A')}<br>
        <b>Status:</b> {user.get('status', 'Active')}<br>
        <b>Type:</b> {user.get('type', 'N/A').capitalize()}
        """

        msg = QMessageBox()
        msg.setWindowTitle("User Details")
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(details)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def edit_user_details(self, user):
        """Edit user details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit User: {user.get('name', 'N/A')}")
        dialog.setFixedSize(400, 500)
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

        title = QLabel(f"Edit User: {user.get('name', 'N/A')}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        # Form fields
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Name field
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Full Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_input = QLineEdit()
        name_input.setText(user.get('name', ''))
        name_input.setFixedHeight(38)
        name_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        name_field_layout.addWidget(name_label)
        name_field_layout.addWidget(name_input)
        form_layout.addLayout(name_field_layout)

        # Email field
        email_field_layout = QVBoxLayout()
        email_field_layout.setSpacing(8)
        email_label = QLabel("Email Address *")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        email_input = QLineEdit()
        email_input.setText(user.get('email', ''))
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        email_field_layout.addWidget(email_label)
        email_field_layout.addWidget(email_input)
        form_layout.addLayout(email_field_layout)

        # Age field - NUMBER ONLY with validator (only for patients)
        if user.get('type') == 'patient':
            age_field_layout = QVBoxLayout()
            age_field_layout.setSpacing(8)
            age_label = QLabel("Age *")
            age_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
            age_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

            age_input = QLineEdit()
            age_input.setText(str(user.get('data', {}).get('age', '')))
            age_input.setFixedHeight(38)
            age_input.setStyleSheet("""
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
                QLineEdit::placeholder {
                    color: #666666;
                }
            """)
            # Add number-only validator for age
            age_validator = QIntValidator(1, 120, self)
            age_input.setValidator(age_validator)

            age_field_layout.addWidget(age_label)
            age_field_layout.addWidget(age_input)
            form_layout.addLayout(age_field_layout)

        # Status field
        status_field_layout = QVBoxLayout()
        status_field_layout.setSpacing(8)
        status_label = QLabel("Status")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_combo = QComboBox()
        status_combo.addItems(["Active", "Inactive"])
        status_combo.setCurrentText(user.get('status', 'Active'))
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        status_field_layout.addWidget(status_label)
        status_field_layout.addWidget(status_combo)
        form_layout.addLayout(status_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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

        if user.get('type') == 'patient':
            save_btn.clicked.connect(lambda: self.save_user_changes(
                user, name_input.text().strip(), email_input.text().strip(),
                age_input.text().strip(), status_combo.currentText(), dialog
            ))
        else:
            save_btn.clicked.connect(lambda: self.save_user_changes(
                user, name_input.text().strip(), email_input.text().strip(),
                None, status_combo.currentText(), dialog
            ))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_user_changes(self, user, name, email, age, status, dialog):
        """Save edited user changes"""
        if not name or not email:
            QMessageBox.warning(self, "Validation Error", "Name and email are required.")
            return

        # Update user based on type
        if user.get('type') == 'patient':
            if not age or not age.isdigit():
                QMessageBox.warning(self, "Validation Error", "Please enter a valid age.")
                return

            user_data = {
                'name': name,
                'email': email,
                'phone': user.get('data', {}).get('phone', ''),
                'age': int(age),
                'sex': user.get('data', {}).get('sex', '')
            }

            success = self.controller.update_user_profile(user.get('id'), user_data)
            if success:
                QMessageBox.information(self, "Success", "User updated successfully!")
                dialog.accept()
                # AUTO-REFRESH: Refresh user cards after successful save
                self.load_users_cards()
            else:
                QMessageBox.warning(self, "Error", "Failed to update user.")
        elif user.get('type') == 'admin':
            # For admin, just update name and email in the current session
            self.admin_data['name'] = name
            self.admin_data['email'] = email
            self.setWindowTitle(f"Admin Dashboard - Smile Hub ({name})")
            QMessageBox.information(self, "Success", "User updated successfully!")
            dialog.accept()
            # AUTO-REFRESH: Refresh user cards after successful save
            self.load_users_cards()

    def delete_user(self, user):
        """Delete a user"""
        reply = QMessageBox.question(
            self, "Delete User",
            f"Are you sure you want to delete user '{user.get('name', 'N/A')}'?\n"
            "This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            user_type = user.get('type', '')

            if user_type == 'patient':
                success = self.controller.delete_user(user.get('id'))
                if success:
                    QMessageBox.information(self, "Success", "User deleted successfully!")
                    # AUTO-REFRESH: Refresh user cards after successful delete
                    self.load_users_cards()
                else:
                    QMessageBox.warning(self, "Error", "Failed to delete user.")
            elif user_type == 'admin':
                if user.get('email') == self.admin_data.get('email'):
                    QMessageBox.warning(self, "Cannot Delete",
                                        "You cannot delete your own admin account while logged in.")
                    return

    # ---------------------------------------------------------
    # PAGE 2: APPOINTMENTS - UPDATED WITH PENDING STATUS FILTERS
    # ---------------------------------------------------------
    def create_appointments_page(self):
        """Create the appointments management page"""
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
        # Try to load search icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "search_icon.png")
            if os.path.exists(icon_path):
                search_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(search_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(search_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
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
        # Try to load add icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "add_icon.png")
            if os.path.exists(icon_path):
                add_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                     Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(add_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(add_appointment_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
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

        # ==================== STATUS FILTER BUTTONS ====================
        filter_container = QWidget()
        filter_container.setStyleSheet("background-color: #D2D4DA;")
        filter_layout = QHBoxLayout(filter_container)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(10)

        # Status filter buttons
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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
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
        # Clear existing cards
        while self.appointments_cards_layout.count():
            item = self.appointments_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Get all appointments
        appointments = self.controller.get_all_appointments()

        if not appointments:
            no_appointments_label = QLabel("No appointments found")
            no_appointments_label.setFont(QFont("Arial", 14))
            no_appointments_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_appointments_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_appointments_label)
            return

        # Filter appointments
        if status_filter != "All":
            filtered_appointments = [appt for appt in appointments if appt.get('status') == status_filter]
        else:
            filtered_appointments = appointments

        if not filtered_appointments:
            no_results_label = QLabel(f"No {status_filter.lower()} appointments found")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_results_label)
            return

        # Add appointment cards
        for appointment in filtered_appointments:
            card = self.create_appointment_card(appointment)
            self.appointments_cards_layout.addWidget(card)

        self.appointments_cards_layout.addStretch()

    def load_appointments_cards(self):
        """Load appointments as CARDS - FIXED WITH FORCE REFRESH"""
        print("Dashboard: Loading appointments cards...")

        # Clear existing cards
        while self.appointments_cards_layout.count():
            item = self.appointments_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Force reload from controller
        appointments = self.controller.get_all_appointments()

        print(f"Dashboard: Retrieved {len(appointments)} appointments")

        if not appointments:
            no_appointments_label = QLabel("No appointments found")
            no_appointments_label.setFont(QFont("Arial", 14))
            no_appointments_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_appointments_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_appointments_label)
            return

        # Add appointment cards
        for appointment in appointments:
            card = self.create_appointment_card(appointment)
            self.appointments_cards_layout.addWidget(card)

        self.appointments_cards_layout.addStretch()

        # Force update UI
        self.appointments_cards_container.update()

    def create_appointment_card(self, appointment_data):
        """Create an appointment card - UPDATED with Pending status styling"""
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

        # UPDATED status styling to include Pending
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
            action_buttons.append(
                ("cancel", functools.partial(self.cancel_appointment, appointment_data.get('id'))))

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

            # Load icon with fallback
            self.load_icon_for_button(btn_type, btn)

            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addStretch()
        bottom_row.addLayout(buttons_container)

        layout.addLayout(bottom_row)

        return card

    def search_appointments_cards(self, search_text=""):
        """Search appointments - FIXED WITH FRESH DATA"""
        print(f"Dashboard: Searching appointments for '{search_text}'")

        # Clear existing cards
        while self.appointments_cards_layout.count():
            item = self.appointments_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Get fresh data from controller
        if search_text:
            appointments = self.controller.search_appointments(search_text)
        else:
            appointments = self.controller.get_all_appointments()

        print(f"Dashboard: Found {len(appointments)} matching appointments")

        if not appointments:
            no_results_label = QLabel(f"No appointments found for '{search_text}'")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.appointments_cards_layout.addWidget(no_results_label)
            return

        for appointment in appointments:
            card = self.create_appointment_card(appointment)
            self.appointments_cards_layout.addWidget(card)

        self.appointments_cards_layout.addStretch()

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
        """Edit appointment details - UPDATED to include Pending status"""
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

        # Form fields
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        time_field_layout.addWidget(time_label)
        time_field_layout.addWidget(time_input)
        form_layout.addLayout(time_field_layout)

        # Cost field - NUMBER ONLY with decimal validator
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        # Add number-only validator for cost (decimal)
        cost_validator = QDoubleValidator(0, 999999.99, 2, self)
        cost_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        cost_input.setValidator(cost_validator)

        cost_field_layout.addWidget(cost_label)
        cost_field_layout.addWidget(cost_input)
        form_layout.addLayout(cost_field_layout)

        # Status field - UPDATED to include Pending as first option
        status_field_layout = QVBoxLayout()
        status_field_layout.setSpacing(8)
        status_label = QLabel("Status *")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_combo = QComboBox()
        # Pending is now the default status for new appointments
        status_combo.addItems(["Pending", "Confirmed", "Completed", "Cancelled"])
        # Set current text to appointment status, default to Pending if not set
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        status_field_layout.addWidget(status_label)
        status_field_layout.addWidget(status_combo)
        form_layout.addLayout(status_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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
        # Validation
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

        # Update appointment
        success = self.controller.update_appointment(appointment_id, appointment_data)
        if success:
            QMessageBox.information(self, "Success", "Appointment updated successfully!")
            dialog.accept()
            # AUTO-REFRESH: Refresh appointment cards after successful save
            self.load_appointments_cards()
        else:
            QMessageBox.warning(self, "Error", "Failed to update appointment.")

    def cancel_appointment(self, appointment_id):
        """Cancel an appointment"""
        reply = QMessageBox.question(
            self, "Cancel Appointment",
            "Are you sure you want to cancel this appointment?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = self.controller.cancel_appointment(appointment_id)
            if success:
                QMessageBox.information(self, "Success", "Appointment cancelled successfully!")
                # AUTO-REFRESH: Refresh appointment cards after successful cancel
                self.load_appointments_cards()
            else:
                QMessageBox.warning(self, "Error", "Failed to cancel appointment.")

    def delete_appointment(self, appointment_id):
        """Permanently delete an appointment - FIXED WITH AUTO REFRESH"""
        reply = QMessageBox.question(
            self, "Delete Appointment",
            "Are you sure you want to permanently delete this appointment?\n"
            "This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = self.controller.delete_appointment(appointment_id)
            if success:
                QMessageBox.information(self, "Success", "Appointment deleted successfully!")
                # AUTO-REFRESH: Refresh appointment cards after successful delete
                self.load_appointments_cards()
            else:
                QMessageBox.warning(self, "Error", "Failed to delete appointment.")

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

        # Form fields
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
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
            QLineEdit::placeholder {
                color: #666666;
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

        services = self.controller.get_all_services()
        service_combo = QComboBox()
        for service in services:
            service_combo.addItem(service.get('name', ''))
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        dentist_field_layout.addWidget(dentist_label)
        dentist_field_layout.addWidget(dentist_combo)
        form_layout.addLayout(dentist_field_layout)

        # Cost field - NUMBER ONLY with decimal validator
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        # Add number-only validator for cost (decimal)
        cost_validator = QDoubleValidator(0, 999999.99, 2, self)
        cost_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        cost_input.setValidator(cost_validator)

        cost_field_layout.addWidget(cost_label)
        cost_field_layout.addWidget(cost_input)
        form_layout.addLayout(cost_field_layout)

        # Status - UPDATED: Default status is now Pending
        status_field_layout = QVBoxLayout()
        status_field_layout.setSpacing(8)
        status_label = QLabel("Status *")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_combo = QComboBox()
        status_combo.addItems(["Pending", "Confirmed", "Completed"])
        status_combo.setCurrentText("Pending")  # Default to Pending for new appointments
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
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #0B3558;
            }
            QComboBox QAbstractItemView {
                background-color: #F0F0F0;
                selection-background-color: #0B3558;
                selection-color: white;
                color: #0B3558;
                font-size: 11px;
                border-radius: 8px;
            }
        """)

        status_field_layout.addWidget(status_label)
        status_field_layout.addWidget(status_combo)
        form_layout.addLayout(status_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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
            QPushButton:pressed {
                background-color: #A93226;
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
            QPushButton:pressed {
                background-color: #092a46;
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
        """Save new appointment - FIXED WITH AUTO REFRESH"""
        # Validation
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

        # Add appointment
        appointment_id = self.controller.add_appointment(appointment_data)
        if appointment_id:
            QMessageBox.information(self, "Success",
                                    f"Appointment added successfully!\nAppointment ID: {appointment_id}")
            dialog.accept()
            # AUTO-REFRESH: Refresh appointment cards after successful save
            self.load_appointments_cards()
        else:
            QMessageBox.warning(self, "Error", "Failed to add appointment.")

    # ---------------------------------------------------------
    # PAGE 3: SERVICES
    # ---------------------------------------------------------
    def create_services_page(self):
        """Create the services management page"""
        services_widget = QWidget()
        services_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(services_widget)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(12)

        title = QLabel("Services Catalog")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(title)

        subtitle = QLabel("Browse and manage dental services")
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

        self.service_search_input = QLineEdit()
        self.service_search_input.setPlaceholderText("Search services by name, code, or description...")
        self.service_search_input.setFixedHeight(35)
        self.service_search_input.setStyleSheet("""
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
        self.service_search_input.textChanged.connect(self.search_services_cards)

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
        # Try to load search icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "search_icon.png")
            if os.path.exists(icon_path):
                search_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(search_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(search_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                search_btn.setText("🔍")
                search_btn.setFont(QFont("Arial", 12))
        except:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        search_btn.clicked.connect(lambda: self.search_services_cards(self.service_search_input.text()))

        add_service_btn = QPushButton()
        add_service_btn.setFixedSize(35, 35)
        add_service_btn.setStyleSheet("""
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
        # Try to load add icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "add_icon.png")
            if os.path.exists(icon_path):
                add_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                     Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(add_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(add_service_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                add_service_btn.setText("+")
                add_service_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        except:
            add_service_btn.setText("+")
            add_service_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        add_service_btn.setToolTip("Add New Service")
        add_service_btn.clicked.connect(self.show_add_service_dialog)

        top_buttons_layout.addWidget(self.service_search_input)
        top_buttons_layout.addWidget(search_btn)
        top_buttons_layout.addWidget(add_service_btn)
        top_buttons_layout.addStretch()

        main_layout.addWidget(top_buttons_container)

        # Services cards scroll area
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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
            }
        """)

        self.services_cards_container = QWidget()
        self.services_cards_container.setStyleSheet("background-color: #D2D4DA;")
        self.services_cards_layout = QVBoxLayout(self.services_cards_container)
        self.services_cards_layout.setSpacing(15)
        self.services_cards_layout.setContentsMargins(5, 5, 5, 5)
        self.services_cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.services_cards_container)
        main_layout.addWidget(scroll_area, 1)

        self.stacked_widget.addWidget(services_widget)

    def load_services_cards(self):
        """Load services as CARDS"""
        while self.services_cards_layout.count():
            item = self.services_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        services = self.controller.get_all_services()

        if not services:
            no_services_label = QLabel("No services found")
            no_services_label.setFont(QFont("Arial", 14))
            no_services_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_services_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.services_cards_layout.addWidget(no_services_label)
            return

        for service in services:
            card = self.create_service_card(service)
            self.services_cards_layout.addWidget(card)

        self.services_cards_layout.addStretch()

    def create_service_card(self, service_data):
        """Create a service card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(100)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Top row: Code and Name
        top_row = QHBoxLayout()

        code_label = QLabel(f"Code: {service_data.get('code', 'N/A')}")
        code_label.setFont(QFont("Arial", 10))
        code_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        name_label = QLabel(f"Name: {service_data.get('name', 'N/A')}")
        name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        name_label.setWordWrap(True)

        top_row.addWidget(code_label)
        top_row.addSpacing(20)
        top_row.addWidget(name_label, 1)

        layout.addLayout(top_row)

        # Middle row: Description, Price
        middle_row = QHBoxLayout()

        description = service_data.get('description', 'No description')
        desc_label = QLabel(f"Description: {description}")
        desc_label.setFont(QFont("Arial", 9))
        desc_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        desc_label.setWordWrap(True)

        price_label = QLabel(f"Price: {service_data.get('price', 'N/A')}")
        price_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        price_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        middle_row.addWidget(desc_label, 2)
        middle_row.addSpacing(20)
        middle_row.addWidget(price_label)

        layout.addLayout(middle_row)

        # Bottom row: Action buttons
        bottom_row = QHBoxLayout()

        buttons_container = QHBoxLayout()
        buttons_container.setSpacing(5)

        action_buttons = [
            ("edit", functools.partial(self.edit_service, service_data)),
            ("delete", functools.partial(self.delete_service, service_data.get('id')))
        ]

        for btn_type, callback in action_buttons:
            btn = QPushButton()
            btn.setFixedSize(35, 35)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            if btn_type == "edit":
                btn.setToolTip("Edit Service")
            elif btn_type == "delete":
                btn.setToolTip("Delete Service")

            # Load icon with fallback
            self.load_icon_for_button(btn_type, btn)

            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addStretch()
        bottom_row.addLayout(buttons_container)

        layout.addLayout(bottom_row)

        return card

    def search_services_cards(self, search_text=""):
        """Search services"""
        while self.services_cards_layout.count():
            item = self.services_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        services = self.controller.search_services(search_text)

        if not services:
            no_results_label = QLabel(f"No services found for '{search_text}'")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.services_cards_layout.addWidget(no_results_label)
            return

        for service in services:
            card = self.create_service_card(service)
            self.services_cards_layout.addWidget(card)

        self.services_cards_layout.addStretch()

    def edit_service(self, service):
        """Edit service details"""
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Service: {service.get('name', 'N/A')}")
        dialog.setFixedSize(400, 500)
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

        title = QLabel(f"Edit Service: {service.get('name', 'N/A')}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        # Form fields
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Code field
        code_field_layout = QVBoxLayout()
        code_field_layout.setSpacing(8)
        code_label = QLabel("Code *")
        code_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        code_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        code_input = QLineEdit()
        code_input.setText(service.get('code', ''))
        code_input.setFixedHeight(38)
        code_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        code_field_layout.addWidget(code_label)
        code_field_layout.addWidget(code_input)
        form_layout.addLayout(code_field_layout)

        # Name field
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_input = QLineEdit()
        name_input.setText(service.get('name', ''))
        name_input.setFixedHeight(38)
        name_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        name_field_layout.addWidget(name_label)
        name_field_layout.addWidget(name_input)
        form_layout.addLayout(name_field_layout)

        # Description field
        desc_field_layout = QVBoxLayout()
        desc_field_layout.setSpacing(8)
        desc_label = QLabel("Description")
        desc_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        desc_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        desc_input = QLineEdit()
        desc_input.setText(service.get('description', ''))
        desc_input.setFixedHeight(38)
        desc_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        desc_field_layout.addWidget(desc_label)
        desc_field_layout.addWidget(desc_input)
        form_layout.addLayout(desc_field_layout)

        # Price field - NUMBER ONLY with decimal validator
        price_field_layout = QVBoxLayout()
        price_field_layout.setSpacing(8)
        price_label = QLabel("Price *")
        price_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        price_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        price_input = QLineEdit()
        price_value = service.get('price', '0').replace('₱', '').replace(',', '')
        price_input.setText(price_value)
        price_input.setPlaceholderText("0.00")
        price_input.setFixedHeight(38)
        price_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        # Add number-only validator for price (decimal)
        price_validator = QDoubleValidator(0, 999999.99, 2, self)
        price_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        price_input.setValidator(price_validator)

        price_field_layout.addWidget(price_label)
        price_field_layout.addWidget(price_input)
        form_layout.addLayout(price_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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
        save_btn.clicked.connect(lambda: self.save_service_changes(
            service.get('id'),
            {
                'code': code_input.text().strip(),
                'name': name_input.text().strip(),
                'description': desc_input.text().strip(),
                'price': f"₱{price_input.text().strip()}"
            },
            dialog
        ))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_service_changes(self, service_id, service_data, dialog):
        """Save edited service changes"""
        # Validation
        if not service_data['code'] or not service_data['name']:
            QMessageBox.warning(self, "Validation Error", "Code and name are required.")
            return

        if not service_data['price'] or service_data['price'] == '₱':
            QMessageBox.warning(self, "Validation Error", "Price is required.")
            return

        # Update service
        success = self.controller.update_service(service_id, service_data)
        if success:
            QMessageBox.information(self, "Success", "Service updated successfully!")
            dialog.accept()
            # AUTO-REFRESH: Refresh service cards after successful save
            self.load_services_cards()
        else:
            QMessageBox.warning(self, "Error", "Failed to update service.")

    def delete_service(self, service_id):
        """Delete a service"""
        reply = QMessageBox.question(
            self, "Delete Service",
            "Are you sure you want to delete this service?\n"
            "This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = self.controller.delete_service(service_id)
            if success:
                QMessageBox.information(self, "Success", "Service deleted successfully!")
                # AUTO-REFRESH: Refresh service cards after successful delete
                self.load_services_cards()
            else:
                QMessageBox.warning(self, "Error", "Failed to delete service.")

    def show_add_service_dialog(self):
        """Show dialog to add new service"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Add New Service")
        dialog.setFixedSize(400, 500)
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

        title = QLabel("Add New Service")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        # Form fields
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Code field
        code_field_layout = QVBoxLayout()
        code_field_layout.setSpacing(8)
        code_label = QLabel("Code *")
        code_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        code_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        code_input = QLineEdit()
        code_input.setPlaceholderText("CM-XXX")
        code_input.setFixedHeight(38)
        code_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        code_field_layout.addWidget(code_label)
        code_field_layout.addWidget(code_input)
        form_layout.addLayout(code_field_layout)

        # Name field
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_input = QLineEdit()
        name_input.setPlaceholderText("Service Name")
        name_input.setFixedHeight(38)
        name_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        name_field_layout.addWidget(name_label)
        name_field_layout.addWidget(name_input)
        form_layout.addLayout(name_field_layout)

        # Description field
        desc_field_layout = QVBoxLayout()
        desc_field_layout.setSpacing(8)
        desc_label = QLabel("Description")
        desc_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        desc_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        desc_input = QLineEdit()
        desc_input.setPlaceholderText("Service description")
        desc_input.setFixedHeight(38)
        desc_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)

        desc_field_layout.addWidget(desc_label)
        desc_field_layout.addWidget(desc_input)
        form_layout.addLayout(desc_field_layout)

        # Price field - NUMBER ONLY with decimal validator
        price_field_layout = QVBoxLayout()
        price_field_layout.setSpacing(8)
        price_label = QLabel("Price *")
        price_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        price_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        price_input = QLineEdit()
        price_input.setPlaceholderText("0.00")
        price_input.setFixedHeight(38)
        price_input.setStyleSheet("""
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
            QLineEdit::placeholder {
                color: #666666;
            }
        """)
        # Add number-only validator for price (decimal)
        price_validator = QDoubleValidator(0, 999999.99, 2, self)
        price_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        price_input.setValidator(price_validator)

        price_field_layout.addWidget(price_label)
        price_field_layout.addWidget(price_input)
        form_layout.addLayout(price_field_layout)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Buttons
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

        save_btn = QPushButton("Save Service")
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
        save_btn.clicked.connect(lambda: self.save_new_service(
            {
                'code': code_input.text().strip(),
                'name': name_input.text().strip(),
                'description': desc_input.text().strip(),
                'price': f"₱{price_input.text().strip()}"
            },
            dialog
        ))

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def save_new_service(self, service_data, dialog):
        """Save new service"""
        # Validation
        if not service_data['code'] or not service_data['name']:
            QMessageBox.warning(self, "Validation Error", "Code and name are required.")
            return

        if not service_data['price'] or service_data['price'] == '₱':
            QMessageBox.warning(self, "Validation Error", "Price is required.")
            return

        # Add service
        service_id = self.controller.add_service(service_data)
        if service_id:
            QMessageBox.information(self, "Success", f"Service added successfully!\nService ID: {service_id}")
            dialog.accept()
            # AUTO-REFRESH: Refresh service cards after successful save
            self.load_services_cards()
        else:
            QMessageBox.warning(self, "Error", "Failed to add service.")

    # ---------------------------------------------------------
    # PAGE 4: PATIENTS
    # ---------------------------------------------------------
    def create_patients_page(self):
        """Create the patients management page"""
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
        # Try to load search icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "search_icon.png")
            if os.path.exists(icon_path):
                search_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(search_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(search_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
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
        # Try to load add icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "add_icon.png")
            if os.path.exists(icon_path):
                add_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                     Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(add_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(add_patient_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                add_patient_btn.setText("+")
                add_patient_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        except:
            add_patient_btn.setText("+")
            add_patient_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        add_patient_btn.setToolTip("Add New Patient")
        add_patient_btn.clicked.connect(self.show_add_patient_dialog)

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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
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

    def load_patients_cards(self):
        """Load patients as CARDS"""
        while self.patients_cards_layout.count():
            item = self.patients_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        patients = self.controller.get_all_patients()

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

            # Load icon with fallback
            self.load_icon_for_button(btn_type, btn)

            btn.clicked.connect(callback)
            buttons_container.addWidget(btn)

        bottom_row.addLayout(buttons_container)
        layout.addLayout(bottom_row)

        return card

    def search_patients_cards(self, search_text=""):
        """Search patients"""
        while self.patients_cards_layout.count():
            item = self.patients_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        patients = self.controller.search_patients(search_text)

        if not patients:
            no_results_label = QLabel(f"No patients found for '{search_text}'")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.patients_cards_layout.addWidget(no_results_label)
            return

        for patient in patients:
            card = self.create_patient_card(patient)
            self.patients_cards_layout.addWidget(card)

        self.patients_cards_layout.addStretch()

    def view_patient_details(self, patient):
        """View patient details"""
        appointments = self.controller.get_appointments_by_patient(patient.get('email', ''))

        appointment_count = len(appointments)
        confirmed_count = len([a for a in appointments if a.get('status') == 'Confirmed'])
        completed_count = len([a for a in appointments if a.get('status') == 'Completed'])

        details = f"""
        <b>Patient Details</b><br><br>
        <b>Name:</b> {patient.get('name', 'N/A')}<br>
        <b>Age:</b> {patient.get('age', 'N/A')}<br>
        <b>Sex:</b> {patient.get('sex', 'N/A')}<br>
        <b>Email:</b> {patient.get('email', 'N/A')}<br>
        <b>Phone:</b> {patient.get('phone', 'N/A')}<br><br>
        <b>Appointment Statistics:</b><br>
        • Total Appointments: {appointment_count}<br>
        • Confirmed: {confirmed_count}<br>
        • Completed: {completed_count}
        """

        msg = QMessageBox()
        msg.setWindowTitle("Patient Details")
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(details)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()

    def edit_patient_details(self, patient):
        """Edit patient details"""
        self.edit_user_details({
            'name': patient.get('name', ''),
            'email': patient.get('email', ''),
            'data': patient,
            'id': patient.get('id'),
            'type': 'patient'
        })

    def delete_patient(self, patient):
        """Delete a patient"""
        reply = QMessageBox.question(
            self, "Delete Patient",
            f"Are you sure you want to delete patient '{patient.get('name', 'N/A')}'?\n"
            "This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = self.controller.delete_user(patient.get('id'))
            if success:
                QMessageBox.information(self, "Success", "Patient deleted successfully!")
                # AUTO-REFRESH: Refresh patient cards after successful delete
                self.load_patients_cards()
            else:
                QMessageBox.warning(self, "Error", "Failed to delete patient.")

    def show_add_patient_dialog(self):
        """Show dialog to add new patient"""
        self.show_add_user_dialog()

    # ---------------------------------------------------------
    # PAGE 5: ACTIVITY LOG
    # ---------------------------------------------------------
    def create_activity_log_page(self):
        """Create the activity log page"""
        activity_widget = QWidget()
        activity_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(activity_widget)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(12)

        title = QLabel("Activity Log")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(title)

        subtitle = QLabel("View system activities and user actions. Search by user, action, or category.")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle.setWordWrap(True)
        main_layout.addWidget(subtitle)

        # Search bar
        filters_container = QWidget()
        filters_container.setStyleSheet("background-color: #D2D4DA;")
        filters_layout = QHBoxLayout(filters_container)
        filters_layout.setContentsMargins(0, 0, 0, 0)
        filters_layout.setSpacing(10)

        self.activity_search_input = QLineEdit()
        self.activity_search_input.setPlaceholderText("Search activities by user, action, or details...")
        self.activity_search_input.setFixedHeight(35)
        self.activity_search_input.setStyleSheet("""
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
        self.activity_search_input.textChanged.connect(self.search_activity_logs_cards)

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
        # Try to load search icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), "../images", "search_icon.png")
            if os.path.exists(icon_path):
                search_icon = QPixmap(icon_path).scaled(20, 20, Qt.AspectRatioMode.KeepAspectRatio,
                                                        Qt.TransformationMode.SmoothTransformation)
                icon_label = QLabel()
                icon_label.setPixmap(search_icon)
                icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_layout = QVBoxLayout(search_btn)
                btn_layout.setContentsMargins(0, 0, 0, 0)
                btn_layout.addWidget(icon_label)
            else:
                search_btn.setText("🔍")
                search_btn.setFont(QFont("Arial", 12))
        except:
            search_btn.setText("🔍")
            search_btn.setFont(QFont("Arial", 12))
        search_btn.clicked.connect(self.search_activity_logs_cards)

        filters_layout.addWidget(self.activity_search_input, 1)
        filters_layout.addWidget(search_btn)

        main_layout.addWidget(filters_container)

        # Activity log cards scroll area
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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
            }
        """)

        self.activity_cards_container = QWidget()
        self.activity_cards_container.setStyleSheet("background-color: #D2D4DA;")
        self.activity_cards_layout = QVBoxLayout(self.activity_cards_container)
        self.activity_cards_layout.setSpacing(15)
        self.activity_cards_layout.setContentsMargins(5, 5, 5, 5)
        self.activity_cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll_area.setWidget(self.activity_cards_container)
        main_layout.addWidget(scroll_area, 1)

        self.stacked_widget.addWidget(activity_widget)

    def load_activity_logs_cards(self):
        """Load activity logs as CARDS"""
        while self.activity_cards_layout.count():
            item = self.activity_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        logs = self.controller.get_activity_logs()

        # Sort by timestamp (newest first)
        logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)

        if not logs:
            no_activities_label = QLabel("No activity logs found")
            no_activities_label.setFont(QFont("Arial", 14))
            no_activities_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_activities_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.activity_cards_layout.addWidget(no_activities_label)
            return

        for log in logs:
            card = self.create_activity_card(log)
            self.activity_cards_layout.addWidget(card)

        self.activity_cards_layout.addStretch()

    def create_activity_card(self, log_data):
        """Create an activity log card"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(100)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Top row: User and Role
        top_row = QHBoxLayout()

        user_label = QLabel(f"User: {log_data.get('user_name', 'N/A')}")
        user_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        user_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        user_label.setWordWrap(True)

        role = log_data.get('user_role', 'N/A')
        role_label = QLabel(role)
        role_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))

        if role == 'Admin':
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #FFD700;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)
        elif role == 'Patient':
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #4CAF50;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)
        else:
            role_label.setStyleSheet("""
                QLabel {
                    color: #FFFFFF;
                    background-color: #757575;
                    padding: 3px 10px;
                    border-radius: 5px;
                    font-size: 9px;
                }
            """)

        top_row.addWidget(user_label, 1)
        top_row.addWidget(role_label)
        layout.addLayout(top_row)

        # Middle row: Action and Category
        middle_row = QHBoxLayout()

        action_label = QLabel(f"Action: {log_data.get('action', 'N/A')}")
        action_label.setFont(QFont("Arial", 10))
        action_label.setStyleSheet("color: #0B3558; background-color: transparent;")
        action_label.setWordWrap(True)

        category = log_data.get('category', 'N/A')
        category_label = QLabel(category)
        category_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))

        category_colors = {
            'System': '#FF6B6B',
            'User Management': '#4ECDC4',
            'Appointments': '#45B7D1',
            'Services': '#96CEB4',
            'Patients': '#FFEAA7'
        }

        color = category_colors.get(category, '#757575')
        category_label.setStyleSheet(f"""
            QLabel {{
                color: #FFFFFF;
                background-color: {color};
                padding: 3px 10px;
                border-radius: 5px;
                font-size: 9px;
            }}
        """)

        middle_row.addWidget(action_label, 1)
        middle_row.addSpacing(20)
        middle_row.addWidget(category_label)
        layout.addLayout(middle_row)

        # Bottom row: Timestamp and Details
        bottom_row = QHBoxLayout()

        timestamp = log_data.get('timestamp', 'N/A')
        timestamp_label = QLabel(f"Time: {timestamp}")
        timestamp_label.setFont(QFont("Arial", 9))
        timestamp_label.setStyleSheet("color: #666666; background-color: transparent;")

        bottom_row.addWidget(timestamp_label, 1)

        details = log_data.get('details', '')
        if details:
            # TEXT BUTTON instead of PNG icon
            view_details_btn = QPushButton("View Details")
            view_details_btn.setFixedSize(80, 25)
            view_details_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0B3558;
                    color: white;
                    border-radius: 5px;
                    font-size: 9px;
                    font-weight: bold;
                    padding: 3px;
                }
                QPushButton:hover {
                    background-color: #0d416d;
                }
            """)
            view_details_btn.setToolTip("View Details")
            view_details_btn.clicked.connect(lambda checked, d=details: self.show_activity_details(d))
            bottom_row.addWidget(view_details_btn)

        layout.addLayout(bottom_row)

        return card

    def show_activity_details(self, details):
        """Show activity details"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Activity Details")
        dialog.setFixedSize(400, 200)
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
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Activity Details")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        details_label = QLabel(details)
        details_label.setFont(QFont("Arial", 11))
        details_label.setStyleSheet("color: #0B3558; background-color: #F0F0F0; padding: 10px; border-radius: 8px;")
        details_label.setWordWrap(True)
        details_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(details_label, 1)

        close_btn = QPushButton("Close")
        close_btn.setFixedSize(100, 35)
        close_btn.setStyleSheet("""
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
        close_btn.clicked.connect(dialog.accept)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        button_layout.addStretch()

        layout.addLayout(button_layout)

        dialog.exec()

    def search_activity_logs_cards(self, search_text=""):
        """Search activity logs"""
        while self.activity_cards_layout.count():
            item = self.activity_cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        filters = {}
        if search_text:
            filters['search_text'] = search_text

        logs = self.controller.get_activity_logs(filters)

        logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)

        if not logs:
            no_results_label = QLabel("No activity logs found matching your search")
            no_results_label.setFont(QFont("Arial", 14))
            no_results_label.setStyleSheet("color: #0B3558; padding: 40px; background-color: #D2D4DA;")
            no_results_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.activity_cards_layout.addWidget(no_results_label)
            return

        for log in logs:
            card = self.create_activity_card(log)
            self.activity_cards_layout.addWidget(card)

        self.activity_cards_layout.addStretch()

    # ---------------------------------------------------------
    # PAGE 6: REPORTS PAGE
    # ---------------------------------------------------------
    def create_reports_page(self):
        """Create the reports and analytics page"""
        reports_widget = QWidget()
        reports_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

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
            QScrollBar::handle:vertical:hover {
                background-color: #0d416d;
            }
        """)

        main_content = QWidget()
        main_content.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(main_content)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Page Title and Action Buttons
        title_container = QHBoxLayout()

        title_section = QVBoxLayout()
        title_section.setSpacing(5)

        title = QLabel("Reports & Analytics")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        subtitle = QLabel("Comprehensive overview of clinic performance and patient statistics")
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        # Action Buttons Container
        actions_container = QWidget()
        actions_container.setStyleSheet("background-color: transparent;")
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)

        export_btn = QPushButton("Export to PDF")
        export_btn.setFixedSize(150, 40)
        export_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF6B6B;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #FF5252;
            }
        """)
        export_btn.clicked.connect(self.export_reports_to_pdf)

        refresh_btn = QPushButton("Refresh Reports")
        refresh_btn.setFixedSize(150, 40)
        refresh_btn.setStyleSheet("""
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
        refresh_btn.clicked.connect(self.load_reports_data)

        actions_layout.addWidget(export_btn)
        actions_layout.addWidget(refresh_btn)

        title_container.addLayout(title_section, 1)
        title_container.addWidget(actions_container)

        main_layout.addLayout(title_container)
        main_layout.addSpacing(10)

        # TOP SUMMARY CARDS
        summary_container = QWidget()
        summary_container.setStyleSheet("background-color: transparent;")
        summary_layout = QHBoxLayout(summary_container)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(15)

        self.summary_cards_widgets = []
        summary_cards_data = [
            {
                "title": "Total Appointments",
                "color": "#4F46E5"
            },
            {
                "title": "Total Patients",
                "color": "#10B981"
            },
            {
                "title": "Total Revenue",
                "color": "#F59E0B"
            }
        ]

        for card_data in summary_cards_data:
            card = self.create_report_summary_card_compact(
                card_data["title"],
                card_data["color"]
            )
            summary_layout.addWidget(card)
            self.summary_cards_widgets.append(card)

        main_layout.addWidget(summary_container)

        # SERVICE POPULARITY WIDGET
        self.service_chart_widget = self.create_service_popularity_chart_compact()
        service_card = self.create_chart_card_compact(
            "Service Popularity",
            "Most booked dental services",
            self.service_chart_widget
        )
        main_layout.addWidget(service_card, 1)

        # REVENUE PIE CHART SECTION
        self.revenue_chart_container = self.create_revenue_pie_chart_compact()
        main_layout.addWidget(self.revenue_chart_container, 1)

        main_layout.addStretch()

        scroll_area.setWidget(main_content)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.addWidget(scroll_area)

        self.stacked_widget.addWidget(container)

    def create_chart_card_compact(self, title, subtitle, chart_widget):
        """Create a COMPACT card container for charts"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 10px;
                border: none;
            }
        """)
        card.setMinimumHeight(300)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        header = QVBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(5)

        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("Arial", 10))
        subtitle_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        header.addWidget(title_label)
        header.addWidget(subtitle_label)
        layout.addLayout(header)

        chart_widget.setMinimumHeight(250)
        layout.addWidget(chart_widget, 1)

        return card

## Step14 Provides a "Refresh Reports" button that allows the admin to reload all data and update the charts with the latest information from the database.
    def create_service_popularity_chart_compact(self):
        """Create a COMPACT service popularity chart"""
        chart_widget = QWidget()
        chart_widget.setStyleSheet("""
            background-color: transparent;
        """)
        chart_widget.setMinimumHeight(250)

        layout = QVBoxLayout(chart_widget)
        layout.setContentsMargins(0, 5, 0, 5)

        # Get services and appointments
        services = self.controller.get_all_services()
        appointments = self.controller.get_all_appointments()

        # Count appointments per service
        service_counts = {}
        for appointment in appointments:
            service_name = appointment.get('service', 'Unknown')
            if service_name in service_counts:
                service_counts[service_name] += 1
            else:
                service_counts[service_name] = 1

        top_services = sorted(service_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        if not top_services:
            no_data_label = QLabel("No appointment data available")
            no_data_label.setFont(QFont("Arial", 12))
            no_data_label.setStyleSheet("color: #0B3558; background-color: transparent;")
            no_data_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(no_data_label)
            return chart_widget

        service_names = [s[0] for s in top_services]
        service_values = [s[1] for s in top_services]

        max_value = max(service_values) if service_values else 1

        for i, (name, value) in enumerate(zip(service_names, service_values)):
            service_row = QHBoxLayout()
            service_row.setSpacing(10)

            name_label = QLabel(f"{i + 1}. {name}")
            name_label.setFont(QFont("Arial", 9))
            name_label.setStyleSheet("color: #0B3558; background-color: transparent;")
            name_label.setFixedWidth(150)
            name_label.setWordWrap(True)
            service_row.addWidget(name_label)

            bar_container = QWidget()
            bar_container.setFixedHeight(20)
            bar_layout = QHBoxLayout(bar_container)
            bar_layout.setContentsMargins(0, 0, 0, 0)

            bar_width = int((value / max_value) * 300)
            bar = QLabel()
            bar.setFixedWidth(bar_width)
            colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#0EA5E9', '#84CC16', '#F97316',
                      '#8B5CF6']
            bar_color = colors[i % len(colors)]
            bar.setStyleSheet(f"""
                background-color: {bar_color};
                border-radius: 3px;
                border: none;
            """)
            bar_layout.addWidget(bar)
            bar_layout.addStretch()

            service_row.addWidget(bar_container, 1)

            percentage = (value / max_value * 100) if max_value > 0 else 0
            value_label = QLabel(f"{value} ({percentage:.1f}%)")
            value_label.setFont(QFont("Arial", 9, QFont.Weight.Bold))
            value_label.setStyleSheet(f"color: {bar_color}; background-color: transparent;")
            value_label.setFixedWidth(80)
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            service_row.addWidget(value_label)

            layout.addLayout(service_row)
            layout.addSpacing(8)

        total_appointments = len(appointments)
        total_label = QLabel(f"Total Appointments: {total_appointments}")
        total_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        total_label.setStyleSheet("color: #0B3558; background-color: transparent; margin-top: 10px;")
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(total_label)

        return chart_widget
## Step4 report load report data method
    def load_reports_data(self):
        """Load and update all reports data"""
        try:
            # Get revenue statistics
            revenue_stats = self.controller.get_revenue_statistics()
            total_revenue = revenue_stats['total_revenue']
            completed_count = revenue_stats['completed_count']

            # Load other data
            appointments = self.controller.get_all_appointments()
            users = self.controller.get_all_users()

            # Calculate statistics
            total_appointments = len(appointments)
            total_patients = len([u for u in users if u.get('role') == 'Patient'])

            # Count appointments by status
            confirmed_count = len([a for a in appointments if a.get('status') == 'Confirmed'])
            pending_count = len([a for a in appointments if a.get('status') == 'Pending'])
            cancelled_count = len([a for a in appointments if a.get('status') == 'Cancelled'])

            # Update summary cards
            if hasattr(self, 'summary_cards_widgets') and self.summary_cards_widgets:
                # Total Appointments card
                appointments_card = self.summary_cards_widgets[0]
                value_label = appointments_card.findChild(QLabel, "value_label")
                subtitle_label = appointments_card.findChild(QLabel, "subtitle_label")
                if value_label and subtitle_label:
                    value_label.setText(f"{total_appointments}")
                    subtitle_label.setText(f"{confirmed_count} confirmed, {pending_count} pending")

                # Total Patients card
                patients_card = self.summary_cards_widgets[1]
                value_label = patients_card.findChild(QLabel, "value_label")
                subtitle_label = patients_card.findChild(QLabel, "subtitle_label")
                if value_label and subtitle_label:
                    # Count patients with appointments
                    patients_with_appointments = set()
                    for appointment in appointments:
                        patient_name = appointment.get('patient', '')
                        if patient_name:
                            patients_with_appointments.add(patient_name)

                    patients_with_appointments_count = len(patients_with_appointments)
                    value_label.setText(f"{total_patients}")
                    subtitle_label.setText(f"{patients_with_appointments_count} have appointments")

                # Total Revenue card
                revenue_card = self.summary_cards_widgets[2]
                value_label = revenue_card.findChild(QLabel, "value_label")
                subtitle_label = revenue_card.findChild(QLabel, "subtitle_label")
                if value_label and subtitle_label:
                    value_label.setText(f"₱{total_revenue:,.2f}")
                    subtitle_label.setText(f"From {completed_count} completed appointments")

            # Update service popularity chart
            self.update_service_popularity_chart()

            # Update revenue pie chart
            self.update_revenue_pie_chart_details(revenue_stats)

            QMessageBox.information(self, "Reports Updated",
                                    f"Reports refreshed successfully!\n\n"
                                    f"• Total Appointments: {total_appointments}\n"
                                    f"• Total Patients: {total_patients}\n"
                                    f"• Total Revenue: ₱{total_revenue:,.2f}")

        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load reports data: {str(e)}")
## Step13  Creates a horizontal bar chart showing the most frequently booked dental services, with bar lengths representing appointment counts and labels showing both counts and percentages.
    def update_service_popularity_chart(self):
        """Update the service popularity chart"""
        # This is a placeholder - the chart is created fresh each time
        pass

    def export_reports_to_pdf(self):
        """Export the reports to PDF file"""
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"smilehub_reports_{current_time}.pdf"

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Reports to PDF",
            filename,
            "PDF Files (*.pdf)"
        )

        if not file_path:
            return

        try:
            success = self.controller.export_reports_to_pdf(file_path)

            if success:
                QMessageBox.information(
                    self,
                    "Export Successful",
                    f"Reports exported successfully to:\n{file_path}"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Export Failed",
                    "Failed to export reports to PDF. Please try again."
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Export Error",
                f"An error occurred during export:\n{str(e)}"
            )

    # ---------------------------------------------------------
    # PAGE 7: PROFILE PAGE
    # ---------------------------------------------------------
    def create_profile_page(self):
        """Create the profile page for admin"""
        profile_widget = QWidget()
        profile_widget.setStyleSheet("""
            background-color: #D2D4DA;
            font-family: Arial;
        """)

        main_layout = QVBoxLayout(profile_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Profile card container
        profile_card = QFrame()
        profile_card.setFixedSize(450, 550)
        profile_card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 15px;
            }
        """)

        card_layout = QVBoxLayout(profile_card)
        card_layout.setContentsMargins(25, 25, 25, 25)
        card_layout.setSpacing(15)

        title = QLabel("Admin Profile")
        title.setFont(QFont("Arial", 22))
        title.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        admin_name = self.admin_data.get('name', 'Michael Jordan')
        subtitle = QLabel(f"{admin_name}")
        subtitle.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        subtitle.setStyleSheet("color: #0B3558; background-color: transparent;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(10)

        # Profile Information Display
        form_layout = QVBoxLayout()
        form_layout.setSpacing(12)

        # Admin ID section
        id_layout = QVBoxLayout()
        id_layout.setSpacing(5)
        id_label = QLabel("Admin ID:")
        id_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        id_label.setStyleSheet("color: #0B3558; background-color: transparent;")

        admin_id = self.admin_data.get('id', 100)
        id_display = f"{admin_id:03d}"

        id_value = QLabel(id_display)
        id_value.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        id_value.setStyleSheet("""
            color: #0B3558; 
            background-color: #F0F0F0; 
            padding: 8px 12px;
            border-radius: 8px;
        """)
        id_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        id_value.setMinimumHeight(35)

        id_layout.addWidget(id_label)
        id_layout.addWidget(id_value)
        form_layout.addLayout(id_layout)

        # Full Name section
        name_layout = QVBoxLayout()
        name_layout.setSpacing(5)
        name_label = QLabel("Full Name:")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_value = QLabel(self.admin_data.get('name', 'Michael Jordan'))
        name_value.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        name_value.setStyleSheet("""
            color: #0B3558; 
            background-color: #F0F0F0; 
            padding: 8px 12px; 
            border-radius: 8px;
        """)
        name_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_value.setMinimumHeight(35)
        name_value.setWordWrap(True)

        name_layout.addWidget(name_label)
        name_layout.addWidget(name_value)
        form_layout.addLayout(name_layout)

        # Email section
        email_layout = QVBoxLayout()
        email_layout.setSpacing(5)
        email_label = QLabel("Email:")
        email_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        email_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        email_value = QLabel(self.admin_data.get('email', 'jordan@gmail.com'))
        email_value.setFont(QFont("Arial", 12))
        email_value.setStyleSheet("""
            color: #0B3558; 
            background-color: #F0F0F0; 
            padding: 8px 12px; 
            border-radius: 8px;
        """)
        email_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        email_value.setMinimumHeight(35)
        email_value.setWordWrap(True)

        email_layout.addWidget(email_label)
        email_layout.addWidget(email_value)
        form_layout.addLayout(email_layout)

        # Role section
        role_layout = QVBoxLayout()
        role_layout.setSpacing(5)
        role_label = QLabel("Role:")
        role_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        role_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        role_value = QLabel("Admin")
        role_value.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        role_value.setStyleSheet("""
            color: #FFFFFF; 
            background-color: #FFD700;
            padding: 8px 12px; 
            border-radius: 8px;
        """)
        role_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        role_value.setMinimumHeight(35)

        role_layout.addWidget(role_label)
        role_layout.addWidget(role_value)
        form_layout.addLayout(role_layout)

        # Status section
        status_layout = QVBoxLayout()
        status_layout.setSpacing(5)
        status_label = QLabel("Status:")
        status_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        status_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        status_value = QLabel("Active")
        status_value.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        status_value.setStyleSheet("""
            color: #FFFFFF; 
            background-color: #4CAF50; 
            padding: 8px 12px; 
            border-radius: 8px;
        """)
        status_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_value.setMinimumHeight(35)

        status_layout.addWidget(status_label)
        status_layout.addWidget(status_value)
        form_layout.addLayout(status_layout)

        card_layout.addLayout(form_layout)
        card_layout.addStretch()

        # Back to Dashboard button
        back_btn = QPushButton("Back to Dashboard")
        back_btn.setFixedSize(150, 35)
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #0B3558;
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #0d416d;
            }
            QPushButton:pressed {
                background-color: #092a46;
            }
        """)
        back_btn.clicked.connect(lambda: self.switch_to_page(0))

        button_container = QHBoxLayout()
        button_container.addStretch()
        button_container.addWidget(back_btn)
        button_container.addStretch()

        card_layout.addLayout(button_container)

        main_layout.addStretch()
        main_layout.addWidget(profile_card, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addStretch()

        self.stacked_widget.addWidget(profile_widget)

    def load_profile_data(self):
        """Load current admin's profile data"""
        pass