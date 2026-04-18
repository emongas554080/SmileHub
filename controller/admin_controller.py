import os
import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from view.admin_login import AdminLoginWindow
from view.admin_dashboard import AdminDashboardWindow
from data_managers import (
    AppointmentManager, ServicesManager, UserManager,
    ActivityLogManager, PDFExporter, DatabaseManager
)
import functools
from datetime import datetime

##Step4 Initiates three separate data requests to gather revenue statistics, all appointments, and all users from the system.
class AdminController:
    """Controller for Admin module - MVC Architecture - FIXED TO SHOW ALL APPOINTMENTS"""

    def __init__(self, main_window):
        self.main_window = main_window
        self.login_view = None
        self.dashboard_view = None
        self.admin_data = None
        # Initialize managers
        self._initialize_managers()

    def _initialize_managers(self):
        """Initialize all data managers"""
        try:
            # Initialize database - FORCE APPOINTMENTS
            print("\n" + "=" * 60)
            print("ADMIN CONTROLLER: INITIALIZING DATABASE WITH DEFAULT APPOINTMENTS")
            print("=" * 60)
            DatabaseManager.initialize()

            # FORCE LOAD APPOINTMENTS TO ENSURE THEY EXIST
            appointments = AppointmentManager.load_appointments()
            print(f"✓ Loaded {len(appointments)} appointments")
        except Exception as e:
            print(f"Database initialization error: {e}")

    def show_login(self):
        """Show admin login window"""
        if not self.login_view:
            self.login_view = AdminLoginWindow(self.main_window, self)
        self.login_view.show()

    def handle_login(self, email, password):
        """Handle admin login"""
        try:
            success, result = UserManager.login_admin(email, password)
            if success:
                # If login successful, result is admin user data
                self.admin_data = result
                # Log the activity
                ActivityLogManager.add_activity_log(
                    self.admin_data.get('name', 'Michael Jordan'),
                    'Admin',
                    'Admin Login',
                    'System',
                    'Admin logged into the system'
                )
                return True, self.admin_data  # Return success and admin data
            else:
                return False, result  # Return error message
        except Exception as e:
            return False, f"Login error: {str(e)}"

    def show_dashboard(self, admin_data=None):
        """Show admin dashboard after successful login"""
        if admin_data:
            self.admin_data = admin_data
        if not self.dashboard_view and self.admin_data:
            self.dashboard_view = AdminDashboardWindow(self, self.admin_data)
        if self.login_view:
            self.login_view.hide()
        if self.dashboard_view:
            self.dashboard_view.show()

    def logout(self):
        """Handle admin logout"""
        if self.dashboard_view:
            # Log the activity
            ActivityLogManager.add_activity_log(
                self.admin_data.get('name', 'Admin'),
                'Admin',
                'Admin Logout',
                'System',
                'Admin logged out of the system'
            )
            self.dashboard_view.close()
            self.dashboard_view = None
        if self.login_view:
            self.login_view.close()
            self.login_view = None
        self.admin_data = None
        self.main_window.show()
## Step7 Formats the raw database results into structured Python dictionaries and lists that the UI can easily consume.
    def get_all_users(self):
        """Get all users from database"""
        return UserManager.load_users()

    def search_users(self, search_text):
        """Search users"""
        users = UserManager.load_users()
        if not search_text:
            return users
        search_lower = search_text.lower()
        filtered_users = []
        for user in users:
            if (search_lower in user.get('name', '').lower() or
                    search_lower in user.get('email', '').lower() or
                    search_lower in user.get('role', '').lower()):
                filtered_users.append(user)
        return filtered_users

    def register_user(self, user_data):
        """Register a new user (patient)"""
        return UserManager.register_user(user_data)

    def update_user_profile(self, user_id, user_data):
        """Update user profile"""
        return UserManager.update_user_profile(user_id, user_data)

    def delete_user(self, user_id):
        """Delete a user"""
        success = UserManager.delete_user(user_id)
        if success:
            # Log the activity
            ActivityLogManager.add_activity_log(
                self.admin_data.get('name', 'Admin'),
                'Admin',
                'User Deleted',
                'User Management',
                f"User deleted (ID: {user_id})"
            )
        return success
# Step6 Controller - Get All Appointments Reports Database Query Execution
    def get_all_appointments(self):
        """Get ALL appointments - FORCED TO SHOW ALL"""
        print("\n" + "=" * 60)
        print("ADMIN CONTROLLER: GETTING ALL APPOINTMENTS")
        print("=" * 60)

        # Force load appointments
        appointments = AppointmentManager.load_appointments()

        # Debug output
        print(f"Controller: Loaded {len(appointments)} appointments")
        if appointments:
            print(f"First appointment: {appointments[0].get('patient')} - {appointments[0].get('status')}")
            # Count by status
            completed = len([a for a in appointments if a.get('status') == 'Completed'])
            confirmed = len([a for a in appointments if a.get('status') == 'Confirmed'])
            pending = len([a for a in appointments if a.get('status') == 'Pending'])
            cancelled = len([a for a in appointments if a.get('status') == 'Cancelled'])
            print(
                f"Status breakdown: Completed={completed}, Confirmed={confirmed}, Pending={pending}, Cancelled={cancelled}")

        return appointments

    def search_appointments(self, search_text):
        """Search appointments"""
        appointments = self.get_all_appointments()  # Use fixed method
        if not search_text:
            return appointments
        search_lower = search_text.lower()
        filtered_appointments = []
        for appointment in appointments:
            if (search_lower in appointment.get('patient', '').lower() or
                    search_lower in appointment.get('service', '').lower() or
                    search_lower in appointment.get('dentist', '').lower() or
                    search_lower in appointment.get('status', '').lower()):
                filtered_appointments.append(appointment)
        return filtered_appointments

    def add_appointment(self, appointment_data):
        """Add new appointment"""
        print(f"Controller: Adding appointment for {appointment_data.get('patient')}")
        # Ensure required fields
        if 'status' not in appointment_data:
            appointment_data['status'] = 'Confirmed'
        # Add the appointment
        appointment_id = AppointmentManager.add_appointment(appointment_data)
        if appointment_id:
            print(f"Controller: Appointment added successfully, ID: {appointment_id}")
        return appointment_id

    def cancel_appointment(self, appointment_id):
        """Cancel an appointment"""
        return AppointmentManager.cancel_appointment(appointment_id)

    def mark_as_completed(self, appointment_id):
        """Mark an appointment as completed"""
        return AppointmentManager.mark_as_completed(appointment_id)

    def update_appointment(self, appointment_id, appointment_data):
        """Update an appointment"""
        return AppointmentManager.update_appointment(appointment_id, appointment_data)

    def delete_appointment(self, appointment_id):
        """Delete an appointment"""
        print(f"Controller: Deleting appointment ID: {appointment_id}")
        success = AppointmentManager.delete_appointment(appointment_id)
        return success

    def get_appointments_by_patient(self, patient_email):
        """Get appointments for a patient"""
        return AppointmentManager.get_appointments_by_patient(patient_email)

    def get_all_services(self):
        """Get all services"""
        return ServicesManager.load_services()

    def search_services(self, search_text):
        """Search services"""
        services = ServicesManager.load_services()
        if not search_text:
            return services
        search_lower = search_text.lower()
        filtered_services = []
        for service in services:
            if (search_lower in service.get('name', '').lower() or
                    search_lower in service.get('code', '').lower() or
                    search_lower in service.get('description', '').lower()):
                filtered_services.append(service)
        return filtered_services

    def add_service(self, service_data):
        """Add a new service"""
        success, service_id = ServicesManager.add_service(service_data)
        if success:
            # Log the activity
            ActivityLogManager.add_activity_log(
                self.admin_data.get('name', 'Admin'),
                'Admin',
                'Service Added',
                'Services',
                f"New service added: {service_data.get('name', 'Unknown')}"
            )
        return service_id if success else None

    def update_service(self, service_id, service_data):
        """Update a service"""
        success = ServicesManager.update_service(service_id, service_data)
        if success:
            # Log the activity
            ActivityLogManager.add_activity_log(
                self.admin_data.get('name', 'Admin'),
                'Admin',
                'Service Updated',
                'Services',
                f"Service updated: {service_data.get('name', 'Unknown')}"
            )
        return success

    def delete_service(self, service_id):
        """Delete a service"""
        success = ServicesManager.delete_service(service_id)
        if success:
            # Log the activity
            ActivityLogManager.add_activity_log(
                self.admin_data.get('name', 'Admin'),
                'Admin',
                'Service Deleted',
                'Services',
                f"Service deleted (ID: {service_id})"
            )
        return success

    def get_all_patients(self):
        """Get all patients"""
        return UserManager.get_all_patients()

    def search_patients(self, search_text):
        """Search patients"""
        patients = UserManager.get_all_patients()
        if not search_text:
            return patients
        search_lower = search_text.lower()
        filtered_patients = []
        for patient in patients:
            if (search_lower in patient.get('name', '').lower() or
                    search_lower in patient.get('email', '').lower() or
                    search_lower in patient.get('phone', '').lower() or
                    search_lower in str(patient.get('age', '')).lower() or
                    search_lower in patient.get('sex', '').lower()):
                filtered_patients.append(patient)
        return filtered_patients

    def get_activity_logs(self, filters=None):
        """Get activity logs"""
        logs = ActivityLogManager.load_activity_logs()
        if filters and 'search_text' in filters:
            search_text = filters['search_text'].lower()
            filtered_logs = []
            for log in logs:
                if (search_text in log.get('user_name', '').lower() or
                        search_text in log.get('action', '').lower() or
                        search_text in log.get('category', '').lower() or
                        search_text in log.get('details', '').lower()):
                    filtered_logs.append(log)
            return filtered_logs
        return logs
## Step5  Acts as a middleman that receives the data requests from the view and forwards them to the appropriate managers or model.
    def get_revenue_statistics(self):
        """Get revenue statistics"""
        return AppointmentManager.get_revenue_statistics()

    def export_reports_to_pdf(self, file_path):
        """Export reports to PDF"""
        try:
            # Prepare report data
            report_data = []
            # Get data
            revenue_stats = AppointmentManager.get_revenue_statistics()
            appointments = self.get_all_appointments()
            users = UserManager.load_users()
            services = ServicesManager.load_services()
            activity_logs = ActivityLogManager.load_activity_logs()
            # Calculate statistics
            total_appointments = len(appointments)
            total_patients = len([u for u in users if u.get('role') == 'Patient'])
            total_revenue = revenue_stats['total_revenue']
            # 1. Summary Statistics
            summary_rows = [
                ["Total Appointments", str(total_appointments)],
                ["Total Patients", str(total_patients)],
                ["Total Services", str(len(services))],
                ["Total Revenue", f"₱{total_revenue:,.2f}"],
                ["Generated By", self.admin_data.get('name', 'Admin')],
                ["Generated On", datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
            ]
            report_data.append({
                'title': 'Clinic Summary Statistics',
                'headers': ['Metric', 'Value'],
                'rows': summary_rows
            })
            # 2. Appointment Status
            confirmed_count = len([a for a in appointments if a.get('status') == 'Confirmed'])
            pending_count = len([a for a in appointments if a.get('status') == 'Pending'])
            completed_count = len([a for a in appointments if a.get('status') == 'Completed'])
            cancelled_count = len([a for a in appointments if a.get('status') == 'Cancelled'])
            status_rows = [
                ["Confirmed", str(confirmed_count)],
                ["Pending", str(pending_count)],
                ["Completed", str(completed_count)],
                ["Cancelled", str(cancelled_count)],
                ["Total", str(total_appointments)]
            ]
            report_data.append({
                'title': 'Appointment Status Breakdown',
                'headers': ['Status', 'Count'],
                'rows': status_rows
            })
            # 3. Recent Activities
            recent_activities = activity_logs[-10:] if len(activity_logs) > 10 else activity_logs
            recent_activities.reverse()
            activity_rows = []
            for i, activity in enumerate(recent_activities[:10]):
                activity_rows.append([
                    str(i + 1),
                    activity.get('user_name', 'N/A'),
                    activity.get('action', 'N/A'),
                    activity.get('category', 'N/A'),
                    activity.get('timestamp', 'N/A')
                ])
            report_data.append({
                'title': 'Recent Activities (Last 10)',
                'headers': ['#', 'User', 'Action', 'Category', 'Timestamp'],
                'rows': activity_rows
            })
            # 4. Recent Appointments
            appointment_rows = []
            for i, appointment in enumerate(appointments[:10]):
                appointment_rows.append([
                    str(i + 1),
                    appointment.get('patient', 'N/A'),
                    appointment.get('date', 'N/A'),
                    appointment.get('service', 'N/A'),
                    appointment.get('status', 'N/A'),
                    appointment.get('cost', 'N/A')
                ])
            report_data.append({
                'title': 'Recent Appointments (Last 10)',
                'headers': ['#', 'Patient', 'Date', 'Service', 'Status', 'Cost'],
                'rows': appointment_rows
            })
            # 5. Patient Statistics
            patients = UserManager.get_all_patients()
            patient_rows = []
            for i, patient in enumerate(patients[:10]):
                patient_appointments = [a for a in appointments if a.get('patient') == patient.get('name')]
                patient_rows.append([
                    str(i + 1),
                    patient.get('name', 'N/A'),
                    str(patient.get('age', 'N/A')),
                    patient.get('sex', 'N/A'),
                    str(len(patient_appointments))
                ])
            report_data.append({
                'title': 'Patient Statistics (Top 10)',
                'headers': ['#', 'Patient Name', 'Age', 'Sex', 'Appointment Count'],
                'rows': patient_rows
            })
            # Export to PDF
            return PDFExporter.export_reports_to_pdf(report_data, file_path)
        except Exception as e:
            print(f"PDF export error: {e}")
            return False

    def show_message_dialog(self, parent, title, message, is_error=True):
        """Show custom message dialog"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
        from PyQt6.QtGui import QFont
        from PyQt6.QtCore import Qt
        dialog = QDialog(parent)
        dialog.setWindowTitle(title)
        dialog.setModal(True)
        dialog.setFixedSize(350, 200)
        dialog.setStyleSheet("""
            QDialog {
                background-color: white;
                border: 1px solid #CCCCCC;
                border-radius: 8px;
            }
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        # Icon and title
        title_layout = QHBoxLayout()
        title_layout.setSpacing(15)
        icon_label = QLabel()
        if is_error:
            icon_label.setText("❌")
        else:
            icon_label.setText("✅")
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
        ok_button.clicked.connect(dialog.accept)
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addStretch()
        layout.addLayout(title_layout)
        layout.addWidget(message_label)
        layout.addStretch()
        layout.addLayout(button_layout)
        dialog.setLayout(layout)
        dialog.exec()