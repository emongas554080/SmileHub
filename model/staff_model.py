# model/staff_model.py
import os
from datetime import datetime
import re

# Import database connection
try:
    from database import DatabaseConnection
except ImportError:
    DatabaseConnection = None


class FileManager:
    """Fallback file-based manager if database fails"""

    @staticmethod
    def read_file(filename):
        try:
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    return f.readlines()
            return []
        except Exception as e:
            print(f"Error reading file {filename}: {e}")
            return []

    @staticmethod
    def write_file(filename, data):
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for line in data:
                    f.write(line + '\n' if not line.endswith('\n') else line)
            return True
        except Exception as e:
            print(f"Error writing file {filename}: {e}")
            return False

    @staticmethod
    def append_file(filename, line):
        try:
            with open(filename, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
            return True
        except Exception as e:
            print(f"Error appending to file {filename}: {e}")
            return False


class StaffModel:
    USERS_FILE = "users.txt"
    APPOINTMENTS_FILE = "appointments.txt"
    SERVICES_FILE = "services.txt"
    ACTIVITY_LOGS_FILE = "activity_logs.txt"

    @staticmethod
    def check_database_connection():
        if DatabaseConnection is None:
            return False
        try:
            return DatabaseConnection.is_connected()
        except:
            return False

    # ==================== USER OPERATIONS ====================
    @staticmethod
    def load_user_data():
        users = []
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                query = "SELECT id, name, email, phone, age, sex, password, role, created_at FROM users ORDER BY role, name"
                users = DatabaseConnection.execute_query(query, fetch_all=True)
                if users is None:
                    users = []
            except Exception as e:
                print(f"Database error loading users: {e}")

        if not users:
            users = StaffModel._load_users_from_file()

        return users if users else []

    @staticmethod
    def _load_users_from_file():
        users = []
        try:
            if not os.path.exists(StaffModel.USERS_FILE):
                default_users = StaffModel._get_default_users()
                StaffModel._write_users_to_file(default_users)
                return default_users

            lines = FileManager.read_file(StaffModel.USERS_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 9:
                        try:
                            age_val = parts[4]
                            age = int(age_val) if age_val.isdigit() else 'N/A'
                        except:
                            age = 'N/A'

                        user = {
                            'id': int(parts[0]) if parts[0].isdigit() else 0,
                            'name': parts[1],
                            'email': parts[2],
                            'phone': parts[3],
                            'age': age,
                            'sex': parts[5],
                            'password': parts[6],
                            'role': parts[7],
                            'created_at': parts[8] if len(parts) > 8 else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        users.append(user)
        except Exception as e:
            print(f"Error loading users from file: {e}")
        return users

    @staticmethod
    def _get_default_users():
        return [
            {'id': 100, 'name': 'Michael Jordan', 'email': 'jordan@gmail.com', 'phone': 'N/A', 'age': 'N/A',
             'sex': 'N/A', 'password': '36999', 'role': 'Admin',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {'id': 101, 'name': 'Denver', 'email': 'denver@smilehub.com', 'phone': '09123456789', 'age': 25,
             'sex': 'Male', 'password': 'denver123', 'role': 'Staff',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {'id': 102, 'name': 'Princess', 'email': 'princess@gmail.com', 'phone': '+63 912 345 6789', 'age': 19,
             'sex': 'Female', 'password': 'princess123', 'role': 'Staff',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {'id': 103, 'name': 'John Doe', 'email': 'john@example.com', 'phone': '+63 912 345 6789', 'age': 35,
             'sex': 'Male', 'password': 'john123', 'role': 'Staff',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        ]

    @staticmethod
    def _write_users_to_file(users):
        try:
            lines = []
            for user in users:
                line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
                line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
                line += f"{user.get('role', 'Staff')}|{user.get('created_at', '')}"
                lines.append(line)
            FileManager.write_file(StaffModel.USERS_FILE, lines)
        except Exception as e:
            print(f"Error writing users to file: {e}")

    @staticmethod
    def authenticate_staff(email, password):
        try:
            db_connected = StaffModel.check_database_connection()
            if db_connected:
                try:
                    query = "SELECT id, name, email, phone, age, sex, password, role, created_at FROM users WHERE email = %s AND password = %s LIMIT 1"
                    user = DatabaseConnection.execute_query(query, (email, password), fetch_one=True)
                    if user:
                        role = user.get('role', '')
                        if role == 'Staff' or role == 'Patient' or role == '':
                            if role == '':
                                user['role'] = 'Staff'
                            return True, user
                        else:
                            return False, f"Access denied. Role '{role}' not authorized."
                    else:
                        return False, "Invalid email or password"
                except Exception as e:
                    print(f"Database login error: {e}")

            users = StaffModel._load_users_from_file()
            for user in users:
                user_role = user.get('role', '')
                if (user_role == 'Staff' or user_role == 'Patient') and user.get('email') == email and user.get('password') == password:
                    return True, user
            return False, "Invalid email or password"
        except Exception as e:
            print(f"Error in authenticate_staff: {e}")
            return False, "Login error occurred"

    @staticmethod
    def update_staff_profile(user_id, user_data):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                query = "UPDATE users SET name = %s, email = %s, phone = %s, age = %s, sex = %s WHERE id = %s"
                result = DatabaseConnection.execute_query(query, (user_data.get('name'), user_data.get('email'), user_data.get('phone'), user_data.get('age'), user_data.get('sex'), user_id), commit=True)
                success = result
            except Exception as e:
                print(f"Database error updating profile: {e}")

        if not success:
            users = StaffModel._load_users_from_file()
            for user in users:
                if user.get('id') == user_id:
                    user['name'] = user_data.get('name')
                    user['email'] = user_data.get('email')
                    user['phone'] = user_data.get('phone')
                    user['age'] = user_data.get('age')
                    user['sex'] = user_data.get('sex')
                    break
            StaffModel._write_users_to_file(users)
            success = True
        return success

    # ==================== APPOINTMENT OPERATIONS ====================
    @staticmethod
    def load_appointments():
        appointments = []
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                query = """
                SELECT a.id, a.patient_name as patient, a.patient_email as email, 
                       DATE(a.appointment_date) as date, DATE_FORMAT(a.appointment_time, '%%h:%%i %%p') as time,
                       d.name as dentist, s.name as service, CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                       a.status, a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                ORDER BY a.appointment_date DESC, a.appointment_time DESC
                """
                results = DatabaseConnection.execute_query(query, fetch_all=True)
                if results:
                    for result in results:
                        appointments.append({
                            'id': result.get('id', 0),
                            'patient': result.get('patient', ''),
                            'email': result.get('email', ''),
                            'date': str(result.get('date', '')),
                            'time': result.get('time', ''),
                            'dentist': result.get('dentist', ''),
                            'service': result.get('service', ''),
                            'cost': result.get('cost', ''),
                            'status': result.get('status', 'Pending'),
                            'created_at': str(result.get('created_at', '')) if result.get('created_at') else ''
                        })
            except Exception as e:
                print(f"Database error loading appointments: {e}")

        if not appointments:
            appointments = StaffModel._load_appointments_from_file()
        return appointments

    @staticmethod
    def _load_appointments_from_file():
        appointments = []
        try:
            if not os.path.exists(StaffModel.APPOINTMENTS_FILE):
                return appointments
            lines = FileManager.read_file(StaffModel.APPOINTMENTS_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 9:
                        try:
                            appointments.append({
                                'id': int(parts[0]) if parts[0].isdigit() else 0,
                                'patient': parts[1],
                                'email': parts[2],
                                'date': str(parts[3]),
                                'time': parts[4],
                                'dentist': parts[5],
                                'service': parts[6],
                                'cost': parts[7],
                                'status': parts[8],
                                'created_at': parts[9] if len(parts) > 9 else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                        except Exception as e:
                            print(f"Error parsing appointment: {e}")
        except Exception as e:
            print(f"Error loading appointments from file: {e}")
        return appointments

    @staticmethod
    def get_all_appointments():
        return StaffModel.load_appointments()

    @staticmethod
    def search_appointments(search_text):
        if not search_text:
            return StaffModel.get_all_appointments()
        appointments = StaffModel.get_all_appointments()
        search_lower = search_text.lower()
        return [a for a in appointments if (search_lower in a.get('patient', '').lower() or search_lower in a.get('service', '').lower() or search_lower in a.get('dentist', '').lower() or search_lower in a.get('status', '').lower())]

    @staticmethod
    def add_appointment(appointment_data):
        appointment_id = None
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                dentist_name = appointment_data.get('dentist', 'Dr. Emily White')
                dentist_query = "SELECT id FROM dentists WHERE name = %s"
                dentist = DatabaseConnection.execute_query(dentist_query, (dentist_name,), fetch_one=True)
                if not dentist:
                    DatabaseConnection.execute_query("INSERT INTO dentists (name) VALUES (%s)", (dentist_name,), commit=True)
                    dentist = DatabaseConnection.execute_query(dentist_query, (dentist_name,), fetch_one=True)
                dentist_id = dentist['id'] if dentist else 1

                service_name = appointment_data.get('service', 'Dental Filling')
                service_query = "SELECT id FROM services WHERE name = %s"
                service = DatabaseConnection.execute_query(service_query, (service_name,), fetch_one=True)
                if not service:
                    cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                    cost = float(cost_str) if cost_str else 0.0
                    DatabaseConnection.execute_query("INSERT INTO services (name, price) VALUES (%s, %s)", (service_name, cost), commit=True)
                    service = DatabaseConnection.execute_query(service_query, (service_name,), fetch_one=True)
                service_id = service['id'] if service else 1

                staff_email = appointment_data.get('email', '')
                staff_id = 1
                if staff_email:
                    staff = DatabaseConnection.execute_query("SELECT id FROM users WHERE email = %s", (staff_email,), fetch_one=True)
                    if staff:
                        staff_id = staff['id']

                cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                cost = float(cost_str) if cost_str else 0.0

                date_str = appointment_data.get('date', '')
                date_obj = datetime.now()
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                time_str = appointment_data.get('time', '')
                try:
                    if 'AM' in time_str.upper() or 'PM' in time_str.upper():
                        time_obj = datetime.strptime(time_str, "%I:%M %p")
                    else:
                        time_obj = datetime.strptime(time_str, "%H:%M")
                except:
                    time_obj = datetime.strptime("09:00 AM", "%I:%M %p")

                query = """
                INSERT INTO appointments (patient_id, patient_name, patient_email, appointment_date, appointment_time, 
                         dentist_id, service_id, cost, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                appointment_id = DatabaseConnection.execute_query(query, (staff_id, appointment_data.get('patient'), appointment_data.get('email'), date_obj.date(), time_obj.time(), dentist_id, service_id, cost, appointment_data.get('status', 'Pending')), commit=True, return_last_id=True)
            except Exception as e:
                print(f"Database error creating appointment: {e}")

        try:
            if not appointment_id:
                appointments = StaffModel._load_appointments_from_file()
                appointment_id = 100
                if appointments:
                    max_id = max((a.get('id', 99) for a in appointments), default=99)
                    appointment_id = max_id + 1
                appointment_data['id'] = appointment_id
                appointment_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                appointment_data['date'] = str(appointment_data.get('date', ''))
                StaffModel._save_appointment_to_file(appointment_data)
        except Exception as e:
            print(f"Error in add_appointment: {e}")
        return appointment_id

    @staticmethod
    def _save_appointment_to_file(appointment_data):
        try:
            appointments = StaffModel._load_appointments_from_file()
            appointments = [a for a in appointments if a.get('id') != appointment_data.get('id')]
            appointments.append(appointment_data)
            lines = [f"{a.get('id', 0)}|{a.get('patient', '')}|{a.get('email', '')}|{a.get('date', '')}|{a.get('time', '')}|{a.get('dentist', '')}|{a.get('service', '')}|{a.get('cost', '')}|{a.get('status', 'Pending')}|{a.get('created_at', '')}" for a in appointments]
            FileManager.write_file(StaffModel.APPOINTMENTS_FILE, lines)
            return True
        except Exception as e:
            print(f"Error saving appointment: {e}")
            return False

    @staticmethod
    def update_appointment(appointment_id, appointment_data):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                date_str = appointment_data.get('date', '')
                date_obj = datetime.now()
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                cost = float(cost_str) if cost_str else 0.0

                query = "UPDATE appointments SET patient_name = %s, patient_email = %s, appointment_date = %s, appointment_time = %s, cost = %s, status = %s WHERE id = %s"
                result = DatabaseConnection.execute_query(query, (appointment_data.get('patient'), appointment_data.get('email'), date_obj.date(), appointment_data.get('time', '09:00'), cost, appointment_data.get('status', 'Pending'), appointment_id), commit=True)
                success = result
            except Exception as e:
                print(f"Database error updating appointment: {e}")

        if not success:
            appointments = StaffModel._load_appointments_from_file()
            for i, a in enumerate(appointments):
                if a.get('id') == appointment_id:
                    appointments[i] = {
                        'id': appointment_id,
                        'patient': appointment_data.get('patient', a.get('patient')),
                        'email': appointment_data.get('email', a.get('email')),
                        'date': appointment_data.get('date', a.get('date')),
                        'time': appointment_data.get('time', a.get('time')),
                        'dentist': appointment_data.get('dentist', a.get('dentist')),
                        'service': appointment_data.get('service', a.get('service')),
                        'cost': appointment_data.get('cost', a.get('cost')),
                        'status': appointment_data.get('status', a.get('status')),
                        'created_at': a.get('created_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    }
                    break
            lines = [f"{a.get('id', 0)}|{a.get('patient', '')}|{a.get('email', '')}|{a.get('date', '')}|{a.get('time', '')}|{a.get('dentist', '')}|{a.get('service', '')}|{a.get('cost', '')}|{a.get('status', 'Pending')}|{a.get('created_at', '')}" for a in appointments]
            success = FileManager.write_file(StaffModel.APPOINTMENTS_FILE, lines)
        return success

    @staticmethod
    def cancel_appointment(appointment_id):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                result = DatabaseConnection.execute_query("UPDATE appointments SET status = 'Cancelled' WHERE id = %s", (appointment_id,), commit=True)
                success = result
            except Exception as e:
                print(f"Database error cancelling appointment: {e}")

        if not success:
            appointments = StaffModel._load_appointments_from_file()
            for a in appointments:
                if a.get('id') == appointment_id:
                    a['status'] = 'Cancelled'
                    break
            lines = [f"{a.get('id', 0)}|{a.get('patient', '')}|{a.get('email', '')}|{a.get('date', '')}|{a.get('time', '')}|{a.get('dentist', '')}|{a.get('service', '')}|{a.get('cost', '')}|{a.get('status', 'Cancelled')}|{a.get('created_at', '')}" for a in appointments]
            success = FileManager.write_file(StaffModel.APPOINTMENTS_FILE, lines)
        return success

    @staticmethod
    def delete_appointment(appointment_id):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                result = DatabaseConnection.execute_query("DELETE FROM appointments WHERE id = %s", (appointment_id,), commit=True)
                success = result
            except Exception as e:
                print(f"Database error deleting appointment: {e}")

        if not success:
            appointments = StaffModel._load_appointments_from_file()
            original_count = len(appointments)
            appointments = [a for a in appointments if a.get('id') != appointment_id]
            if len(appointments) < original_count:
                lines = [f"{a.get('id', 0)}|{a.get('patient', '')}|{a.get('email', '')}|{a.get('date', '')}|{a.get('time', '')}|{a.get('dentist', '')}|{a.get('service', '')}|{a.get('cost', '')}|{a.get('status', 'Pending')}|{a.get('created_at', '')}" for a in appointments]
                success = FileManager.write_file(StaffModel.APPOINTMENTS_FILE, lines)
        return success

    # ==================== PATIENT OPERATIONS ====================
    @staticmethod
    def get_all_patients():
        users = StaffModel.load_user_data()
        return [u for u in users if u.get('role') == 'Patient']

    @staticmethod
    def search_patients(search_text):
        if not search_text:
            return StaffModel.get_all_patients()
        patients = StaffModel.get_all_patients()
        search_lower = search_text.lower()
        return [p for p in patients if (search_lower in p.get('name', '').lower() or search_lower in p.get('email', '').lower() or search_lower in p.get('phone', '').lower() or search_lower in str(p.get('age', '')).lower() or search_lower in p.get('sex', '').lower())]

    @staticmethod
    def get_patient_appointments(patient_email):
        appointments = StaffModel.get_all_appointments()
        return [a for a in appointments if a.get('email') == patient_email]

    @staticmethod
    def update_patient_profile(patient_id, patient_data):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                query = "UPDATE users SET name = %s, email = %s, phone = %s, age = %s, sex = %s WHERE id = %s AND role = 'Patient'"
                result = DatabaseConnection.execute_query(query, (patient_data.get('name'), patient_data.get('email'), patient_data.get('phone'), patient_data.get('age'), patient_data.get('sex'), patient_id), commit=True)
                success = result
            except Exception as e:
                print(f"Database error updating patient: {e}")

        if not success:
            users = StaffModel._load_users_from_file()
            for u in users:
                if u.get('id') == patient_id and u.get('role') == 'Patient':
                    u['name'] = patient_data.get('name')
                    u['email'] = patient_data.get('email')
                    u['phone'] = patient_data.get('phone')
                    u['age'] = patient_data.get('age')
                    u['sex'] = patient_data.get('sex')
                    break
            StaffModel._write_users_to_file(users)
            success = True
        return success

    @staticmethod
    def delete_patient(patient_id):
        success = False
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                patient = DatabaseConnection.execute_query("SELECT name, email FROM users WHERE id = %s AND role = 'Patient'", (patient_id,), fetch_one=True)
                if patient:
                    result = DatabaseConnection.execute_query("DELETE FROM users WHERE id = %s AND role = 'Patient'", (patient_id,), commit=True)
                    if result:
                        DatabaseConnection.execute_query("DELETE FROM appointments WHERE patient_id = %s", (patient_id,), commit=True)
                        success = True
            except Exception as e:
                print(f"Database error deleting patient: {e}")

        if not success:
            users = StaffModel._load_users_from_file()
            original_count = len(users)
            users = [u for u in users if not (u.get('id') == patient_id and u.get('role') == 'Patient')]
            if len(users) < original_count:
                StaffModel._write_users_to_file(users)
                appointments = StaffModel._load_appointments_from_file()
                appointments = [a for a in appointments if a.get('patient_id') != patient_id]
                lines = [f"{a.get('id', 0)}|{a.get('patient', '')}|{a.get('email', '')}|{a.get('date', '')}|{a.get('time', '')}|{a.get('dentist', '')}|{a.get('service', '')}|{a.get('cost', '')}|{a.get('status', 'Pending')}|{a.get('created_at', '')}" for a in appointments]
                FileManager.write_file(StaffModel.APPOINTMENTS_FILE, lines)
                success = True
        return success

    @staticmethod
    def register_patient(patient_data):
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                existing = DatabaseConnection.execute_query("SELECT id FROM users WHERE email = %s", (patient_data.get('email'),), fetch_one=True)
                if existing:
                    return False, "Email already registered"

                query = "INSERT INTO users (name, email, phone, age, sex, password, role) VALUES (%s, %s, %s, %s, %s, %s, 'Patient')"
                user_id = DatabaseConnection.execute_query(query, (patient_data.get('name'), patient_data.get('email'), patient_data.get('phone'), patient_data.get('age'), patient_data.get('sex'), patient_data.get('password')), commit=True, return_last_id=True)
                if user_id:
                    return True, user_id
                return False, "Failed to register user"
            except Exception as e:
                print(f"Database error registering patient: {e}")
                return False, f"Registration error: {str(e)}"

        users = StaffModel._load_users_from_file()
        for u in users:
            if u.get('email') == patient_data.get('email'):
                return False, "Email already registered"

        user_id = 200
        if users:
            max_id = max((u.get('id', 199) for u in users), default=199)
            user_id = max_id + 1

        patient_data['id'] = user_id
        patient_data['role'] = 'Patient'
        patient_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        users.append(patient_data)

        lines = [f"{u.get('id', 0)}|{u.get('name', '')}|{u.get('email', '')}|{u.get('phone', '')}|{u.get('age', 'N/A')}|{u.get('sex', '')}|{u.get('password', '')}|{u.get('role', 'Patient')}|{u.get('created_at', '')}" for u in users]
        if FileManager.write_file(StaffModel.USERS_FILE, lines):
            return True, user_id
        return False, "Failed to save user"

    # ==================== SERVICE OPERATIONS ====================
    @staticmethod
    def load_services():
        services = []
        db_connected = StaffModel.check_database_connection()

        if db_connected:
            try:
                query = "SELECT id, code, name, description, CONCAT('₱', FORMAT(price, 2)) as price FROM services ORDER BY name"
                services = DatabaseConnection.execute_query(query, fetch_all=True)
                if services is None:
                    services = []
            except Exception as e:
                print(f"Database error loading services: {e}")

        if not services:
            services = StaffModel._load_services_from_file()
        return services if services else []

    @staticmethod
    def _load_services_from_file():
        services = []
        try:
            if not os.path.exists(StaffModel.SERVICES_FILE):
                default_services = StaffModel._get_default_services()
                StaffModel._write_services_to_file(default_services)
                return default_services
            lines = FileManager.read_file(StaffModel.SERVICES_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 5:
                        services.append({'id': int(parts[0]) if parts[0].isdigit() else 0, 'code': parts[1], 'name': parts[2], 'description': parts[3], 'price': parts[4]})
        except Exception as e:
            print(f"Error loading services: {e}")
        if not services:
            services = StaffModel._get_default_services()
        return services

    @staticmethod
    def _get_default_services():
        return [
            {'id': 100, 'code': 'CM-OPH', 'name': 'Oral Prophylaxis', 'description': 'Cleaning & polishing', 'price': '₱1,200.00'},
            {'id': 101, 'code': 'CM-FILL', 'name': 'Dental Filling', 'description': 'Composite filling', 'price': '₱2,500.00'},
            {'id': 102, 'code': 'CM-EXT', 'name': 'Tooth Extraction', 'description': 'Simple extraction', 'price': '₱1,800.00'},
            {'id': 103, 'code': 'CM-RCT', 'name': 'Root Canal', 'description': 'Therapy for infected tooth', 'price': '₱4,500.00'},
            {'id': 104, 'code': 'CM-WHT', 'name': 'Teeth Whitening', 'description': 'In-office bleaching', 'price': '₱3,500.00'},
            {'id': 105, 'code': 'CM-MIP', 'name': 'Dental Implant', 'description': 'Implant placement', 'price': '₱20,000.00'},
            {'id': 106, 'code': 'CM-BRAC', 'name': 'Orthodontic Braces', 'description': 'Braces installation', 'price': '₱25,000.00'},
            {'id': 107, 'code': 'CM-RTN', 'name': 'Retainer Adjustment', 'description': 'Adjustment', 'price': '₱2,000.00'},
            {'id': 108, 'code': 'CM-WIS', 'name': 'Wisdom Tooth Removal', 'description': 'Surgical extraction', 'price': '₱6,500.00'},
            {'id': 109, 'code': 'CM-GUM', 'name': 'Gum Treatment', 'description': 'Scaling & root planing', 'price': '₱3,200.00'},
            {'id': 110, 'code': 'CM-XRAY', 'name': 'Dental X-Ray', 'description': 'Panoramic imaging', 'price': '₱800.00'},
            {'id': 111, 'code': 'CM-PED', 'name': 'Pediatric Check-Up', 'description': 'Child dental exam', 'price': '₱1,000.00'},
            {'id': 112, 'code': 'CM-DEN', 'name': 'Dentures', 'description': 'Removable dentures', 'price': '₱12,000.00'},
            {'id': 113, 'code': 'CM-EJAR', 'name': 'Emergency Visit', 'description': 'Urgent care', 'price': '₱800.00'},
            {'id': 114, 'code': 'CM-VEN', 'name': 'Veneers', 'description': 'Porcelain veneer', 'price': '₱8,000.00'}
        ]

    @staticmethod
    def _write_services_to_file(services):
        try:
            lines = [f"{s.get('id', 0)}|{s.get('code', '')}|{s.get('name', '')}|{s.get('description', '')}|{s.get('price', '')}" for s in services]
            FileManager.write_file(StaffModel.SERVICES_FILE, lines)
        except Exception as e:
            print(f"Error writing services: {e}")

    @staticmethod
    def get_service_cost(service_name):
        services = StaffModel.load_services()
        for s in services:
            if s.get('name') == service_name:
                return s.get('price', '₱0.00')
        return '₱0.00'

    # ==================== STATISTICS ====================
    @staticmethod
    def get_total_appointments():
        return len(StaffModel.get_all_appointments())

    @staticmethod
    def get_total_patients():
        return len(StaffModel.get_all_patients())

    @staticmethod
    def get_total_revenue():
        appointments = StaffModel.get_all_appointments()
        total = 0.0
        completed_count = 0
        for a in appointments:
            if a.get('status') == 'Completed':
                completed_count += 1
                cost_str = a.get('cost', '0').replace('₱', '').replace(',', '').strip()
                try:
                    total += float(cost_str)
                except:
                    pass
        return total, completed_count

    # ==================== ACTIVITY LOG ====================
    @staticmethod
    def log_activity(user_name, user_role, action, category, details=""):
        try:
            db_connected = StaffModel.check_database_connection()
            if db_connected:
                try:
                    user_id = None
                    if user_name and user_name not in ['Admin', 'Unknown']:
                        user = DatabaseConnection.execute_query("SELECT id FROM users WHERE name = %s LIMIT 1", (user_name,), fetch_one=True)
                        if user:
                            user_id = user['id']
                    query = "INSERT INTO activity_logs (user_id, user_name, user_role, action, category, details) VALUES (%s, %s, %s, %s, %s, %s)"
                    result = DatabaseConnection.execute_query(query, (user_id, user_name, user_role, action, category, details), commit=True, return_last_id=True)
                    if result:
                        return True
                except Exception as e:
                    print(f"Database error logging activity: {e}")

            logs = []
            if os.path.exists(StaffModel.ACTIVITY_LOGS_FILE):
                lines = FileManager.read_file(StaffModel.ACTIVITY_LOGS_FILE)
                for line in lines:
                    if line.strip():
                        parts = line.strip().split('|')
                        if len(parts) >= 7:
                            logs.append({'id': int(parts[0]) if parts[0].isdigit() else 0, 'timestamp': parts[1], 'user_name': parts[2], 'user_role': parts[3], 'action': parts[4], 'category': parts[5], 'details': parts[6]})

            log_id = 100
            if logs:
                max_id = max(l.get('id', 99) for l in logs)
                log_id = max_id + 1

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"{log_id}|{timestamp}|{user_name}|{user_role}|{action}|{category}|{details}"
            return FileManager.append_file(StaffModel.ACTIVITY_LOGS_FILE, log_line)
        except Exception as e:
            print(f"Error logging activity: {e}")
            return False