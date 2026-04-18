# controller/staff_controller.py
import sys
import os
from PyQt6.QtWidgets import QMessageBox, QApplication, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton
from PyQt6.QtGui import QFont, QIntValidator
from PyQt6.QtCore import Qt  # <-- ADD THIS IMPORT
import subprocess
import platform

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import model and view
try:
    from model.staff_model import StaffModel
    from view.staff_login import StaffLoginView
    from view.staff_dashboard import StaffDashboardView

    print("✓ MVC modules imported from subdirectories")
except ImportError as e:
    print(f"Import error: {e}")
    try:
        from staff_model import StaffModel
        from staff_login import StaffLoginView
        from staff_dashboard import StaffDashboardView

        print("✓ MVC modules imported directly")
    except ImportError as e:
        print(f"Fatal import error: {e}")


        class StaffModel:
            @staticmethod
            def authenticate_staff(email, password):
                return False, "Module not loaded"

            @staticmethod
            def log_activity(user_name, user_role, action, category, details=""):
                return True

            @staticmethod
            def get_total_appointments():
                return 0

            @staticmethod
            def get_total_patients():
                return 0

            @staticmethod
            def get_total_revenue():
                return 0.0, 0

            @staticmethod
            def get_all_appointments():
                return []

            @staticmethod
            def search_appointments(search_text):
                return []

            @staticmethod
            def add_appointment(data):
                return None

            @staticmethod
            def update_appointment(appointment_id, data):
                return False

            @staticmethod
            def cancel_appointment(appointment_id):
                return False

            @staticmethod
            def delete_appointment(appointment_id):
                return False

            @staticmethod
            def get_all_patients():
                return []

            @staticmethod
            def search_patients(search_text):
                return []

            @staticmethod
            def get_patient_appointments(patient_email):
                return []

            @staticmethod
            def update_patient_profile(patient_id, patient_data):
                return False

            @staticmethod
            def delete_patient(patient_id):
                return False

            @staticmethod
            def register_patient(patient_data):
                return False, "Module not loaded"

            @staticmethod
            def get_service_cost(service_name):
                return "₱0.00"

            @staticmethod
            def update_staff_profile(user_id, user_data):
                return False


        class StaffLoginView:
            def __init__(self): pass


        class StaffDashboardView:
            def __init__(self, data): pass


class staff_controller:
    """Controller for staff module"""

    def __init__(self, main_window):
        self.main_window = main_window
        self.current_view = None
        self.staff_data = None
        self.dashboard_view = None
        self.login_view = None
        self.services_data = None

        print("✓ StaffController initialized successfully")

    def show_login(self):
        """Show staff login view"""
        print("\n[CONTROLLER] Showing login view...")

        if self.current_view:
            try:
                self.current_view.close()
            except:
                pass

        try:
            self.login_view = StaffLoginView()
            print("✓ Login view created")

            self.login_view.login_attempted.connect(self.handle_login)
            self.login_view.back_requested.connect(self.back_to_main)

            self.login_view.center_on_screen()
            self.login_view.show()

            self.current_view = self.login_view
            print("✓ Login view displayed")

        except Exception as e:
            print(f"✗ Error showing login: {e}")
            import traceback
            traceback.print_exc()
            self.show_error("Error", f"Cannot show login form: {str(e)}")

    def handle_login(self, email, password):
        """Handle staff login"""
        print(f"\n[CONTROLLER] Handling login for: {email}")

        if not email or not password:
            self.show_error("Error", "Please fill in all fields")
            return

        try:
            success, result = StaffModel.authenticate_staff(email, password)

            if success:
                print(f"✓ Login successful for: {email}")
                self.staff_data = result

                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'User Login',
                    'Authentication',
                    f"Staff logged in: {email}"
                )

                self.show_dashboard()
            else:
                print(f"✗ Login failed: {result}")
                self.show_error("Login Failed", result)

        except Exception as e:
            print(f"✗ Error in handle_login: {e}")
            self.show_error("Error", f"Login error: {str(e)}")

    def show_dashboard(self):
        """Show staff dashboard"""
        print("\n[CONTROLLER] Showing dashboard...")

        if self.current_view:
            try:
                self.current_view.close()
            except:
                pass

        try:
            self.dashboard_view = StaffDashboardView(self.staff_data)
            print("✓ Dashboard view created")

            # Connect signals
            self.dashboard_view.dashboard_selected.connect(lambda: self.switch_dashboard_page(0))
            self.dashboard_view.appointments_selected.connect(lambda: self.switch_dashboard_page(1))
            self.dashboard_view.patients_selected.connect(lambda: self.switch_dashboard_page(2))
            self.dashboard_view.profile_selected.connect(lambda: self.switch_dashboard_page(3))
            self.dashboard_view.logout_requested.connect(self.handle_logout)
            self.dashboard_view.book_service.connect(self.handle_book_service)
            self.dashboard_view.confirm_appointment.connect(self.handle_confirm_appointment)

            # Appointment CRUD signals
            self.dashboard_view.cancel_appointment_signal.connect(self.handle_cancel_appointment)
            self.dashboard_view.delete_appointment_signal.connect(self.handle_delete_appointment)
            self.dashboard_view.edit_appointment_signal.connect(self.handle_edit_appointment)

            # Patient signals
            self.dashboard_view.view_patient_details_signal.connect(self.handle_view_patient_details)
            self.dashboard_view.edit_patient_signal.connect(self.handle_edit_patient)
            self.dashboard_view.delete_patient_signal.connect(self.handle_delete_patient)
            self.dashboard_view.add_patient_signal.connect(self.handle_add_patient)

            self.dashboard_view.save_profile.connect(self.handle_save_profile)
            self.dashboard_view.refresh_dashboard.connect(self.load_dashboard_data)
            self.dashboard_view.refresh_appointments.connect(self.handle_view_appointments)
            self.dashboard_view.refresh_patients.connect(self.handle_view_patients)

            self.dashboard_view.center_on_screen()
            self.dashboard_view.show()

            self.current_view = self.dashboard_view
            print("✓ Dashboard displayed")

            self.load_dashboard_data()

        except Exception as e:
            print(f"✗ Error showing dashboard: {e}")
            import traceback
            traceback.print_exc()
            self.show_error("Error", f"Cannot show dashboard: {str(e)}")

    def switch_dashboard_page(self, index):
        """Switch dashboard page"""
        if self.dashboard_view and hasattr(self.dashboard_view, 'stacked_widget'):
            try:
                self.dashboard_view.stacked_widget.setCurrentIndex(index)
                if hasattr(self.dashboard_view, 'set_active_menu'):
                    self.dashboard_view.set_active_menu(index)

                if index == 1:
                    self.handle_view_appointments()
                elif index == 2:
                    self.handle_view_patients()

            except Exception as e:
                print(f"Error switching page: {e}")

    def load_dashboard_data(self):
        """Load initial dashboard data"""
        print("[CONTROLLER] Loading dashboard data...")

        try:
            total_appointments = StaffModel.get_total_appointments()
            total_patients = StaffModel.get_total_patients()
            total_revenue, completed_count = StaffModel.get_total_revenue()

            if hasattr(self.dashboard_view, 'update_dashboard_cards'):
                self.dashboard_view.update_dashboard_cards(
                    total_appointments, total_patients, total_revenue, completed_count
                )
                print(f"✓ Dashboard cards updated: Appointments={total_appointments}, "
                      f"Patients={total_patients}, Revenue=₱{total_revenue:,.2f}")

            services_data = [
                {"name": "Dental Filling", "price": "₱2,500.00", "description": "Composite filling for cavities",
                 "image": "dental_filling.png"},
                {"name": "Dental Implant", "price": "₱20,000.00", "description": "Implant placement",
                 "image": "dental_implant.png"},
                {"name": "Emergency Visit", "price": "₱900.00", "description": "Urgent dental care",
                 "image": "emergency_visit.png"},
                {"name": "Orthodontic Braces", "price": "₱25,000.00", "description": "Braces installation",
                 "image": "orthodontic_braces.png"},
                {"name": "Root Canal", "price": "₱4,500.00", "description": "Therapy for infected tooth",
                 "image": "root_canal.png"},
                {"name": "Veneers", "price": "₱8,000.00", "description": "Dental veneers", "image": "veneers.png"},
                {"name": "Dental X-Ray", "price": "₱800.00", "description": "Panoramic imaging",
                 "image": "dental_xray.png"},
                {"name": "Gum Treatment", "price": "₱3,200.00", "description": "Scaling & root planing",
                 "image": "gum_treatment.png"},
                {"name": "Pediatric Check-Up", "price": "₱1,000.00", "description": "Child dental exam",
                 "image": "pediatric_checkup.png"},
                {"name": "Teeth Whitening", "price": "₱3,500.00", "description": "In-office bleaching",
                 "image": "teeth_whitening.png"},
                {"name": "Wisdom Tooth Removal", "price": "₱6,500.00", "description": "Wisdom tooth extraction",
                 "image": "wisdom_tooth.png"}
            ]

            if hasattr(self.dashboard_view, 'load_appointment_cards_grid'):
                self.dashboard_view.load_appointment_cards_grid(services_data)
                print("✓ Services catalog loaded")

        except Exception as e:
            print(f"✗ Error loading dashboard data: {e}")
            import traceback
            traceback.print_exc()

    # ==================== APPOINTMENT METHODS ====================
    def handle_view_appointments(self):
        """Handle view appointments request"""
        print("[CONTROLLER] Loading appointments...")

        try:
            appointments = StaffModel.get_all_appointments()
            print(f"✓ Found {len(appointments)} appointments")

            if hasattr(self.dashboard_view, 'appointment_search_input'):
                search_text = self.dashboard_view.appointment_search_input.text()
                if search_text:
                    appointments = StaffModel.search_appointments(search_text)
                    print(f"✓ Filtered to {len(appointments)} appointments matching '{search_text}'")

            if hasattr(self.dashboard_view, 'load_appointments_cards'):
                self.dashboard_view.load_appointments_cards(appointments)

        except Exception as e:
            print(f"✗ Error loading appointments: {e}")
            import traceback
            traceback.print_exc()

    def handle_confirm_appointment(self, appointment_data):
        """Handle confirm appointment"""
        print("[CONTROLLER] Confirming appointment...")

        required_fields = ['patient', 'email', 'date', 'time', 'service', 'dentist', 'cost']
        for field in required_fields:
            if not appointment_data.get(field):
                self.show_error("Validation Error", f"Please fill in {field}.")
                return

        if appointment_data.get('dentist') == "Select Dentist":
            self.show_error("Validation Error", "Please select dentist.")
            return

        try:
            appointment_id = StaffModel.add_appointment(appointment_data)

            if appointment_id:
                print(f"✓ Appointment created with ID: {appointment_id}")

                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Appointment Booking',
                    'Appointments',
                    f"New appointment: {appointment_data.get('service')} on {appointment_data.get('date')}"
                )

                success_msg = f"""Appointment scheduled successfully!

Appointment ID: {appointment_id:03d}
Patient: {appointment_data.get('patient')}
Date: {appointment_data.get('date')}
Time: {appointment_data.get('time')}
Dentist: {appointment_data.get('dentist')}
Service: {appointment_data.get('service')}
Cost: {appointment_data.get('cost')}
Status: Pending"""

                self.show_message("Success", success_msg, False)

                self.load_dashboard_data()
                self.handle_view_appointments()
                self.switch_dashboard_page(0)
            else:
                self.show_error("Error", "Failed to schedule appointment.")

        except Exception as e:
            print(f"✗ Error creating appointment: {e}")
            import traceback
            traceback.print_exc()
            self.show_error("Error", f"Failed to schedule: {str(e)}")

    def handle_edit_appointment(self, appointment_data):
        """Handle edit appointment"""
        print(f"[CONTROLLER] Editing appointment for: {appointment_data.get('patient')}")

        try:
            appointments = StaffModel.get_all_appointments()
            appointment_id = None
            for appt in appointments:
                if (appt.get('patient') == appointment_data.get('patient') and
                        appt.get('date') == appointment_data.get('date') and
                        appt.get('time') == appointment_data.get('time')):
                    appointment_id = appt.get('id')
                    break

            if not appointment_id:
                self.show_error("Error", "Cannot find appointment ID to update.")
                return

            success = StaffModel.update_appointment(appointment_id, appointment_data)

            if success:
                print(f"✓ Appointment {appointment_id} updated")

                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Appointment Update',
                    'Appointments',
                    f"Appointment updated (ID: {appointment_id})"
                )

                self.handle_view_appointments()
                self.load_dashboard_data()

                self.show_message("Success", "Appointment updated successfully!", False)
            else:
                self.show_error("Error", "Failed to update appointment.")

        except Exception as e:
            print(f"✗ Error editing appointment: {e}")
            self.show_error("Error", f"Failed to update: {str(e)}")

    def handle_cancel_appointment(self, appointment_id):
        """Handle cancel appointment"""
        print(f"[CONTROLLER] Cancelling appointment ID: {appointment_id}")

        reply = QMessageBox.question(
            self.dashboard_view,
            "Cancel Appointment",
            "Are you sure you want to cancel this appointment?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = StaffModel.cancel_appointment(appointment_id)

            if success:
                print(f"✓ Appointment {appointment_id} cancelled")

                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Appointment Cancellation',
                    'Appointments',
                    f"Appointment cancelled (ID: {appointment_id})"
                )

                self.handle_view_appointments()
                self.load_dashboard_data()

                self.show_message("Success", "Appointment cancelled successfully!", False)
            else:
                self.show_error("Error", "Failed to cancel appointment.")

    def handle_delete_appointment(self, appointment_id):
        """Handle delete appointment"""
        print(f"[CONTROLLER] Deleting appointment ID: {appointment_id}")

        reply = QMessageBox.question(
            self.dashboard_view,
            "Delete Appointment",
            "Are you sure you want to permanently delete this appointment?\nThis action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = StaffModel.delete_appointment(appointment_id)

            if success:
                print(f"✓ Appointment {appointment_id} deleted")

                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Appointment Deletion',
                    'Appointments',
                    f"Appointment permanently deleted (ID: {appointment_id})"
                )

                self.handle_view_appointments()
                self.load_dashboard_data()

                self.show_message("Success", "Appointment deleted successfully!", False)
            else:
                self.show_error("Error", "Failed to delete appointment.")

    # ==================== PATIENT METHODS ====================
    def handle_view_patients(self):
        """Handle view patients request"""
        print("[CONTROLLER] Loading patients...")

        try:
            patients = StaffModel.get_all_patients()
            print(f"✓ Found {len(patients)} patients")

            if hasattr(self.dashboard_view, 'patient_search_input'):
                search_text = self.dashboard_view.patient_search_input.text()
                if search_text:
                    patients = StaffModel.search_patients(search_text)
                    print(f"✓ Filtered to {len(patients)} patients matching '{search_text}'")

            if hasattr(self.dashboard_view, 'load_patients_cards'):
                self.dashboard_view.load_patients_cards(patients)

        except Exception as e:
            print(f"✗ Error loading patients: {e}")
            import traceback
            traceback.print_exc()

    def handle_view_patient_details(self, patient):
        """View patient details"""
        appointments = StaffModel.get_patient_appointments(patient.get('email', ''))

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

    def handle_edit_patient(self, patient):
        """Handle edit patient request"""
        print(f"[CONTROLLER] Editing patient: {patient.get('name')}")

        dialog = QDialog(self.dashboard_view)
        dialog.setWindowTitle(f"Edit Patient: {patient.get('name', 'N/A')}")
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

        title = QLabel(f"Edit Patient: {patient.get('name', 'N/A')}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Name field
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Full Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_input = QLineEdit()
        name_input.setText(patient.get('name', ''))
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
        email_input.setText(patient.get('email', ''))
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

        # Phone field
        phone_field_layout = QVBoxLayout()
        phone_field_layout.setSpacing(8)
        phone_label = QLabel("Phone Number")
        phone_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        phone_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        phone_input = QLineEdit()
        phone_input.setText(patient.get('phone', ''))
        phone_input.setFixedHeight(38)
        phone_input.setStyleSheet("""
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

        phone_field_layout.addWidget(phone_label)
        phone_field_layout.addWidget(phone_input)
        form_layout.addLayout(phone_field_layout)

        # Age field
        age_field_layout = QVBoxLayout()
        age_field_layout.setSpacing(8)
        age_label = QLabel("Age *")
        age_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        age_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        age_input = QLineEdit()
        age_input.setText(str(patient.get('age', '')))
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
        """)
        age_validator = QIntValidator(1, 120)
        age_input.setValidator(age_validator)

        age_field_layout.addWidget(age_label)
        age_field_layout.addWidget(age_input)
        form_layout.addLayout(age_field_layout)

        # Sex field
        sex_field_layout = QVBoxLayout()
        sex_field_layout.setSpacing(8)
        sex_label = QLabel("Sex/Gender")
        sex_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        sex_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        sex_combo = QComboBox()
        sex_combo.addItems(["Select Sex/Gender", "Male", "Female", "Other", "Prefer not to say"])
        sex_combo.setCurrentText(patient.get('sex', 'Select Sex/Gender'))
        sex_combo.setFixedHeight(38)
        sex_combo.setStyleSheet("""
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

        sex_field_layout.addWidget(sex_label)
        sex_field_layout.addWidget(sex_combo)
        form_layout.addLayout(sex_field_layout)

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

        def save_patient():
            if not name_input.text().strip():
                self.show_error("Validation Error", "Name is required.")
                return

            if not email_input.text().strip():
                self.show_error("Validation Error", "Email is required.")
                return

            if "@" not in email_input.text() or "." not in email_input.text():
                self.show_error("Validation Error", "Please enter a valid email address.")
                return

            if not age_input.text().strip():
                self.show_error("Validation Error", "Age is required.")
                return

            if not age_input.text().isdigit() or int(age_input.text()) <= 0 or int(age_input.text()) > 120:
                self.show_error("Validation Error", "Please enter a valid age (1-120).")
                return

            if sex_combo.currentText() == "Select Sex/Gender":
                self.show_error("Validation Error", "Please select sex/gender.")
                return

            patient_data = {
                'name': name_input.text().strip(),
                'email': email_input.text().strip(),
                'phone': phone_input.text().strip(),
                'age': int(age_input.text()),
                'sex': sex_combo.currentText()
            }

            success = StaffModel.update_patient_profile(patient.get('id'), patient_data)
            if success:
                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Patient Update',
                    'User Management',
                    f"Patient updated: {patient_data.get('name')}"
                )
                self.show_message("Success", "Patient updated successfully!", False)
                dialog.accept()
                self.handle_view_patients()
            else:
                self.show_error("Error", "Failed to update patient.")

        save_btn.clicked.connect(save_patient)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def handle_delete_patient(self, patient_id):
        """Handle delete patient request"""
        print(f"[CONTROLLER] Deleting patient ID: {patient_id}")

        reply = QMessageBox.question(
            self.dashboard_view,
            "Delete Patient",
            "Are you sure you want to delete this patient?\nThis action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = StaffModel.delete_patient(patient_id)
            if success:
                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Patient Deletion',
                    'User Management',
                    f"Patient deleted (ID: {patient_id})"
                )
                self.show_message("Success", "Patient deleted successfully!", False)
                self.handle_view_patients()
            else:
                self.show_error("Error", "Failed to delete patient.")

    def handle_add_patient(self):
        """Handle add patient request"""
        print("[CONTROLLER] Adding new patient...")

        dialog = QDialog(self.dashboard_view)
        dialog.setWindowTitle("Add New Patient")
        dialog.setFixedSize(400, 600)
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

        title = QLabel("Add New Patient")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0B3558; background-color: transparent;")
        layout.addWidget(title)

        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        # Full Name
        name_field_layout = QVBoxLayout()
        name_field_layout.setSpacing(8)
        name_label = QLabel("Full Name *")
        name_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        name_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        name_input = QLineEdit()
        name_input.setPlaceholderText("Enter patient's full name")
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
        """)

        name_field_layout.addWidget(name_label)
        name_field_layout.addWidget(name_input)
        form_layout.addLayout(name_field_layout)

        # Email
        email_field_layout = QVBoxLayout()
        email_field_layout.setSpacing(8)
        email_label = QLabel("Email Address *")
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

        # Phone
        phone_field_layout = QVBoxLayout()
        phone_field_layout.setSpacing(8)
        phone_label = QLabel("Phone Number")
        phone_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        phone_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        phone_input = QLineEdit()
        phone_input.setPlaceholderText("09123456789")
        phone_input.setFixedHeight(38)
        phone_input.setStyleSheet("""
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

        phone_field_layout.addWidget(phone_label)
        phone_field_layout.addWidget(phone_input)
        form_layout.addLayout(phone_field_layout)

        # Password
        password_field_layout = QVBoxLayout()
        password_field_layout.setSpacing(8)
        password_label = QLabel("Password *")
        password_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        password_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        password_input = QLineEdit()
        password_input.setPlaceholderText("Enter password")
        password_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_input.setFixedHeight(38)
        password_input.setStyleSheet("""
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

        password_field_layout.addWidget(password_label)
        password_field_layout.addWidget(password_input)
        form_layout.addLayout(password_field_layout)

        # Confirm Password
        confirm_field_layout = QVBoxLayout()
        confirm_field_layout.setSpacing(8)
        confirm_label = QLabel("Confirm Password *")
        confirm_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        confirm_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        confirm_input = QLineEdit()
        confirm_input.setPlaceholderText("Confirm password")
        confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_input.setFixedHeight(38)
        confirm_input.setStyleSheet("""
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

        confirm_field_layout.addWidget(confirm_label)
        confirm_field_layout.addWidget(confirm_input)
        form_layout.addLayout(confirm_field_layout)

        # Age
        age_field_layout = QVBoxLayout()
        age_field_layout.setSpacing(8)
        age_label = QLabel("Age *")
        age_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        age_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        age_input = QLineEdit()
        age_input.setPlaceholderText("Enter age (e.g., 25)")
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
        """)
        age_validator = QIntValidator(1, 120)
        age_input.setValidator(age_validator)

        age_field_layout.addWidget(age_label)
        age_field_layout.addWidget(age_input)
        form_layout.addLayout(age_field_layout)

        # Sex
        sex_field_layout = QVBoxLayout()
        sex_field_layout.setSpacing(8)
        sex_label = QLabel("Sex/Gender *")
        sex_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        sex_label.setStyleSheet("color: #0B3558; margin-bottom: 5px; background-color: transparent;")

        sex_combo = QComboBox()
        sex_combo.addItems(["Select Sex/Gender", "Male", "Female", "Other", "Prefer not to say"])
        sex_combo.setCurrentIndex(0)
        sex_combo.setFixedHeight(38)
        sex_combo.setStyleSheet("""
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

        sex_field_layout.addWidget(sex_label)
        sex_field_layout.addWidget(sex_combo)
        form_layout.addLayout(sex_field_layout)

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

        save_btn = QPushButton("Save Patient")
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

        def save_patient():
            name = name_input.text().strip()
            email = email_input.text().strip()
            phone = phone_input.text().strip()
            password = password_input.text()
            confirm_password = confirm_input.text()
            age = age_input.text().strip()
            sex = sex_combo.currentText()

            if not name or not email:
                self.show_error("Validation Error", "Name and email are required.")
                return

            if not password:
                self.show_error("Validation Error", "Password is required.")
                return

            if password != confirm_password:
                self.show_error("Validation Error", "Passwords do not match.")
                return

            if "@" not in email or "." not in email:
                self.show_error("Validation Error", "Please enter a valid email address.")
                return

            if not age:
                self.show_error("Validation Error", "Age is required.")
                return

            if not age.isdigit() or int(age) <= 0 or int(age) > 120:
                self.show_error("Validation Error", "Please enter a valid age (1-120).")
                return

            if sex == "Select Sex/Gender":
                self.show_error("Validation Error", "Please select sex/gender.")
                return

            patient_data = {
                'name': name,
                'email': email,
                'phone': phone,
                'age': int(age),
                'sex': sex,
                'password': password
            }

            success, result = StaffModel.register_patient(patient_data)
            if success:
                StaffModel.log_activity(
                    self.staff_data.get('name', 'Unknown'),
                    'Staff',
                    'Patient Registration',
                    'User Management',
                    f"New patient registered: {name}"
                )
                self.show_message("Success", f"Patient added successfully!\n\nName: {name}", False)
                dialog.accept()
                self.handle_view_patients()
            else:
                self.show_error("Error", result)

        save_btn.clicked.connect(save_patient)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)

        layout.addLayout(button_layout)

        dialog.exec()

    def handle_book_service(self, service_name):
        """Handle book service request"""
        print(f"[CONTROLLER] Booking service: {service_name}")

        self.switch_dashboard_page(1)

    def handle_save_profile(self, user_data):
        """Handle save profile"""
        print(f"[CONTROLLER] Saving profile for user ID: {user_data.get('id')}")

        if not user_data.get('name') or not user_data.get('email'):
            self.show_error("Validation Error", "Please fill in all fields.")
            return

        age = user_data.get('age')
        if not isinstance(age, int) or age <= 0 or age > 120:
            self.show_error("Validation Error", "Please enter a valid age (1-120).")
            return

        try:
            success = StaffModel.update_staff_profile(user_data.get('id'), user_data)

            if success:
                print("✓ Profile updated successfully")

                if self.staff_data:
                    self.staff_data.update(user_data)

                if self.dashboard_view:
                    self.dashboard_view.setWindowTitle(
                        f"Staff Dashboard - Smile Hub ({user_data.get('name', 'Staff')})")

                StaffModel.log_activity(
                    user_data.get('name', 'Unknown'),
                    'Staff',
                    'Profile Update',
                    'User Management',
                    f"Profile updated for {user_data.get('name')}"
                )

                success_msg = f"""Profile updated successfully!

Name: {user_data.get('name')}
Email: {user_data.get('email')}
Age: {user_data.get('age')}
Sex: {user_data.get('sex')}"""

                self.show_message("Profile Updated", success_msg, False)
                self.switch_dashboard_page(0)
            else:
                self.show_error("Error", "Failed to update profile.")

        except Exception as e:
            print(f"✗ Error saving profile: {e}")
            self.show_error("Error", f"Failed to update: {str(e)}")

    def handle_logout(self):
        """Handle logout"""
        print("\n[CONTROLLER] Handling logout...")

        try:
            StaffModel.log_activity(
                self.staff_data.get('name', 'Unknown'),
                'Staff',
                'User Logout',
                'Authentication',
                f"Staff logged out: {self.staff_data.get('email', 'Unknown')}"
            )
        except:
            pass

        if self.current_view:
            try:
                self.current_view.close()
            except:
                pass

        self.current_view = None
        self.dashboard_view = None
        self.staff_data = None

        self.back_to_main()
        print("✓ Logout completed")

    def back_to_main(self):
        """Go back to main window"""
        print("\n[CONTROLLER] Going back to main window...")

        if self.current_view:
            try:
                self.current_view.close()
            except:
                pass

        self.current_view = None

        if self.main_window:
            try:
                if hasattr(self.main_window, 'center_window'):
                    self.main_window.center_window()
                if hasattr(self.main_window, 'show'):
                    self.main_window.show()
                print("✓ Main window restored")
            except Exception as e:
                print(f"✗ Error showing main window: {e}")

    def show_error(self, title, message):
        """Show error message"""
        print(f"[ERROR] {title}: {message}")

        if self.current_view and hasattr(self.current_view, 'show_message'):
            self.current_view.show_message(title, message, True)
        else:
            QMessageBox.critical(None, title, message)

    def show_message(self, title, message, is_error=False):
        """Show message"""
        if self.current_view and hasattr(self.current_view, 'show_message'):
            self.current_view.show_message(title, message, is_error)
        else:
            if is_error:
                QMessageBox.critical(None, title, message)
            else:
                QMessageBox.information(None, title, message)