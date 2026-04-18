import os
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import colors
from reportlab.lib.units import inch
import tempfile
import re

# Import database connection if available
try:
    from database import DatabaseConnection

    DATABASE_AVAILABLE = True
except ImportError:
    DATABASE_AVAILABLE = False
    DatabaseConnection = None


# ---------------------------------------------------------
# FILE-BASED FALLBACK (for backward compatibility)
# ---------------------------------------------------------
class FileManager:
    """Fallback file-based manager if database fails"""

    @staticmethod
    def read_file(filename):
        """Read data from text file"""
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
        """Write data to text file"""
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
        """Append a line to text file"""
        try:
            with open(filename, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
            return True
        except Exception as e:
            print(f"Error appending to file {filename}: {e}")
            return False


# ---------------------------------------------------------
# ACTIVITY LOG MANAGEMENT (MySQL with fallback)
# ---------------------------------------------------------
class ActivityLogManager:
    """Manages activity log data storage and retrieval"""

    ACTIVITY_FILE = "activity_logs.txt"

    @staticmethod
    def load_activity_logs():
        """Load activity logs from database or file"""
        logs = []

        # First check if database is available
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, created_at as timestamp, user_name, user_role, action, category, details
                FROM activity_logs 
                ORDER BY created_at DESC
                LIMIT 100
                """
                logs = DatabaseConnection.execute_query(query, fetch_all=True)
                if logs is None:
                    logs = []
            except Exception as e:
                print(f"Database error loading activity logs: {e}")
                # Fallback to file
                logs = ActivityLogManager._load_from_file()
        else:
            # Fallback to file
            logs = ActivityLogManager._load_from_file()

        return logs

    @staticmethod
    def _load_from_file():
        """Load from text file (fallback)"""
        logs = []
        try:
            if not os.path.exists(ActivityLogManager.ACTIVITY_FILE):
                # Create empty file if it doesn't exist
                with open(ActivityLogManager.ACTIVITY_FILE, 'w', encoding='utf-8') as f:
                    pass
                return logs

            lines = FileManager.read_file(ActivityLogManager.ACTIVITY_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 7:
                        try:
                            log_id = int(parts[0]) if parts[0].isdigit() else 0
                        except:
                            log_id = 0

                        log = {
                            'id': log_id,
                            'timestamp': parts[1] if len(parts) > 1 else "",
                            'user_name': parts[2] if len(parts) > 2 else "",
                            'user_role': parts[3] if len(parts) > 3 else "",
                            'action': parts[4] if len(parts) > 4 else "",
                            'category': parts[5] if len(parts) > 5 else "",
                            'details': parts[6] if len(parts) > 6 else ""
                        }
                        logs.append(log)
        except Exception as e:
            print(f"Error loading activity logs from file: {e}")
        return logs

    @staticmethod
    def add_activity_log(user_name, user_role, action, category, details=""):
        """Add a new activity log entry"""
        success = False

        # First try database
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                # Get user_id if user exists
                user_id = None
                if user_name and user_name != 'Admin' and user_name != 'Unknown':
                    query = "SELECT id FROM users WHERE name = %s LIMIT 1"
                    user = DatabaseConnection.execute_query(query, (user_name,), fetch_one=True)
                    if user:
                        user_id = user['id']

                query = """
                INSERT INTO activity_logs (user_id, user_name, user_role, action, category, details)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                result = DatabaseConnection.execute_query(
                    query,
                    (user_id, user_name, user_role, action, category, details),
                    commit=True, return_last_id=True
                )
                if result:
                    success = True
            except Exception as e:
                print(f"Database error adding activity log: {e}")
                success = False

        # Always save to file for backup (even if database succeeded)
        try:
            logs = ActivityLogManager._load_from_file()
            log_id = 100
            if logs:
                max_id = max(log.get('id', 99) for log in logs)
                log_id = max_id + 1

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"{log_id}|{timestamp}|{user_name}|{user_role}|{action}|{category}|{details}"

            success = FileManager.append_file(ActivityLogManager.ACTIVITY_FILE, log_line)
        except Exception as e:
            print(f"Error adding activity log to file: {e}")
            success = False

        return success

    @staticmethod
    def get_filtered_logs(filters=None):
        """Get activity logs with optional filters"""
        # Try database first
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                where_clauses = []
                params = []

                if filters:
                    if filters.get('date_start'):
                        where_clauses.append("DATE(created_at) >= %s")
                        params.append(filters['date_start'])

                    if filters.get('date_end'):
                        where_clauses.append("DATE(created_at) <= %s")
                        params.append(filters['date_end'])

                    if filters.get('user_role') and filters['user_role'] != 'All':
                        where_clauses.append("user_role = %s")
                        params.append(filters['user_role'])

                    if filters.get('category') and filters['category'] != 'All':
                        where_clauses.append("category = %s")
                        params.append(filters['category'])

                    if filters.get('search_text'):
                        search_term = f"%{filters['search_text']}%"
                        where_clauses.append("(user_name LIKE %s OR action LIKE %s OR details LIKE %s)")
                        params.extend([search_term, search_term, search_term])

                where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

                query = f"""
                SELECT id, created_at as timestamp, user_name, user_role, action, category, details
                FROM activity_logs 
                {where_sql}
                ORDER BY created_at DESC
                LIMIT 100
                """

                logs = DatabaseConnection.execute_query(query, tuple(params) if params else None, fetch_all=True)
                if logs:
                    return logs
            except Exception as e:
                print(f"Database error getting filtered logs: {e}")
                # Fallback to file

        # Fallback: filter in memory from file
        logs = ActivityLogManager._load_from_file()
        if not filters or not logs:
            return logs

        filtered = []
        for log in logs:
            match = True

            if filters.get('date_start'):
                try:
                    log_date = datetime.strptime(log.get('timestamp', ''), "%Y-%m-%d %H:%M:%S").date()
                    filter_date = datetime.strptime(filters['date_start'], "%Y-%m-%d").date()
                    if log_date < filter_date:
                        match = False
                except:
                    match = False

            if filters.get('date_end'):
                try:
                    log_date = datetime.strptime(log.get('timestamp', ''), "%Y-%m-%d %H:%M:%S").date()
                    filter_date = datetime.strptime(filters['date_end'], "%Y-%m-%d").date()
                    if log_date > filter_date:
                        match = False
                except:
                    match = False

            if filters.get('user_role') and filters['user_role'] != 'All' and log.get('user_role') != filters[
                'user_role']:
                match = False

            if filters.get('category') and filters['category'] != 'All' and log.get('category') != filters['category']:
                match = False

            if filters.get('search_text'):
                search_lower = filters['search_text'].lower()
                log_user = log.get('user_name', '').lower()
                log_action = log.get('action', '').lower()
                log_details = log.get('details', '').lower()

                if (search_lower not in log_user and
                        search_lower not in log_action and
                        search_lower not in log_details):
                    match = False

            if match:
                filtered.append(log)

        return filtered


# ---------------------------------------------------------
# USER DATA MANAGEMENT (MySQL with fallback)
# ---------------------------------------------------------
class UserManager:
    """Manages user data storage and retrieval"""

    USERS_FILE = "users.txt"

    @staticmethod
    def load_users():
        """Load users from database or file"""
        users = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, name, email, phone, age, sex, password, role, created_at
                FROM users 
                ORDER BY role, name
                """
                users = DatabaseConnection.execute_query(query, fetch_all=True)
                if users is None:
                    users = []

                if not users:
                    # Try to create default users
                    UserManager._create_default_users_in_db()
                    users = DatabaseConnection.execute_query(query, fetch_all=True)
                    if users is None:
                        users = []

                # Sync to file for backup
                if users:
                    UserManager._sync_all_users_to_file(users)

            except Exception as e:
                print(f"Database error loading users: {e}")
                # Fallback to file

        # If database failed or returned no data, use file
        if not users:
            users = UserManager._load_from_file()

        return users if users else []

    @staticmethod
    def _sync_all_users_to_file(db_users):
        """Sync all database users to file for backup"""
        try:
            # Get current file users
            file_users = UserManager._load_from_file()
            file_users_dict = {str(u.get('email', '')): u for u in file_users}

            # Update file with database users
            for db_user in db_users:
                email = db_user.get('email', '')
                if email:
                    file_users_dict[email] = db_user

            # Convert back to list
            updated_users = list(file_users_dict.values())

            # Save to file
            lines = []
            for user in updated_users:
                line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
                line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
                line += f"{user.get('role', 'Patient')}|{user.get('created_at', '')}"
                lines.append(line)

            FileManager.write_file(UserManager.USERS_FILE, lines)

        except Exception as e:
            print(f"Error syncing users to file: {e}")

    @staticmethod
    def _load_from_file():
        """Load from text file (fallback)"""
        users = []
        try:
            if not os.path.exists(UserManager.USERS_FILE):
                # Create file with default users if it doesn't exist
                default_users = UserManager._get_default_users()
                UserManager._write_users_to_file(default_users)
                return default_users

            lines = FileManager.read_file(UserManager.USERS_FILE)
            if lines:
                for line in lines:
                    if line.strip():
                        parts = line.strip().split('|')
                        if len(parts) >= 9:
                            try:
                                age_val = parts[4]
                                if age_val == 'N/A' or not age_val:
                                    age = 'N/A'
                                else:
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
                                'created_at': parts[8] if len(parts) > 8 else datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S")
                            }
                            users.append(user)
                return users
        except Exception as e:
            print(f"Error loading users from file: {e}")

        # Return default users if file is empty
        return UserManager._get_default_users()

    @staticmethod
    def _write_users_to_file(users):
        """Write users to file"""
        try:
            lines = []
            for user in users:
                line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
                line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
                line += f"{user.get('role', 'Patient')}|{user.get('created_at', '')}"
                lines.append(line)

            FileManager.write_file(UserManager.USERS_FILE, lines)
        except Exception as e:
            print(f"Error writing users to file: {e}")

    @staticmethod
    def _get_default_users():
        """Get default users"""
        return [
            {'id': 100, 'name': 'Michael Jordan', 'email': 'jordan@gmail.com', 'phone': 'N/A', 'age': 'N/A',
             'sex': 'N/A', 'password': '36999', 'role': 'Admin',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {'id': 101, 'name': 'Princess', 'email': 'princess@gmail.com', 'phone': '+63 912 345 6789', 'age': 19,
             'sex': 'Female', 'password': 'princess123', 'role': 'Patient',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
            {'id': 102, 'name': 'John Doe', 'email': 'john@example.com', 'phone': '+63 912 345 6789', 'age': 35,
             'sex': 'Male', 'password': 'john123', 'role': 'Patient',
             'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        ]

    @staticmethod
    def _create_default_users_in_db():
        """Create default users in database"""
        try:
            default_users = UserManager._get_default_users()
            for user in default_users:
                query = """
                INSERT INTO users (id, name, email, phone, age, sex, password, role, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                name = VALUES(name),
                email = VALUES(email),
                phone = VALUES(phone),
                age = VALUES(age),
                sex = VALUES(sex),
                password = VALUES(password),
                role = VALUES(role)
                """
                DatabaseConnection.execute_query(query, (
                    user['id'], user['name'], user['email'], user['phone'],
                    user['age'], user['sex'], user['password'], user['role'], user['created_at']
                ), commit=True)
        except Exception as e:
            print(f"Error creating default users in DB: {e}")

    @staticmethod
    def register_user(user_data):
        """Register a new user (patient only)"""
        success = False
        message = ""
        user_id = None

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                # Check if email already exists in database
                query = "SELECT id FROM users WHERE email = %s"
                existing = DatabaseConnection.execute_query(query, (user_data.get('email'),), fetch_one=True)

                if existing:
                    return False, "Email already registered"

                # Insert new user into database
                query = """
                INSERT INTO users (name, email, phone, age, sex, password, role)
                VALUES (%s, %s, %s, %s, %s, %s, 'Patient')
                """
                user_id = DatabaseConnection.execute_query(
                    query,
                    (
                        user_data.get('name'),
                        user_data.get('email'),
                        user_data.get('phone'),
                        user_data.get('age'),
                        user_data.get('sex'),
                        user_data.get('password')
                    ),
                    commit=True, return_last_id=True
                )

                if user_id:
                    # ALSO SAVE TO FILE FOR BACKUP
                    UserManager._save_user_to_file(user_data, user_id)

                    # Log the activity
                    ActivityLogManager.add_activity_log(
                        user_data.get('name', 'Unknown'),
                        'Patient',
                        'User Registration',
                        'User Management',
                        f"New patient registered: {user_data.get('name', 'Unknown')}"
                    )
                    return True, user_id
                else:
                    return False, "Failed to register user in database"

            except Exception as e:
                print(f"Database error in register_user: {e}")
                # Fallback to file
                return UserManager._register_to_file(user_data)
        else:
            # Fallback to file
            return UserManager._register_to_file(user_data)

    @staticmethod
    def _save_user_to_file(user_data, user_id):
        """Save user to file for backup"""
        try:
            # Load existing users from file
            users = UserManager._load_from_file()

            # Check if user already exists in file
            user_exists = False
            for user in users:
                if user.get('email') == user_data.get('email'):
                    user_exists = True
                    # Update existing user
                    user['id'] = user_id
                    user['name'] = user_data.get('name')
                    user['phone'] = user_data.get('phone')
                    user['age'] = user_data.get('age')
                    user['sex'] = user_data.get('sex')
                    user['password'] = user_data.get('password')
                    user['role'] = 'Patient'
                    user['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    break

            # If not exists, add new user
            if not user_exists:
                new_user = {
                    'id': user_id,
                    'name': user_data.get('name'),
                    'email': user_data.get('email'),
                    'phone': user_data.get('phone'),
                    'age': user_data.get('age'),
                    'sex': user_data.get('sex'),
                    'password': user_data.get('password'),
                    'role': 'Patient',
                    'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                users.append(new_user)

            # Save to file
            UserManager._write_users_to_file(users)
            return True

        except Exception as e:
            print(f"Error saving user to file: {e}")
            return False

    @staticmethod
    def _register_to_file(user_data):
        """Register user to file (fallback)"""
        try:
            users = UserManager._load_from_file()

            # Check if email exists
            for user in users:
                if user.get('email') == user_data.get('email'):
                    return False, "Email already registered"

            # Generate ID
            user_id = 101
            if users:
                max_id = max(user.get('id', 100) for user in users)
                user_id = max_id + 1
                user_data['id'] = user_id
                user_data['role'] = 'Patient'
                user_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                users.append(user_data)

            # Save to file
            UserManager._write_users_to_file(users)

            # Log the activity
            ActivityLogManager.add_activity_log(
                user_data.get('name', 'Unknown'),
                'Patient',
                'User Registration',
                'User Management',
                f"New patient registered: {user_data.get('name', 'Unknown')}"
            )
            return True, user_id

        except Exception as e:
            print(f"Error in register_to_file: {e}")
            return False, "Failed to save user"

    @staticmethod
    def login_patient(email, password):
        """Login patient - checks only patients"""
        try:
            # Check database connection
            db_connected = False
            if DATABASE_AVAILABLE:
                try:
                    db_connected = DatabaseConnection.is_connected()
                except:
                    db_connected = False

            if db_connected:
                try:
                    query = """
                    SELECT id, name, email, phone, age, sex, password, role, created_at
                    FROM users 
                    WHERE email = %s AND password = %s AND role = 'Patient'
                    LIMIT 1
                    """
                    user = DatabaseConnection.execute_query(
                        query,
                        (email, password),
                        fetch_one=True
                    )

                    if user:
                        # Also sync to file for backup
                        UserManager._sync_user_to_file(user)
                        return True, user
                except Exception as e:
                    print(f"Database login error: {e}")
                    # Fall back to file

            # Fallback to file
            users = UserManager._load_from_file()
            for user in users:
                if user.get('role') == 'Patient' and user.get('email') == email and user.get('password') == password:
                    return True, user
            return False, "Invalid email or password"
        except Exception as e:
            print(f"Error in login_patient: {e}")
            return False, "Login error occurred"

    @staticmethod
    def _sync_user_to_file(db_user):
        """Sync a single database user to file for backup"""
        try:
            users = UserManager._load_from_file()

            # Check if user exists in file
            user_exists = False
            for i, user in enumerate(users):
                if user.get('email') == db_user.get('email'):
                    users[i] = db_user
                    user_exists = True
                    break

            # If not exists, add new user
            if not user_exists:
                users.append(db_user)

            # Save to file
            UserManager._write_users_to_file(users)

        except Exception as e:
            print(f"Error syncing user to file: {e}")

    @staticmethod
    def login_admin(email, password):
        """Login admin - checks only admin"""
        try:
            # Check database connection
            db_connected = False
            if DATABASE_AVAILABLE:
                try:
                    db_connected = DatabaseConnection.is_connected()
                except:
                    db_connected = False

            if db_connected:
                try:
                    query = """
                    SELECT id, name, email, phone, age, sex, password, role, created_at
                    FROM users 
                    WHERE email = %s AND password = %s AND role = 'Admin'
                    LIMIT 1
                    """
                    user = DatabaseConnection.execute_query(
                        query,
                        (email, password),
                        fetch_one=True
                    )

                    if user:
                        # Also sync to file for backup
                        UserManager._sync_user_to_file(user)
                        return True, user
                except Exception as e:
                    print(f"Database admin login error: {e}")
                    # Fall back to file

            # Fallback to file
            users = UserManager._load_from_file()
            for user in users:
                if user.get('role') == 'Admin' and user.get('email') == email and user.get('password') == password:
                    return True, user
            return False, "Invalid admin credentials"
        except Exception as e:
            print(f"Error in login_admin: {e}")
            return False, "Login error occurred"

    @staticmethod
    def get_all_patients():
        """Get all patients"""
        patients = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, name, email, phone, age, sex, password, role, created_at
                FROM users 
                WHERE role = 'Patient'
                ORDER BY name
                """
                patients = DatabaseConnection.execute_query(query, fetch_all=True)
                if patients is None:
                    patients = []
            except Exception as e:
                print(f"Database error getting patients: {e}")

        # If database failed, use file
        if not patients:
            # Fallback to file
            users = UserManager._load_from_file()
            patients = [user for user in users if user.get('role') == 'Patient']

        return patients

    @staticmethod
    def update_user_profile(user_id, user_data):
        """Update user profile"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                UPDATE users 
                SET name = %s, email = %s, phone = %s, age = %s, sex = %s
                WHERE id = %s
                """
                result = DatabaseConnection.execute_query(
                    query,
                    (
                        user_data.get('name'),
                        user_data.get('email'),
                        user_data.get('phone'),
                        user_data.get('age'),
                        user_data.get('sex'),
                        user_id
                    ),
                    commit=True
                )
                success = result

                # Also update file
                if success:
                    # Get updated user data
                    query = "SELECT * FROM users WHERE id = %s"
                    updated_user = DatabaseConnection.execute_query(query, (user_id,), fetch_one=True)
                    if updated_user:
                        UserManager._sync_user_to_file(updated_user)

            except Exception as e:
                print(f"Database error updating profile: {e}")
                success = False

        # Also update file
        if not success:
            success = UserManager._update_user_in_file(user_id, user_data)

        return success

    @staticmethod
    def _update_user_in_file(user_id, user_data):
        """Update user in file (fallback)"""
        try:
            users = UserManager._load_from_file()
            for user in users:
                if user.get('id') == user_id:
                    user['name'] = user_data.get('name')
                    user['email'] = user_data.get('email')
                    user['phone'] = user_data.get('phone')
                    user['age'] = user_data.get('age')
                    user['sex'] = user_data.get('sex')
                    break

            # Save to file
            UserManager._write_users_to_file(users)
            return True
        except Exception as e:
            print(f"Error updating user in file: {e}")
            return False


# ---------------------------------------------------------
# APPOINTMENT DATA MANAGEMENT (MySQL with fallback)
# ---------------------------------------------------------
class AppointmentManager:
    """Manages appointment data storage and retrieval"""

    DATA_FILE = "appointments.txt"

    @staticmethod
    def load_appointments():
        """Load appointments from database or file"""
        appointments = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT 
                    a.id, 
                    a.patient_name as patient,
                    a.patient_email as email,
                    DATE(a.appointment_date) as date,
                    DATE_FORMAT(a.appointment_time, '%h:%i %p') as time,
                    d.name as dentist,
                    s.name as service,
                    CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                    a.status,
                    a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                ORDER BY a.appointment_date DESC, a.appointment_time DESC
                LIMIT 100
                """
                results = DatabaseConnection.execute_query(query, fetch_all=True)
                if results is None:
                    results = []

                # Convert database results to proper format with string dates
                for result in results:
                    appointment = {
                        'id': result.get('id', 0),
                        'patient': result.get('patient', ''),
                        'email': result.get('email', ''),
                        'date': str(result.get('date', '')),  # Convert to string
                        'time': result.get('time', ''),
                        'dentist': result.get('dentist', ''),
                        'service': result.get('service', ''),
                        'cost': result.get('cost', ''),
                        'status': result.get('status', 'Pending'),  # CHANGED: Default to Pending
                        'created_at': str(result.get('created_at', '')) if result.get('created_at') else ''
                    }
                    appointments.append(appointment)

                # Sync to file for backup
                if appointments:
                    AppointmentManager._sync_all_appointments_to_file(appointments)

            except Exception as e:
                print(f"Database error loading appointments: {e}")
                # Fallback to file

        # If database failed or returned no data, use file
        if not appointments:
            appointments = AppointmentManager._load_from_file()

        return appointments

    @staticmethod
    def get_revenue_statistics():
        """Get revenue statistics for reports - FIXED to be consistent"""
        revenue_data = {
            'total_revenue': 0.0,  # Changed to float
            'completed_count': 0,
            'revenue_by_service': {}
        }

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                # Get total revenue and completed count from COMPLETED appointments only
                query = """
                SELECT 
                    COUNT(*) as completed_count,
                    COALESCE(SUM(cost), 0) as total_revenue
                FROM appointments 
                WHERE status = 'Completed'
                """
                result = DatabaseConnection.execute_query(query, fetch_one=True)

                if result:
                    revenue_data['completed_count'] = result.get('completed_count', 0) or 0
                    revenue_data['total_revenue'] = float(result.get('total_revenue', 0) or 0)

                # Get revenue by service from COMPLETED appointments only
                query = """
                SELECT 
                    s.name as service_name,
                    COUNT(a.id) as appointment_count,
                    COALESCE(SUM(a.cost), 0) as service_revenue
                FROM appointments a
                LEFT JOIN services s ON a.service_id = s.id
                WHERE a.status = 'Completed'
                GROUP BY s.name
                ORDER BY service_revenue DESC
                """
                service_results = DatabaseConnection.execute_query(query, fetch_all=True)

                if service_results:
                    for service in service_results:
                        service_name = service.get('service_name', 'Unknown')
                        service_revenue = float(service.get('service_revenue', 0) or 0)
                        appointment_count = service.get('appointment_count', 0)

                        revenue_data['revenue_by_service'][service_name] = {
                            'revenue': service_revenue,
                            'count': appointment_count
                        }

            except Exception as e:
                print(f"Database error getting revenue statistics: {e}")
                # Use fallback method
                appointments = AppointmentManager.load_appointments()
                revenue_data = AppointmentManager._calculate_revenue_from_appointments(appointments)

        else:
            # Fallback: calculate from appointments
            appointments = AppointmentManager.load_appointments()
            revenue_data = AppointmentManager._calculate_revenue_from_appointments(appointments)

        return revenue_data

    @staticmethod
    def _calculate_revenue_from_appointments(appointments):
        """Calculate revenue from appointment data (fallback) - FIXED to be consistent"""
        revenue_data = {
            'total_revenue': 0.0,  # Changed to float
            'completed_count': 0,
            'revenue_by_service': {}
        }

        for appointment in appointments:
            if appointment.get('status') == 'Completed':
                revenue_data['completed_count'] += 1

                # Get cost - FIXED parsing logic
                cost = appointment.get('cost', '0')
                try:
                    # Clean cost string more thoroughly
                    cost_str = str(cost)
                    # Remove all non-numeric characters except decimal point
                    cost_str = re.sub(r'[^\d.]', '', cost_str)
                    if cost_str:
                        revenue = float(cost_str)
                        revenue_data['total_revenue'] += revenue

                        # Add to service revenue
                        service_name = appointment.get('service', 'Unknown')
                        if service_name in revenue_data['revenue_by_service']:
                            revenue_data['revenue_by_service'][service_name]['revenue'] += revenue
                            revenue_data['revenue_by_service'][service_name]['count'] += 1
                        else:
                            revenue_data['revenue_by_service'][service_name] = {
                                'revenue': revenue,
                                'count': 1
                            }
                except ValueError as e:
                    print(f"Error parsing cost '{cost}': {e}")
                    pass

        return revenue_data

    @staticmethod
    def _sync_all_appointments_to_file(db_appointments):
        """Sync all database appointments to file for backup"""
        try:
            # Get current file appointments
            file_appointments = AppointmentManager._load_from_file()
            file_appointments_dict = {str(a.get('id', '')): a for a in file_appointments}

            # Update file with database appointments
            for db_appt in db_appointments:
                appt_id = str(db_appt.get('id', ''))
                if appt_id:
                    file_appointments_dict[appt_id] = db_appt

            # Convert back to list
            updated_appointments = list(file_appointments_dict.values())

            # Save to file
            lines = []
            for appt in updated_appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', 'Pending')}|{appt.get('created_at', '')}"  # CHANGED
                lines.append(line)

            FileManager.write_file(AppointmentManager.DATA_FILE, lines)

        except Exception as e:
            print(f"Error syncing appointments to file: {e}")

    @staticmethod
    def _load_from_file():
        """Load from text file (fallback)"""
        appointments = []
        try:
            if not os.path.exists(AppointmentManager.DATA_FILE):
                # Create empty file if it doesn't exist
                with open(AppointmentManager.DATA_FILE, 'w', encoding='utf-8') as f:
                    pass
                return appointments

            lines = FileManager.read_file(AppointmentManager.DATA_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 9:
                        try:
                            appointment = {
                                'id': int(parts[0]) if parts[0].isdigit() else 0,
                                'patient': parts[1],
                                'email': parts[2],
                                'date': str(parts[3]),  # Ensure date is string
                                'time': parts[4],
                                'dentist': parts[5],
                                'service': parts[6],
                                'cost': parts[7],
                                'status': parts[8],
                                'created_at': parts[9] if len(parts) > 9 else datetime.now().strftime(
                                    "%Y-%m-%d %H:%M:%S")
                            }
                            appointments.append(appointment)
                        except Exception as e:
                            print(f"Error parsing appointment line: {line}, Error: {e}")
                            continue
        except Exception as e:
            print(f"Error loading appointments from file: {e}")
        return appointments

    @staticmethod
    def add_appointment(appointment_data):
        """Add new appointment - DEFAULT STATUS IS PENDING"""
        appointment_id = None

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                # Get or create dentist
                dentist_name = appointment_data.get('dentist', 'Dr. Emily White')
                dentist_query = "SELECT id FROM dentists WHERE name = %s"
                dentist = DatabaseConnection.execute_query(dentist_query, (dentist_name,), fetch_one=True)

                if not dentist:
                    # Insert dentist if not exists
                    dentist_insert = "INSERT INTO dentists (name) VALUES (%s)"
                    DatabaseConnection.execute_query(dentist_insert, (dentist_name,), commit=True)
                    dentist = DatabaseConnection.execute_query(dentist_query, (dentist_name,), fetch_one=True)

                dentist_id = dentist['id'] if dentist else 1

                # Get or create service
                service_name = appointment_data.get('service', 'Dental Filling')
                service_query = "SELECT id FROM services WHERE name = %s"
                service = DatabaseConnection.execute_query(service_query, (service_name,), fetch_one=True)

                if not service:
                    # Insert service if not exists
                    service_insert = "INSERT INTO services (name, price) VALUES (%s, %s)"
                    cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                    try:
                        cost = float(cost_str)
                    except:
                        cost = 0.0
                    DatabaseConnection.execute_query(service_insert, (service_name, cost), commit=True)
                    service = DatabaseConnection.execute_query(service_query, (service_name,), fetch_one=True)

                service_id = service['id'] if service else 1

                # Get patient ID if exists
                patient_email = appointment_data.get('email', '')
                patient_id = 1  # Default to first patient
                if patient_email:
                    patient_query = "SELECT id FROM users WHERE email = %s"
                    patient = DatabaseConnection.execute_query(patient_query, (patient_email,), fetch_one=True)
                    if patient:
                        patient_id = patient['id']

                # Parse cost
                cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                try:
                    cost = float(cost_str)
                except:
                    cost = 0.0

                # Parse date
                date_str = appointment_data.get('date', '')
                date_obj = datetime.now()
                try:
                    # Try YYYY-MM-DD format
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        # Try MM/DD/YYYY format
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                # Parse time
                time_str = appointment_data.get('time', '')
                try:
                    # Try HH:MM AM/PM format
                    if 'AM' in time_str.upper() or 'PM' in time_str.upper():
                        time_obj = datetime.strptime(time_str, "%I:%M %p")
                    else:
                        # Try 24-hour format
                        time_obj = datetime.strptime(time_str, "%H:%M")
                except:
                    # Default to 9:00 AM
                    time_obj = datetime.strptime("09:00 AM", "%I:%M %p")

                query = """
                INSERT INTO appointments 
                (patient_id, patient_name, patient_email, appointment_date, appointment_time, 
                 dentist_id, service_id, cost, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Pending')  -- CHANGED: Default status is Pending
                """
                appointment_id = DatabaseConnection.execute_query(
                    query,
                    (
                        patient_id,
                        appointment_data.get('patient'),
                        appointment_data.get('email'),
                        date_obj.date(),
                        time_obj.time(),
                        dentist_id,
                        service_id,
                        cost
                    ),
                    commit=True, return_last_id=True
                )

            except Exception as e:
                print(f"Database error adding appointment: {e}")
                # Fallback to file

        # Also save to file for backup (or if database failed)
        try:
            if appointment_id:
                appointment_data['id'] = appointment_id
            else:
                # Generate ID for file
                appointments = AppointmentManager._load_from_file()
                appointment_id = 100
                if appointments:
                    max_id = max((appt.get('id', 99) for appt in appointments), default=99)
                    appointment_id = max_id + 1
                appointment_data['id'] = appointment_id

            appointment_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # CHANGED: Default status is now 'Pending' instead of 'Confirmed'
            appointment_data['status'] = 'Pending'

            # Ensure date is string
            appointment_data['date'] = str(appointment_data.get('date', ''))

            # Save to file
            AppointmentManager._save_appointment_to_file(appointment_data)

            # Log the activity
            ActivityLogManager.add_activity_log(
                appointment_data.get('patient', 'Unknown'),
                'Patient',
                'Appointment Booking',
                'Appointments',
                f"New appointment booked: {appointment_data.get('service', 'Unknown')} on {appointment_data.get('date', 'Unknown')} (Status: Pending)"
            )

            return appointment_id
        except Exception as e:
            print(f"Error in add_appointment file backup: {e}")
            return None

    @staticmethod
    def _save_appointment_to_file(appointment_data):
        """Save appointment to file for backup"""
        try:
            appointments = AppointmentManager._load_from_file()

            # Check if appointment already exists
            appt_exists = False
            for i, appt in enumerate(appointments):
                if appt.get('id') == appointment_data.get('id'):
                    appointments[i] = appointment_data
                    appt_exists = True
                    break

            # If not exists, add new appointment
            if not appt_exists:
                appointments.append(appointment_data)

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', 'Pending')}|{appt.get('created_at', '')}"  # CHANGED
                lines.append(line)

            FileManager.write_file(AppointmentManager.DATA_FILE, lines)
            return True

        except Exception as e:
            print(f"Error saving appointment to file: {e}")
            return False

    @staticmethod
    def confirm_appointment(appointment_id):
        """Confirm an appointment by ID (Admin action)"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = "SELECT patient_name, service FROM appointments WHERE id = %s"
                appointment = DatabaseConnection.execute_query(query, (appointment_id,), fetch_one=True)

                if appointment:
                    query = "UPDATE appointments SET status = 'Confirmed' WHERE id = %s"
                    result = DatabaseConnection.execute_query(query, (appointment_id,), commit=True)
                    success = result

                    if success:
                        # Log the activity
                        ActivityLogManager.add_activity_log(
                            'Admin',
                            'Admin',
                            'Appointment Confirmation',
                            'Appointments',
                            f"Appointment confirmed: {appointment.get('service', 'Unknown')} (ID: {appointment_id})"
                        )
            except Exception as e:
                print(f"Database error confirming appointment: {e}")

        # Also update file (or if database failed)
        try:
            appointments = AppointmentManager._load_from_file()
            for appt in appointments:
                if appt.get('id') == appointment_id:
                    appt['status'] = 'Confirmed'
                    break

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', '')}|{appt.get('created_at', '')}"
                lines.append(line)

            if FileManager.write_file(AppointmentManager.DATA_FILE, lines):
                # Log the activity
                ActivityLogManager.add_activity_log(
                    'Admin',
                    'Admin',
                    'Appointment Confirmation',
                    'Appointments',
                    f"Appointment confirmed (ID: {appointment_id})"
                )
                return True
            return False
        except Exception as e:
            print(f"Error confirming appointment in file: {e}")
            return False

    @staticmethod
    def cancel_appointment(appointment_id):
        """Cancel an appointment by ID"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = "SELECT patient_name, service FROM appointments WHERE id = %s"
                appointment = DatabaseConnection.execute_query(query, (appointment_id,), fetch_one=True)

                if appointment:
                    query = "UPDATE appointments SET status = 'Cancelled' WHERE id = %s"
                    result = DatabaseConnection.execute_query(query, (appointment_id,), commit=True)
                    success = result

                    if success:
                        # Log the activity
                        ActivityLogManager.add_activity_log(
                            appointment.get('patient_name', 'Unknown'),
                            'Patient',
                            'Appointment Cancellation',
                            'Appointments',
                            f"Appointment cancelled: {appointment.get('service', 'Unknown')} (ID: {appointment_id})"
                        )
            except Exception as e:
                print(f"Database error cancelling appointment: {e}")

        # Also update file (or if database failed)
        try:
            appointments = AppointmentManager._load_from_file()
            for appt in appointments:
                if appt.get('id') == appointment_id:
                    appt['status'] = 'Cancelled'
                    break

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', '')}|{appt.get('created_at', '')}"
                lines.append(line)

            if FileManager.write_file(AppointmentManager.DATA_FILE, lines):
                # Log the activity
                ActivityLogManager.add_activity_log(
                    'Patient',
                    'Patient',
                    'Appointment Cancellation',
                    'Appointments',
                    f"Appointment cancelled (ID: {appointment_id})"
                )
                return True
            return False
        except Exception as e:
            print(f"Error cancelling appointment in file: {e}")
            return False

    @staticmethod
    def get_appointments_by_patient(patient_email):
        """Get appointments for a specific patient"""
        appointments = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT 
                    a.id, 
                    a.patient_name as patient,
                    a.patient_email as email,
                    DATE(a.appointment_date) as date,
                    DATE_FORMAT(a.appointment_time, '%h:%i %p') as time,
                    d.name as dentist,
                    s.name as service,
                    CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                    a.status,
                    a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                WHERE a.patient_email = %s
                ORDER BY a.appointment_date DESC, a.appointment_time DESC
                """
                results = DatabaseConnection.execute_query(query, (patient_email,), fetch_all=True)
                if results is None:
                    results = []

                # Convert database results to proper format with string dates
                for result in results:
                    appointment = {
                        'id': result.get('id', 0),
                        'patient': result.get('patient', ''),
                        'email': result.get('email', ''),
                        'date': str(result.get('date', '')),  # Convert to string
                        'time': result.get('time', ''),
                        'dentist': result.get('dentist', ''),
                        'service': result.get('service', ''),
                        'cost': result.get('cost', ''),
                        'status': result.get('status', 'Pending'),  # CHANGED
                        'created_at': str(result.get('created_at', '')) if result.get('created_at') else ''
                    }
                    appointments.append(appointment)

            except Exception as e:
                print(f"Database error getting patient appointments: {e}")

        # If database failed, use file
        if not appointments:
            # Fallback: filter from file
            appointments = AppointmentManager._load_from_file()
            appointments = [appt for appt in appointments if appt.get('email') == patient_email]

        return appointments

    @staticmethod
    def get_monthly_appointments():
        """Get monthly appointment counts for trends"""
        monthly_data = {}

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT 
                    DATE_FORMAT(appointment_date, '%Y-%m') as month,
                    COUNT(*) as appointment_count
                FROM appointments 
                WHERE appointment_date >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)
                GROUP BY DATE_FORMAT(appointment_date, '%Y-%m')
                ORDER BY month
                """
                results = DatabaseConnection.execute_query(query, fetch_all=True)

                if results:
                    for result in results:
                        month = result.get('month', '')
                        count = result.get('appointment_count', 0)
                        if month:
                            monthly_data[month] = count

            except Exception as e:
                print(f"Database error getting monthly appointments: {e}")

        return monthly_data

    @staticmethod
    def get_appointment_by_id(appointment_id):
        """Get appointment by ID"""
        appointment = None

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT 
                    a.id, 
                    a.patient_name as patient,
                    a.patient_email as email,
                    DATE(a.appointment_date) as date,
                    DATE_FORMAT(a.appointment_time, '%h:%i %p') as time,
                    d.name as dentist,
                    s.name as service,
                    CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                    a.status,
                    a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                WHERE a.id = %s
                """
                result = DatabaseConnection.execute_query(query, (appointment_id,), fetch_one=True)

                if result:
                    appointment = {
                        'id': result.get('id', 0),
                        'patient': result.get('patient', ''),
                        'email': result.get('email', ''),
                        'date': str(result.get('date', '')),
                        'time': result.get('time', ''),
                        'dentist': result.get('dentist', ''),
                        'service': result.get('service', ''),
                        'cost': result.get('cost', ''),
                        'status': result.get('status', 'Pending'),  # CHANGED
                        'created_at': str(result.get('created_at', '')) if result.get('created_at') else ''
                    }
            except Exception as e:
                print(f"Database error getting appointment by ID: {e}")

        # If database failed, use file
        if not appointment:
            # Fallback: search in file
            appointments = AppointmentManager._load_from_file()
            for appt in appointments:
                if appt.get('id') == appointment_id:
                    appointment = appt
                    break

        return appointment

    @staticmethod
    def update_appointment(appointment_id, appointment_data):
        """Update an existing appointment"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                # Parse date
                date_str = appointment_data.get('date', '')
                date_obj = datetime.now()
                try:
                    # Try YYYY-MM-DD format
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        # Try MM/DD/YYYY format
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                # Parse time
                time_str = appointment_data.get('time', '')
                try:
                    # Try HH:MM AM/PM format
                    if 'AM' in time_str.upper() or 'PM' in time_str.upper():
                        time_obj = datetime.strptime(time_str, "%I:%M %p")
                    else:
                        # Try 24-hour format
                        time_obj = datetime.strptime(time_str, "%H:%M")
                except:
                    # Default to 9:00 AM
                    time_obj = datetime.strptime("09:00 AM", "%I:%M %p")

                # Parse cost
                cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                try:
                    cost = float(cost_str)
                except:
                    cost = 0.0

                query = """
                UPDATE appointments 
                SET patient_name = %s, 
                    patient_email = %s, 
                    appointment_date = %s, 
                    appointment_time = %s, 
                    cost = %s, 
                    status = %s
                WHERE id = %s
                """
                result = DatabaseConnection.execute_query(
                    query,
                    (
                        appointment_data.get('patient'),
                        appointment_data.get('email'),
                        date_obj.date(),
                        time_obj.time(),
                        cost,
                        appointment_data.get('status', 'Pending'),  # CHANGED
                        appointment_id
                    ),
                    commit=True
                )
                success = result

                if success:
                    # Log the activity
                    ActivityLogManager.add_activity_log(
                        appointment_data.get('patient', 'Unknown'),
                        'Patient',
                        'Appointment Update',
                        'Appointments',
                        f"Appointment updated: {appointment_data.get('service', 'Unknown')} (ID: {appointment_id})"
                    )
            except Exception as e:
                print(f"Database error updating appointment: {e}")

        # Also update file (or if database failed)
        try:
            appointments = AppointmentManager._load_from_file()
            for i, appt in enumerate(appointments):
                if appt.get('id') == appointment_id:
                    appointments[i]['patient'] = appointment_data.get('patient', appt['patient'])
                    appointments[i]['email'] = appointment_data.get('email', appt['email'])
                    appointments[i]['date'] = str(appointment_data.get('date', appt['date']))
                    appointments[i]['time'] = appointment_data.get('time', appt['time'])
                    appointments[i]['cost'] = appointment_data.get('cost', appt['cost'])
                    appointments[i]['status'] = appointment_data.get('status', appt['status'])
                    break

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', '')}|{appt.get('created_at', '')}"
                lines.append(line)

            if FileManager.write_file(AppointmentManager.DATA_FILE, lines):
                success = True
        except Exception as e:
            print(f"Error updating appointment in file: {e}")

        return success

    @staticmethod
    def delete_appointment(appointment_id):
        """Delete an appointment by ID"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = "DELETE FROM appointments WHERE id = %s"
                result = DatabaseConnection.execute_query(query, (appointment_id,), commit=True)
                success = result

                if success:
                    # Log the activity
                    ActivityLogManager.add_activity_log(
                        'Admin',
                        'Admin',
                        'Appointment Deletion',
                        'Appointments',
                        f"Appointment deleted (ID: {appointment_id})"
                    )
            except Exception as e:
                print(f"Database error deleting appointment: {e}")

        # Also delete from file (or if database failed)
        try:
            appointments = AppointmentManager._load_from_file()
            appointments = [appt for appt in appointments if appt.get('id') != appointment_id]

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', '')}|{appt.get('created_at', '')}"
                lines.append(line)

            if FileManager.write_file(AppointmentManager.DATA_FILE, lines):
                success = True
        except Exception as e:
            print(f"Error deleting appointment in file: {e}")

        return success

    @staticmethod
    def mark_as_completed(appointment_id):
        """Mark an appointment as completed"""
        success = False

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = "SELECT patient_name, service FROM appointments WHERE id = %s"
                appointment = DatabaseConnection.execute_query(query, (appointment_id,), fetch_one=True)

                if appointment:
                    query = "UPDATE appointments SET status = 'Completed' WHERE id = %s"
                    result = DatabaseConnection.execute_query(query, (appointment_id,), commit=True)
                    success = result

                    if success:
                        # Log the activity
                        ActivityLogManager.add_activity_log(
                            appointment.get('patient_name', 'Unknown'),
                            'Patient',
                            'Appointment Completion',
                            'Appointments',
                            f"Appointment marked as completed: {appointment.get('service', 'Unknown')} (ID: {appointment_id})"
                        )
            except Exception as e:
                print(f"Database error marking appointment as completed: {e}")

        # Also update file (or if database failed)
        try:
            appointments = AppointmentManager._load_from_file()
            for appt in appointments:
                if appt.get('id') == appointment_id:
                    appt['status'] = 'Completed'
                    break

            # Save to file
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', '')}|{appt.get('created_at', '')}"
                lines.append(line)

            if FileManager.write_file(AppointmentManager.DATA_FILE, lines):
                success = True
        except Exception as e:
            print(f"Error marking appointment as completed in file: {e}")

        return success

    @staticmethod
    def get_pending_appointments():
        """Get all pending appointments that need admin confirmation"""
        appointments = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT 
                    a.id, 
                    a.patient_name as patient,
                    a.patient_email as email,
                    DATE(a.appointment_date) as date,
                    DATE_FORMAT(a.appointment_time, '%h:%i %p') as time,
                    d.name as dentist,
                    s.name as service,
                    CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                    a.status,
                    a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                WHERE a.status = 'Pending'
                ORDER BY a.appointment_date ASC, a.appointment_time ASC
                """
                results = DatabaseConnection.execute_query(query, fetch_all=True)
                if results is None:
                    results = []

                for result in results:
                    appointment = {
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
                    }
                    appointments.append(appointment)

            except Exception as e:
                print(f"Database error getting pending appointments: {e}")

        # If database failed, use file
        if not appointments:
            # Fallback: filter from file
            all_appointments = AppointmentManager._load_from_file()
            appointments = [appt for appt in all_appointments if appt.get('status') == 'Pending']

        return appointments


# ---------------------------------------------------------
# SERVICES DATA MANAGEMENT (MySQL with fallback)
# ---------------------------------------------------------
class ServicesManager:
    """Manages services data storage and retrieval"""

    SERVICES_FILE = "services.txt"

    @staticmethod
    def load_services():
        """Load services from database or file"""
        services = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, code, name, description, CONCAT('₱', FORMAT(price, 2)) as price
                FROM services 
                ORDER BY name
                """
                services = DatabaseConnection.execute_query(query, fetch_all=True)
                if services is None:
                    services = []

                if not services:
                    # Create default services
                    ServicesManager._create_default_services_in_db()
                    services = DatabaseConnection.execute_query(query, fetch_all=True)
                    if services is None:
                        services = []

                # Sync to file for backup
                if services:
                    ServicesManager._sync_all_services_to_file(services)

            except Exception as e:
                print(f"Database error loading services: {e}")

        # If database failed or returned no data, use file
        if not services:
            services = ServicesManager._load_from_file()

        return services if services else []

    @staticmethod
    def _sync_all_services_to_file(db_services):
        """Sync all database services to file for backup"""
        try:
            # Get current file services
            file_services = ServicesManager._load_from_file()
            file_services_dict = {str(s.get('id', '')): s for s in file_services}

            # Update file with database services
            for db_service in db_services:
                service_id = str(db_service.get('id', ''))
                if service_id:
                    file_services_dict[service_id] = db_service

            # Convert back to list
            updated_services = list(file_services_dict.values())

            # Save to file
            lines = []
            for service in updated_services:
                line = f"{service.get('id', 0)}|{service.get('code', '')}|{service.get('name', '')}|"
                line += f"{service.get('description', '')}|{service.get('price', '')}"
                lines.append(line)

            FileManager.write_file(ServicesManager.SERVICES_FILE, lines)

        except Exception as e:
            print(f"Error syncing services to file: {e}")

    @staticmethod
    def _load_from_file():
        """Load from text file (fallback)"""
        services = []
        try:
            if not os.path.exists(ServicesManager.SERVICES_FILE):
                # Create file with default services if it doesn't exist
                default_services = ServicesManager._get_default_services()
                ServicesManager._write_services_to_file(default_services)
                return default_services

            lines = FileManager.read_file(ServicesManager.SERVICES_FILE)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 5:
                        service = {
                            'id': int(parts[0]) if parts[0].isdigit() else 0,
                            'code': parts[1],
                            'name': parts[2],
                            'description': parts[3],
                            'price': parts[4]
                        }
                        services.append(service)
        except Exception as e:
            print(f"Error loading services from file: {e}")

        # Return default services if file is empty
        if not services:
            services = ServicesManager._get_default_services()

        return services

    @staticmethod
    def _write_services_to_file(services):
        """Write services to file"""
        try:
            lines = []
            for service in services:
                line = f"{service.get('id', 0)}|{service.get('code', '')}|{service.get('name', '')}|"
                line += f"{service.get('description', '')}|{service.get('price', '')}"
                lines.append(line)

            FileManager.write_file(ServicesManager.SERVICES_FILE, lines)
        except Exception as e:
            print(f"Error writing services to file: {e}")

    @staticmethod
    def _get_default_services():
        """Get default services"""
        return [
            {'id': 100, 'code': 'CM-OPH', 'name': 'Oral Prophylaxis', 'description': 'Cleaning & polishing',
             'price': '₱1,200.00'},
            {'id': 101, 'code': 'CM-FILL', 'name': 'Dental Filling', 'description': 'Composite filling for cavities',
             'price': '₱2,500.00'},
            {'id': 102, 'code': 'CM-EXT', 'name': 'Tooth Extraction', 'description': 'Simple extraction',
             'price': '₱1,800.00'},
            {'id': 103, 'code': 'CM-RCT', 'name': 'Root Canal', 'description': 'Therapy for infected tooth',
             'price': '₱4,500.00'},
            {'id': 104, 'code': 'CM-WHT', 'name': 'Teeth Whitening', 'description': 'In-office bleaching',
             'price': '₱3,500.00'},
            {'id': 105, 'code': 'CM-MIP', 'name': 'Dental Implant', 'description': 'Implant placement',
             'price': '₱20,000.00'},
            {'id': 106, 'code': 'CM-BRAC', 'name': 'Orthodontic Braces', 'description': 'Braces installation',
             'price': '₱25,000.00'},
            {'id': 107, 'code': 'CM-RTN', 'name': 'Retainer Adjustment', 'description': 'Adjustment or fitting',
             'price': '₱2,000.00'},
            {'id': 108, 'code': 'CM-WIS', 'name': 'Wisdom Tooth Removal', 'description': 'Surgical extraction',
             'price': '₱6,500.00'},
            {'id': 109, 'code': 'CM-GUM', 'name': 'Gum Treatment', 'description': 'Scaling & root planing',
             'price': '₱3,200.00'},
            {'id': 110, 'code': 'CM-XRAY', 'name': 'Dental X-Ray', 'description': 'Panoramic imaging',
             'price': '₱800.00'},
            {'id': 111, 'code': 'CM-PED', 'name': 'Pediatric Check-Up', 'description': 'Child dental exam',
             'price': '₱1,000.00'},
            {'id': 112, 'code': 'CM-DEN', 'name': 'Dentures Filling', 'description': 'Removable dentures',
             'price': '₱12,000.00'},
            {'id': 113, 'code': 'CM-EJAR', 'name': 'Emergency Visit', 'description': 'Urgent dental care',
             'price': '₱800.00'},
            {'id': 114, 'code': 'CM-VEN', 'name': 'Veneers', 'description': 'Porcelain veneer restoration',
             'price': '₱8,000.00'}
        ]

    @staticmethod
    def _create_default_services_in_db():
        """Create default services in database"""
        try:
            default_services = ServicesManager._get_default_services()
            for service in default_services:
                # Parse price
                price_str = service['price'].replace('₱', '').replace(',', '').strip()
                try:
                    price = float(price_str)
                except:
                    price = 0.0

                query = """
                INSERT INTO services (id, code, name, description, price)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                name = VALUES(name),
                description = VALUES(description),
                price = VALUES(price)
                """
                DatabaseConnection.execute_query(query, (
                    service['id'], service['code'], service['name'], service['description'], price
                ), commit=True)
        except Exception as e:
            print(f"Error creating default services in DB: {e}")

    @staticmethod
    def get_service_by_name(service_name):
        """Get service details by name"""
        service = None

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, code, name, description, CONCAT('₱', FORMAT(price, 2)) as price
                FROM services 
                WHERE name = %s
                LIMIT 1
                """
                service = DatabaseConnection.execute_query(query, (service_name,), fetch_one=True)
            except Exception as e:
                print(f"Database error getting service by name: {e}")

        # If database failed, use file
        if not service:
            # Fallback: search in file
            services = ServicesManager.load_services()
            for s in services:
                if s.get('name') == service_name:
                    service = s
                    break

        return service

    @staticmethod
    def get_all_dentists():
        """Get all dentists"""
        dentists = []

        # Check database connection
        db_connected = False
        if DATABASE_AVAILABLE:
            try:
                db_connected = DatabaseConnection.is_connected()
            except:
                db_connected = False

        if db_connected:
            try:
                query = """
                SELECT id, name, specialty, is_active
                FROM dentists 
                WHERE is_active = TRUE
                ORDER BY name
                """
                dentists = DatabaseConnection.execute_query(query, fetch_all=True)
                if dentists is None:
                    dentists = []
            except Exception as e:
                print(f"Database error getting dentists: {e}")

        # If database failed, return default dentists
        if not dentists:
            dentists = [
                {'id': 1, 'name': 'Dr. Emily White', 'specialty': 'General Dentistry', 'is_active': True},
                {'id': 2, 'name': 'Dr. James Smith', 'specialty': 'Orthodontics', 'is_active': True},
                {'id': 3, 'name': 'Dr. Sarah Johnson', 'specialty': 'Pediatric Dentistry', 'is_active': True},
                {'id': 4, 'name': 'Dr. Michael Brown', 'specialty': 'Oral Surgery', 'is_active': True}
            ]

        return dentists


# ---------------------------------------------------------
# PDF EXPORT FUNCTIONALITY (FIXED VERSION)
# ---------------------------------------------------------
class PDFExporter:
    """Handles PDF export functionality for reports"""

    @staticmethod
    def export_reports_to_pdf(report_data, file_path):
        """Export reports data to PDF file"""
        try:
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            elements = []

            # Add title
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=15,
                alignment=TA_CENTER
            )

            # Logo/Header
            try:
                # Try to add logo
                logo_path = os.path.join("images", "logo.png")
                if os.path.exists(logo_path):
                    img = Image(logo_path, width=50, height=50)
                    img.hAlign = 'CENTER'
                    elements.append(img)
            except:
                pass

            title = Paragraph("Smile Hub Dental Clinic", title_style)
            elements.append(title)

            # Subtitle
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Heading2'],
                fontSize=12,
                spaceAfter=20,
                alignment=TA_CENTER
            )
            subtitle = Paragraph("Comprehensive Report", subtitle_style)
            elements.append(subtitle)

            # Report date
            date_style = ParagraphStyle(
                'DateStyle',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=20,
                alignment=TA_CENTER
            )

            date_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            date_para = Paragraph(date_text, date_style)
            elements.append(date_para)

            elements.append(Spacer(1, 30))

            # Add report data
            for section in report_data:
                # Add section title
                section_title = Paragraph(section['title'], styles['Heading2'])
                elements.append(section_title)
                elements.append(Spacer(1, 10))

                # Create table for data
                table_data = [section['headers']] + section['rows']

                # Calculate column widths
                num_cols = len(section['headers'])
                if num_cols > 0:
                    # Create table with calculated column widths
                    table = Table(table_data)
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0B3558')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black),
                        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 30))

            # Add footer
            footer_style = ParagraphStyle(
                'FooterStyle',
                parent=styles['Normal'],
                fontSize=8,
                spaceBefore=30,
                alignment=TA_CENTER,
                textColor=colors.grey
            )

            footer_text = "Smile Hub Dental Clinic - Confidential Report"
            footer_para = Paragraph(footer_text, footer_style)
            elements.append(footer_para)

            # Build PDF
            doc.build(elements)
            return True
        except Exception as e:
            print(f"Error exporting PDF: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    def generate_clinic_report(file_path, *args):
        """Generate a comprehensive clinic report"""
        try:
            # Collect data for report
            report_data = []

            # Get revenue statistics
            revenue_stats = AppointmentManager.get_revenue_statistics()

            # Add revenue summary section
            revenue_rows = [
                ["Total Revenue", f"₱{revenue_stats['total_revenue']:,.2f}"],
                ["Completed Appointments", str(revenue_stats['completed_count'])],
                ["Average per Appointment",
                 f"₱{revenue_stats['total_revenue'] / revenue_stats['completed_count']:,.2f}" if revenue_stats[
                                                                                                     'completed_count'] > 0 else "₱0.00"]
            ]

            report_data.append({
                'title': 'Revenue Summary',
                'headers': ['Metric', 'Value'],
                'rows': revenue_rows
            })

            # Add revenue by service section
            service_rows = []
            for service_name, data in revenue_stats.get('revenue_by_service', {}).items():
                percentage = (data['revenue'] / revenue_stats['total_revenue'] * 100) if revenue_stats[
                                                                                             'total_revenue'] > 0 else 0
                service_rows.append([
                    service_name,
                    f"₱{data['revenue']:,.2f}",
                    f"{percentage:.1f}%",
                    str(data['count'])
                ])

            report_data.append({
                'title': 'Revenue by Service',
                'headers': ['Service', 'Revenue', 'Percentage', 'Appointments'],
                'rows': service_rows
            })

            # Add appointments section
            appointments = AppointmentManager.load_appointments()
            if appointments:
                appointment_rows = []
                for i, appt in enumerate(appointments[:20]):  # Limit to 20 for report
                    row = [
                        str(i + 1),
                        appt.get('patient', ''),
                        appt.get('date', ''),
                        appt.get('service', ''),
                        appt.get('status', '')
                    ]
                    appointment_rows.append(row)

                report_data.append({
                    'title': 'Recent Appointments',
                    'headers': ['#', 'Patient', 'Date', 'Service', 'Status'],
                    'rows': appointment_rows
                })

            # Add users section
            users = UserManager.load_users()
            if users:
                user_rows = []
                for i, user in enumerate(users[:20]):  # Limit to 20
                    row = [
                        str(i + 1),
                        user.get('name', ''),
                        user.get('email', ''),
                        user.get('role', '')
                    ]
                    user_rows.append(row)

                report_data.append({
                    'title': 'System Users',
                    'headers': ['#', 'Name', 'Email', 'Role'],
                    'rows': user_rows
                })

            # Add services section
            services = ServicesManager.load_services()
            if services:
                service_rows = []
                for i, service in enumerate(services[:15]):  # Limit to 15
                    row = [
                        str(i + 1),
                        service.get('name', ''),
                        service.get('description', ''),
                        service.get('price', '')
                    ]
                    service_rows.append(row)

                report_data.append({
                    'title': 'Dental Services',
                    'headers': ['#', 'Service Name', 'Description', 'Price'],
                    'rows': service_rows
                })

            # Generate PDF
            return PDFExporter.export_reports_to_pdf(report_data, file_path)
        except Exception as e:
            print(f"Error generating clinic report: {e}")
            return False


# ---------------------------------------------------------
# PDF RECEIPT GENERATOR
# ---------------------------------------------------------
class PDFReceiptGenerator:
    """Handles PDF receipt generation for appointments"""

    @staticmethod
    def generate_appointment_receipt(appointment_data, appointment_id, file_path):
        """Generate a professional receipt PDF for appointment"""
        try:
            # Import PDF generation modules
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
            from reportlab.lib import colors
            from reportlab.lib.units import inch, cm
            import re

            # Create PDF document with receipt styling
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            elements = []

            # Custom styles for receipt
            styles = getSampleStyleSheet()

            # Title style
            title_style = ParagraphStyle(
                'ReceiptTitle',
                parent=styles['Heading1'],
                fontSize=20,
                spaceAfter=10,
                alignment=TA_CENTER,
                textColor=colors.HexColor('#0B3558'),
                fontName='Helvetica-Bold'
            )

            # Receipt details header
            header_style = ParagraphStyle(
                'ReceiptHeader',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=5,
                alignment=TA_LEFT,
                textColor=colors.black,
                fontName='Helvetica'
            )

            # ==================== RECEIPT HEADER ====================
            title = Paragraph("Smile Hub Dental Clinic", title_style)
            elements.append(title)

            # Check appointment status for receipt title
            status = appointment_data.get('status', 'Pending')
            if status == 'Pending':
                receipt_label = Paragraph("APPOINTMENT REQUEST RECEIPT", header_style)
                status_text = "PENDING CONFIRMATION"
            elif status == 'Confirmed':
                receipt_label = Paragraph("APPOINTMENT CONFIRMATION RECEIPT", header_style)
                status_text = "CONFIRMED"
            elif status == 'Completed':
                receipt_label = Paragraph("APPOINTMENT COMPLETION RECEIPT", header_style)
                status_text = "COMPLETED"
            else:
                receipt_label = Paragraph("APPOINTMENT RECEIPT", header_style)
                status_text = status.upper()

            elements.append(receipt_label)
            elements.append(Spacer(1, 15))

            # Generate receipt number
            receipt_date = datetime.now().strftime("%Y%m%d")
            receipt_number = f"SH-{receipt_date}-{appointment_id:04d}"

            # Patient Information
            patient_info = f"""
            <b>Patient Name:</b> {appointment_data.get('patient', 'N/A')}<br/>
            <b>Email:</b> {appointment_data.get('email', 'N/A')}<br/>
            <b>Appointment Date:</b> {appointment_data.get('date', 'N/A')}<br/>
            <b>Appointment Time:</b> {appointment_data.get('time', 'N/A')}<br/>
            <b>Dentist:</b> {appointment_data.get('dentist', 'N/A')}<br/>
            <b>Service:</b> {appointment_data.get('service', 'N/A')}<br/>
            <b>Cost:</b> {appointment_data.get('cost', '₱0.00')}<br/>
            <b>Receipt No:</b> {receipt_number}<br/>
            <b>Status:</b> {status_text}<br/>
            """
            patient_para = Paragraph(patient_info, header_style)
            elements.append(patient_para)
            elements.append(Spacer(1, 20))

            # Important Notes based on status
            notes_header = Paragraph("<b>Important Notes:</b>", header_style)
            elements.append(notes_header)

            if status == 'Pending':
                notes = [
                    "1. This is a booking request - NOT A CONFIRMED APPOINTMENT.",
                    "2. Your appointment is pending admin confirmation.",
                    "3. You will receive notification once your appointment is confirmed.",
                    "4. For inquiries, call (02) 1234-5678.",
                    "5. Please wait for confirmation before visiting the clinic."
                ]
            elif status == 'Confirmed':
                notes = [
                    "1. Please arrive 15 minutes before your scheduled appointment.",
                    "2. Bring this receipt and a valid ID for verification.",
                    "3. Cancellations must be made at least 24 hours in advance.",
                    "4. Late arrivals may result in rescheduling.",
                    "5. Payment is due upon arrival at the clinic.",
                    "6. For emergencies, call (02) 1234-5678."
                ]
            else:
                notes = [
                    "1. Appointment has been processed.",
                    "2. Thank you for choosing Smile Hub Dental Clinic.",
                    "3. For follow-up appointments, please contact us.",
                    "4. For emergencies, call (02) 1234-5678."
                ]

            for note in notes:
                elements.append(Paragraph(note, header_style))
                elements.append(Spacer(1, 3))

            elements.append(Spacer(1, 15))

            # Footer
            footer_text = """
            <b>Smile Hub Dental Clinic</b><br/>
            123 Dental Street, Manila, Philippines 1000<br/>
            Telephone: (02) 1234-5678 | Email: info@smilehubdental.com<br/>
            <br/>
            <i>This is a computer-generated receipt. No signature required.</i>
            """
            footer_style = ParagraphStyle(
                'ReceiptFooter',
                parent=styles['Normal'],
                fontSize=8,
                spaceBefore=30,
                alignment=TA_CENTER,
                textColor=colors.gray,
                fontName='Helvetica'
            )
            footer = Paragraph(footer_text, footer_style)
            elements.append(footer)

            # Generate PDF
            doc.build(elements)
            print(f"✓ Receipt generated: {file_path}")
            return True
        except Exception as e:
            print(f"Error generating receipt PDF: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    def generate_receipt_file_path(appointment_id, patient_name):
        """Generate a file path for the receipt PDF"""
        # Clean patient name for filename
        clean_name = re.sub(r'[^\w\s-]', '', patient_name).strip().replace(' ', '_')
        date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"Receipt_APT{appointment_id:04d}_{clean_name}_{date_str}.pdf"

        # Create receipts directory if it doesn't exist
        receipts_dir = "receipts"
        if not os.path.exists(receipts_dir):
            os.makedirs(receipts_dir)

        return os.path.join(receipts_dir, filename)


# ---------------------------------------------------------
# DATABASE INITIALIZATION
# ---------------------------------------------------------
class DatabaseManager:
    """Manages database initialization"""

    @staticmethod
    def create_tables_if_not_exist():
        """Create all necessary tables if they don't exist"""
        try:
            print("\nChecking/Creating tables...")

            # Create users table
            users_table_query = """
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                phone VARCHAR(20),
                age INT,
                sex ENUM('Male', 'Female', 'Other', 'Prefer not to say'),
                password VARCHAR(255) NOT NULL,
                role ENUM('Patient', 'Admin') DEFAULT 'Patient',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_email (email),
                INDEX idx_role (role)
            )
            """
            DatabaseConnection.execute_query(users_table_query, commit=True)
            print("✓ users table checked/created")

            # Create dentists table
            dentists_table_query = """
            CREATE TABLE IF NOT EXISTS dentists (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                specialty VARCHAR(100),
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            DatabaseConnection.execute_query(dentists_table_query, commit=True)
            print("✓ dentists table checked/created")

            # Create services table
            services_table_query = """
            CREATE TABLE IF NOT EXISTS services (
                id INT PRIMARY KEY AUTO_INCREMENT,
                code VARCHAR(20) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                price DECIMAL(10,2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_code (code)
            )
            """
            DatabaseConnection.execute_query(services_table_query, commit=True)
            print("✓ services table checked/created")

            # Create appointments table
            appointments_table_query = """
            CREATE TABLE IF NOT EXISTS appointments (
                id INT PRIMARY KEY AUTO_INCREMENT,
                patient_id INT NOT NULL,
                patient_name VARCHAR(100) NOT NULL,
                patient_email VARCHAR(100) NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                dentist_id INT NOT NULL,
                service_id INT NOT NULL,
                cost DECIMAL(10,2) NOT NULL,
                status ENUM('Pending', 'Confirmed', 'Completed', 'Cancelled') DEFAULT 'Pending',  -- CHANGED: Default is Pending
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (dentist_id) REFERENCES dentists(id),
                FOREIGN KEY (service_id) REFERENCES services(id),
                INDEX idx_patient (patient_id),
                INDEX idx_date (appointment_date),
                INDEX idx_status (status)
            )
            """
            DatabaseConnection.execute_query(appointments_table_query, commit=True)
            print("✓ appointments table checked/created")

            # Create activity_logs table
            activity_logs_table_query = """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT,
                user_name VARCHAR(100) NOT NULL,
                user_role ENUM('Patient', 'Admin') NOT NULL,
                action VARCHAR(100) NOT NULL,
                category VARCHAR(50) NOT NULL,
                details TEXT,
                ip_address VARCHAR(45),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user (user_id),
                INDEX idx_category (category),
                INDEX idx_created_at (created_at)
            )
            """
            DatabaseConnection.execute_query(activity_logs_table_query, commit=True)
            print("✓ activity_logs table checked/created")

            return True

        except Exception as e:
            print(f"✗ Error creating tables: {e}")
            return False

    @staticmethod
    def insert_sample_appointments():
        """Insert sample appointment data with revenue"""
        try:
            # Check if appointments table has data
            check_query = "SELECT COUNT(*) as count FROM appointments"
            result = DatabaseConnection.execute_query(check_query, fetch_one=True)

            if result and result['count'] == 0:
                print("\nInserting sample appointment data...")

                # Insert sample appointments (2025 dates with January 2026 upcoming appointments)
                sample_appointments = [
                    # Completed appointments for revenue (2025)
                    (2, 'Princess', 'princess@gmail.com', '2025-01-15', '09:00:00', 1, 1, 1200.00, 'Completed'),
                    (2, 'Princess', 'princess@gmail.com', '2025-01-20', '14:00:00', 1, 2, 2500.00, 'Completed'),
                    (3, 'John Doe', 'john@example.com', '2025-02-05', '10:30:00', 2, 3, 1800.00, 'Completed'),
                    (3, 'John Doe', 'john@example.com', '2025-02-10', '11:00:00', 2, 4, 4500.00, 'Completed'),
                    (4, 'Jane Smith', 'jane@example.com', '2025-02-15', '15:30:00', 3, 5, 3500.00, 'Completed'),
                    (4, 'Jane Smith', 'jane@example.com', '2025-03-01', '09:00:00', 3, 6, 20000.00, 'Completed'),
                    (5, 'Robert Johnson', 'robert@example.com', '2025-03-10', '13:00:00', 4, 7, 25000.00, 'Completed'),
                    (5, 'Robert Johnson', 'robert@example.com', '2025-03-15', '10:00:00', 4, 8, 2000.00, 'Completed'),
                    (6, 'Sarah Williams', 'sarah@example.com', '2025-03-20', '14:30:00', 1, 9, 6500.00, 'Completed'),
                    (6, 'Sarah Williams', 'sarah@example.com', '2025-03-25', '11:30:00', 2, 10, 3200.00, 'Completed'),

                    # Pending appointments that need admin confirmation (January 2026)
                    (2, 'Princess', 'princess@gmail.com', '2026-01-25', '09:00:00', 1, 1, 1200.00, 'Pending'),
                    (3, 'John Doe', 'john@example.com', '2026-01-26', '14:00:00', 2, 2, 2500.00, 'Pending'),
                    (4, 'Jane Smith', 'jane@example.com', '2026-01-27', '11:00:00', 3, 3, 1800.00, 'Pending'),
                    (5, 'Robert Johnson', 'robert@example.com', '2026-01-28', '15:30:00', 4, 4, 4500.00, 'Pending'),
                    (6, 'Sarah Williams', 'sarah@example.com', '2026-01-29', '10:00:00', 1, 5, 3500.00, 'Pending'),
                    (7, 'Michael Brown', 'michael@example.com', '2026-01-30', '13:00:00', 2, 6, 20000.00, 'Pending'),

                    # Confirmed appointments (January 2026) - admin has confirmed these
                    (2, 'Princess', 'princess@gmail.com', '2026-02-01', '09:00:00', 3, 7, 25000.00, 'Confirmed'),
                    (3, 'John Doe', 'john@example.com', '2026-02-02', '14:00:00', 4, 8, 2000.00, 'Confirmed'),

                    # Cancelled appointment (2025)
                    (2, 'Princess', 'princess@gmail.com', '2025-11-05', '09:00:00', 3, 7, 25000.00, 'Cancelled')
                ]

                for appointment in sample_appointments:
                    query = """
                    INSERT INTO appointments 
                    (patient_id, patient_name, patient_email, appointment_date, appointment_time, 
                     dentist_id, service_id, cost, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    DatabaseConnection.execute_query(query, appointment, commit=True)

                print("✓ Sample appointment data inserted")
                print(f"  - {len(sample_appointments)} appointments added")

                # Calculate total revenue
                revenue_query = "SELECT SUM(cost) as total_revenue FROM appointments WHERE status = 'Completed'"
                revenue_result = DatabaseConnection.execute_query(revenue_query, fetch_one=True)
                if revenue_result and revenue_result['total_revenue']:
                    total_revenue = revenue_result['total_revenue']
                    print(f"  - Total revenue from completed appointments: ₱{total_revenue:,.2f}")

        except Exception as e:
            print(f"Note: Could not insert sample appointments: {e}")

    @staticmethod
    def insert_default_dentists():
        """Insert default dentists if they don't exist"""
        try:
            # Check if dentists table has data
            check_query = "SELECT COUNT(*) as count FROM dentists"
            result = DatabaseConnection.execute_query(check_query, fetch_one=True)

            if result and result['count'] == 0:
                # Insert default dentists
                dentists = [
                    ('Dr. Emily White', 'General Dentistry'),
                    ('Dr. James Smith', 'Orthodontics'),
                    ('Dr. Sarah Johnson', 'Pediatric Dentistry'),
                    ('Dr. Michael Brown', 'Oral Surgery')
                ]

                for dentist in dentists:
                    insert_query = "INSERT INTO dentists (name, specialty) VALUES (%s, %s)"
                    DatabaseConnection.execute_query(insert_query, dentist, commit=True)

                print("✓ Default dentists inserted")

        except Exception as e:
            print(f"Note: Could not insert default dentists: {e}")

    @staticmethod
    def initialize():
        """Initialize database connection"""
        print("\n" + "=" * 60)
        print("Initializing Smile Hub Database System")
        print("=" * 60)

        # Check if database module is available
        if not DATABASE_AVAILABLE:
            print("✗ Database module not available")
            print("Note: System will use file storage")
            return True

        # Create database if not exists
        try:
            if DatabaseConnection.create_database_if_not_exists():
                print("✓ Database checked/created")
            else:
                print("✗ Could not create database")
                return False
        except Exception as e:
            print(f"✗ Database creation error: {e}")
            print("Note: System will use file storage")
            return True  # Return True to allow file-based operation

        # Initialize connection pool
        try:
            if DatabaseConnection.initialize_connection_pool():
                print("✓ Database connection established")

                # Test the connection
                if DatabaseConnection.check_connection():
                    print("✓ Database connection test successful")

                    # Create tables if they don't exist
                    if DatabaseManager.create_tables_if_not_exist():
                        # Load initial data
                        print("\nLoading initial data...")
                        users = UserManager.load_users()
                        print(f"✓ Loaded {len(users)} users")

                        services = ServicesManager.load_services()
                        print(f"✓ Loaded {len(services)} services")

                        # Insert default dentists if not exist
                        DatabaseManager.insert_default_dentists()

                        # Insert sample appointments with revenue
                        DatabaseManager.insert_sample_appointments()

                        return True
                    else:
                        print("✗ Failed to create tables")
                        return False
                else:
                    print("✗ Database connection test failed")
                    return False
            else:
                print("✗ Could not establish database connection")
                print("\nNote: System will run in file-based mode")
                print("To use database:")
                print("1. Ensure XAMPP is running")
                print("2. Run setup_database.py to create the database")

                # Create necessary files if they don't exist
                files_to_check = [
                    "users.txt",
                    "appointments.txt",
                    "services.txt",
                    "activity_logs.txt"
                ]
                for file in files_to_check:
                    if not os.path.exists(file):
                        with open(file, 'w', encoding='utf-8') as f:
                            f.write("")

                return True  # Return True to allow file-based operation
        except Exception as e:
            print(f"✗ Database initialization error: {e}")
            print("\nNote: System will run in file-based mode")
            return True  # Return True to allow file-based operation


# ---------------------------------------------------------
# MAIN APPLICATION INITIALIZATION
# ---------------------------------------------------------
def initialize_application():
    """Initialize the entire application"""
    print("\n" + "=" * 70)
    print("SMILE HUB DENTAL CLINIC MANAGEMENT SYSTEM")
    print("=" * 70)

    # Initialize database
    DatabaseManager.initialize()

    print(f"\n✓ Application initialized successfully!")

    # Show statistics
    appointments = AppointmentManager.load_appointments()
    print(f"✓ {len(appointments)} appointments loaded")

    # Show appointment breakdown
    if appointments:
        status_counts = {}
        for appt in appointments:
            status = appt.get('status', 'Unknown')
            status_counts[status] = status_counts.get(status, 0) + 1

        print(f"\nAppointment Status Breakdown:")
        for status, count in status_counts.items():
            print(f"  - {status}: {count} appointments")

    print("=" * 70 + "\n")

    return True


# Run initialization when this module is imported
if __name__ != "__main__":
    initialize_application()