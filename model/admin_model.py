# admin_model.py
# Complete Model for Admin Module - Reuses DatabaseConnection from data_managers.py

import os
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

# Import database connection from data_managers
try:
    from data_managers import DatabaseConnection, DatabaseManager

    DATABASE_AVAILABLE = True
    print("✓ AdminModel: Database connection imported from data_managers")
except ImportError:
    DATABASE_AVAILABLE = False
    DatabaseConnection = None
    DatabaseManager = None
    print("⚠ AdminModel: Database connection not available, using file fallback")

## Step8 Calculates total revenue from completed appointments only, counts how many appointments are completed, and breaks down revenue by each dental service category.
class AdminModel:
    """
    Model for Admin Module - Handles all database operations
    Reuses DatabaseConnection from data_managers.py
    Follows MVC pattern as the Model layer
    """

    def __init__(self):
        """Initialize AdminModel with database connection"""
        self.connection_pool = None
        self._database_connected = False
        self._initialize_database()

    def _initialize_database(self):
        """Initialize database connection using DatabaseManager from data_managers"""
        if DATABASE_AVAILABLE and DatabaseManager:
            try:
                # Initialize database tables and sample data
                DatabaseManager.initialize()
                self._database_connected = DatabaseManager.is_connected()

                if self._database_connected:
                    print("✓ AdminModel: Successfully connected to database")
                else:
                    print("⚠ AdminModel: Database not connected, using file fallback")
            except Exception as e:
                print(f"⚠ AdminModel: Database initialization error: {e}")
                self._database_connected = False
        else:
            print("⚠ AdminModel: Database module not available, using file fallback")
            self._database_connected = False

    def is_database_connected(self) -> bool:
        """Check if database is connected"""
        if DATABASE_AVAILABLE and DatabaseManager:
            return DatabaseManager.is_connected()
        return self._database_connected

    # =========================================================
    # EXECUTE QUERY METHOD - Reuses DatabaseConnection
    # =========================================================

    def _execute_query(self, query: str, params: tuple = None,
                       fetch_one: bool = False, fetch_all: bool = False,
                       commit: bool = False, return_last_id: bool = False) -> Any:
        """
        Execute database query using DatabaseConnection from data_managers

        Args:
            query: SQL query string
            params: Query parameters
            fetch_one: Return single row
            fetch_all: Return all rows
            commit: Commit transaction
            return_last_id: Return last inserted ID

        Returns:
            Query result or None if failed
        """
        if not self.is_database_connected():
            print("AdminModel: Database not connected, cannot execute query")
            return None

        if not DATABASE_AVAILABLE or not DatabaseConnection:
            print("AdminModel: DatabaseConnection not available")
            return None

        try:
            return DatabaseConnection.execute_query(
                query, params, fetch_one, fetch_all, commit, return_last_id
            )
        except Exception as e:
            print(f"AdminModel: Query execution error: {e}")
            return None

    # =========================================================
    # FILE FALLBACK METHODS
    # =========================================================

    def _read_file(self, filename: str) -> List[str]:
        """Read data from text file (fallback)"""
        try:
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    return f.readlines()
            return []
        except Exception as e:
            print(f"AdminModel: Error reading file {filename}: {e}")
            return []

    def _write_file(self, filename: str, data: List[str]) -> bool:
        """Write data to text file (fallback)"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                for line in data:
                    f.write(line + '\n' if not line.endswith('\n') else line)
            return True
        except Exception as e:
            print(f"AdminModel: Error writing file {filename}: {e}")
            return False

    # =========================================================
    # REPORTS PAGE METHODS
    # =========================================================

## Step9 Gathers all appointment records including patient names, dates, times, dentists, services, costs, and statuses, then sorts them chronologically.
    def get_revenue_statistics(self) -> Dict[str, Any]:
        """
        Get revenue statistics for reports

        Returns:
            Dict with total_revenue, completed_count, revenue_by_service
        """
        revenue_data = {
            'total_revenue': 0.0,
            'completed_count': 0,
            'revenue_by_service': {}
        }

        if self.is_database_connected():
            try:
                # Query 1: Total revenue and completed count from COMPLETED appointments
                query1 = """
                SELECT 
                    COUNT(*) as completed_count,
                    COALESCE(SUM(cost), 0) as total_revenue
                FROM appointments 
                WHERE status = 'Completed'
                """
                result1 = self._execute_query(query1, fetch_one=True)

                if result1:
                    revenue_data['completed_count'] = result1.get('completed_count', 0) or 0
                    revenue_data['total_revenue'] = float(result1.get('total_revenue', 0) or 0)

                # Query 2: Revenue by service from COMPLETED appointments
                query2 = """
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
                service_results = self._execute_query(query2, fetch_all=True)

                if service_results:
                    for service in service_results:
                        service_name = service.get('service_name', 'Unknown')
                        service_revenue = float(service.get('service_revenue', 0) or 0)
                        appointment_count = service.get('appointment_count', 0)

                        revenue_data['revenue_by_service'][service_name] = {
                            'revenue': service_revenue,
                            'count': appointment_count
                        }

                print(f"AdminModel: Revenue stats - Total: ₱{revenue_data['total_revenue']:,.2f}, "
                      f"Completed: {revenue_data['completed_count']}")

            except Exception as e:
                print(f"AdminModel: Error in get_revenue_statistics: {e}")
                # Fallback to file calculation
                return self._get_revenue_from_file()
        else:
            # Use file fallback
            return self._get_revenue_from_file()

        return revenue_data

    def _get_revenue_from_file(self) -> Dict[str, Any]:
        """Calculate revenue from file (fallback)"""
        revenue_data = {
            'total_revenue': 0.0,
            'completed_count': 0,
            'revenue_by_service': {}
        }

        appointments = self.get_all_appointments()

        for appointment in appointments:
            if appointment.get('status') == 'Completed':
                revenue_data['completed_count'] += 1

                # Get cost
                cost = appointment.get('cost', '0')
                try:
                    cost_str = str(cost)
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
                except ValueError:
                    pass

        return revenue_data
## Step10 Retrieves all user records and filters them to separate patients from admins for display purposes.
    def get_all_appointments(self) -> List[Dict[str, Any]]:
        """
        Get all appointments from database or file

        Returns:
            List of appointment dictionaries
        """
        appointments = []

        if self.is_database_connected():
            try:
                query = """
                SELECT 
                    a.id, 
                    a.patient_name as patient,
                    a.patient_email as email,
                    DATE(a.appointment_date) as date,
                    DATE_FORMAT(a.appointment_time, '%%h:%%i %%p') as time,
                    d.name as dentist,
                    s.name as service,
                    CONCAT('₱', FORMAT(a.cost, 2)) as cost,
                    a.status,
                    a.created_at
                FROM appointments a
                LEFT JOIN dentists d ON a.dentist_id = d.id
                LEFT JOIN services s ON a.service_id = s.id
                ORDER BY a.appointment_date DESC, a.appointment_time DESC
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        appointment = {
                            'id': row.get('id', 0),
                            'patient': row.get('patient', ''),
                            'email': row.get('email', ''),
                            'date': str(row.get('date', '')) if row.get('date') else '',
                            'time': row.get('time', ''),
                            'dentist': row.get('dentist', ''),
                            'service': row.get('service', ''),
                            'cost': row.get('cost', '₱0.00'),
                            'status': row.get('status', 'Pending'),
                            'created_at': str(row.get('created_at', '')) if row.get('created_at') else ''
                        }
                        appointments.append(appointment)

                print(f"AdminModel: Loaded {len(appointments)} appointments from database")

            except Exception as e:
                print(f"AdminModel: Error in get_all_appointments: {e}")
                appointments = self._load_appointments_from_file()
        else:
            appointments = self._load_appointments_from_file()

        return appointments

    def _load_appointments_from_file(self) -> List[Dict[str, Any]]:
        """Load appointments from file (fallback)"""
        appointments = []
        filename = "appointments.txt"

        try:
            lines = self._read_file(filename)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 9:
                        try:
                            appointment = {
                                'id': int(parts[0]) if parts[0].isdigit() else 0,
                                'patient': parts[1],
                                'email': parts[2],
                                'date': str(parts[3]),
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
                            print(f"AdminModel: Error parsing appointment line: {e}")
                            continue
        except Exception as e:
            print(f"AdminModel: Error loading appointments from file: {e}")

        return appointments
## Step11 Updates the three summary cards at the top of the reports page with total appointments count, total patients count, and total revenue amount.
    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Get all users from database or file

        Returns:
            List of user dictionaries
        """
        users = []

        if self.is_database_connected():
            try:
                query = """
                SELECT id, name, email, phone, age, sex, role, created_at
                FROM users 
                ORDER BY role, name
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        user = {
                            'id': row.get('id', 0),
                            'name': row.get('name', ''),
                            'email': row.get('email', ''),
                            'phone': row.get('phone', ''),
                            'age': row.get('age', ''),
                            'sex': row.get('sex', ''),
                            'role': row.get('role', 'Patient'),
                            'created_at': str(row.get('created_at', '')) if row.get('created_at') else ''
                        }
                        users.append(user)

                print(f"AdminModel: Loaded {len(users)} users from database")

            except Exception as e:
                print(f"AdminModel: Error in get_all_users: {e}")
                users = self._load_users_from_file()
        else:
            users = self._load_users_from_file()

        return users

    def _load_users_from_file(self) -> List[Dict[str, Any]]:
        """Load users from file (fallback)"""
        users = []
        filename = "users.txt"

        try:
            lines = self._read_file(filename)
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
                            'created_at': parts[8] if len(parts) > 8 else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        }
                        users.append(user)
        except Exception as e:
            print(f"AdminModel: Error loading users from file: {e}")

        return users

    def get_monthly_appointments(self) -> Dict[str, Any]:
        """
        Get monthly appointment counts for trends

        Returns:
            Dict with month as key and appointment counts as value
        """
        monthly_data = {}

        if self.is_database_connected():
            try:
                query = """
                SELECT 
                    DATE_FORMAT(appointment_date, '%%Y-%%m') as month,
                    COUNT(*) as appointment_count,
                    SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) as completed_count
                FROM appointments 
                WHERE appointment_date >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)
                GROUP BY DATE_FORMAT(appointment_date, '%%Y-%%m')
                ORDER BY month
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        month = row.get('month', '')
                        if month:
                            monthly_data[month] = {
                                'total': row.get('appointment_count', 0),
                                'completed': row.get('completed_count', 0)
                            }

                print(f"AdminModel: Loaded {len(monthly_data)} months of appointment data")

            except Exception as e:
                print(f"AdminModel: Error in get_monthly_appointments: {e}")

        return monthly_data

    def get_service_popularity(self) -> List[Dict[str, Any]]:
        """
        Get service popularity data for charts

        Returns:
            List of service popularity dictionaries
        """
        popularity_data = []

        if self.is_database_connected():
            try:
                query = """
                SELECT 
                    s.name as service_name,
                    COUNT(a.id) as appointment_count,
                    COALESCE(SUM(a.cost), 0) as total_revenue
                FROM appointments a
                LEFT JOIN services s ON a.service_id = s.id
                GROUP BY s.name
                ORDER BY appointment_count DESC
                LIMIT 10
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        popularity_data.append({
                            'name': row.get('service_name', 'Unknown'),
                            'count': row.get('appointment_count', 0),
                            'revenue': float(row.get('total_revenue', 0) or 0)
                        })

                print(f"AdminModel: Loaded {len(popularity_data)} service popularity records")

            except Exception as e:
                print(f"AdminModel: Error in get_service_popularity: {e}")

        return popularity_data

    def get_recent_activities(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Get recent activity logs

        Args:
            limit: Maximum number of activities to return

        Returns:
            List of activity log dictionaries
        """
        activities = []

        if self.is_database_connected():
            try:
                query = """
                SELECT id, created_at as timestamp, user_name, user_role, 
                       action, category, details
                FROM activity_logs 
                ORDER BY created_at DESC
                LIMIT %s
                """
                results = self._execute_query(query, (limit,), fetch_all=True)

                if results:
                    for row in results:
                        activities.append({
                            'id': row.get('id', 0),
                            'timestamp': str(row.get('timestamp', '')) if row.get('timestamp') else '',
                            'user_name': row.get('user_name', ''),
                            'user_role': row.get('user_role', ''),
                            'action': row.get('action', ''),
                            'category': row.get('category', ''),
                            'details': row.get('details', '')
                        })

                print(f"AdminModel: Loaded {len(activities)} recent activities")

            except Exception as e:
                print(f"AdminModel: Error in get_recent_activities: {e}")

        return activities

    def get_appointment_status_counts(self) -> Dict[str, int]:
        """
        Get counts by appointment status

        Returns:
            Dict with status as key and count as value
        """
        status_counts = {
            'Pending': 0,
            'Confirmed': 0,
            'Completed': 0,
            'Cancelled': 0
        }

        if self.is_database_connected():
            try:
                query = """
                SELECT status, COUNT(*) as count
                FROM appointments
                GROUP BY status
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        status = row.get('status', 'Pending')
                        count = row.get('count', 0)
                        if status in status_counts:
                            status_counts[status] = count

                print(f"AdminModel: Status counts - Pending:{status_counts['Pending']}, "
                      f"Confirmed:{status_counts['Confirmed']}, "
                      f"Completed:{status_counts['Completed']}, "
                      f"Cancelled:{status_counts['Cancelled']}")

            except Exception as e:
                print(f"AdminModel: Error in get_appointment_status_counts: {e}")

        return status_counts

    def get_all_services(self) -> List[Dict[str, Any]]:
        """
        Get all services from database or file

        Returns:
            List of service dictionaries
        """
        services = []

        if self.is_database_connected():
            try:
                query = """
                SELECT id, code, name, description, CONCAT('₱', FORMAT(price, 2)) as price
                FROM services 
                ORDER BY name
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        service = {
                            'id': row.get('id', 0),
                            'code': row.get('code', ''),
                            'name': row.get('name', ''),
                            'description': row.get('description', ''),
                            'price': row.get('price', '₱0.00')
                        }
                        services.append(service)

                print(f"AdminModel: Loaded {len(services)} services from database")

            except Exception as e:
                print(f"AdminModel: Error in get_all_services: {e}")
                services = self._load_services_from_file()
        else:
            services = self._load_services_from_file()

        return services

    def _load_services_from_file(self) -> List[Dict[str, Any]]:
        """Load services from file (fallback)"""
        services = []
        filename = "services.txt"

        try:
            lines = self._read_file(filename)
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
            print(f"AdminModel: Error loading services from file: {e}")

        return services

    def get_all_patients(self) -> List[Dict[str, Any]]:
        """
        Get all patients (users with role='Patient')

        Returns:
            List of patient dictionaries
        """
        users = self.get_all_users()
        patients = [user for user in users if user.get('role') == 'Patient']
        return patients

    def search_users(self, search_text: str) -> List[Dict[str, Any]]:
        """
        Search users by name, email, or role

        Args:
            search_text: Text to search for

        Returns:
            List of matching user dictionaries
        """
        if not search_text:
            return self.get_all_users()

        users = self.get_all_users()
        search_lower = search_text.lower()

        filtered_users = []
        for user in users:
            if (search_lower in user.get('name', '').lower() or
                    search_lower in user.get('email', '').lower() or
                    search_lower in user.get('role', '').lower()):
                filtered_users.append(user)

        return filtered_users

    def search_appointments(self, search_text: str) -> List[Dict[str, Any]]:
        """
        Search appointments by patient, service, dentist, or status

        Args:
            search_text: Text to search for

        Returns:
            List of matching appointment dictionaries
        """
        if not search_text:
            return self.get_all_appointments()

        appointments = self.get_all_appointments()
        search_lower = search_text.lower()

        filtered_appointments = []
        for appointment in appointments:
            if (search_lower in appointment.get('patient', '').lower() or
                    search_lower in appointment.get('service', '').lower() or
                    search_lower in appointment.get('dentist', '').lower() or
                    search_lower in appointment.get('status', '').lower()):
                filtered_appointments.append(appointment)

        return filtered_appointments

    def search_services(self, search_text: str) -> List[Dict[str, Any]]:
        """
        Search services by name, code, or description

        Args:
            search_text: Text to search for

        Returns:
            List of matching service dictionaries
        """
        if not search_text:
            return self.get_all_services()

        services = self.get_all_services()
        search_lower = search_text.lower()

        filtered_services = []
        for service in services:
            if (search_lower in service.get('name', '').lower() or
                    search_lower in service.get('code', '').lower() or
                    search_lower in service.get('description', '').lower()):
                filtered_services.append(service)

        return filtered_services

    def search_patients(self, search_text: str) -> List[Dict[str, Any]]:
        """
        Search patients by name, email, phone, age, or sex

        Args:
            search_text: Text to search for

        Returns:
            List of matching patient dictionaries
        """
        if not search_text:
            return self.get_all_patients()

        patients = self.get_all_patients()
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

    def get_appointments_by_patient(self, patient_email: str) -> List[Dict[str, Any]]:
        """
        Get appointments for a specific patient

        Args:
            patient_email: Email of the patient

        Returns:
            List of appointment dictionaries for the patient
        """
        appointments = self.get_all_appointments()
        return [appt for appt in appointments if appt.get('email') == patient_email]

    def add_activity_log(self, user_name: str, user_role: str, action: str,
                         category: str, details: str = "") -> bool:
        """
        Add a new activity log entry

        Args:
            user_name: Name of the user performing the action
            user_role: Role of the user (Admin/Patient)
            action: Action performed
            category: Category of the action
            details: Additional details

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                # Get user_id if user exists
                user_id = None
                if user_name and user_name != 'Admin' and user_name != 'Unknown':
                    query = "SELECT id FROM users WHERE name = %s LIMIT 1"
                    user = self._execute_query(query, (user_name,), fetch_one=True)
                    if user:
                        user_id = user.get('id')

                query = """
                INSERT INTO activity_logs (user_id, user_name, user_role, action, category, details)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                result = self._execute_query(
                    query,
                    (user_id, user_name, user_role, action, category, details),
                    commit=True, return_last_id=True
                )
                return result is not None

            except Exception as e:
                print(f"AdminModel: Error adding activity log: {e}")
                return False

        # File fallback
        return self._add_activity_log_to_file(user_name, user_role, action, category, details)

    def _add_activity_log_to_file(self, user_name: str, user_role: str, action: str,
                                  category: str, details: str) -> bool:
        """Add activity log to file (fallback)"""
        filename = "activity_logs.txt"

        try:
            # Get next ID
            lines = self._read_file(filename)
            log_id = 100
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 1 and parts[0].isdigit():
                        log_id = max(log_id, int(parts[0]) + 1)

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_line = f"{log_id}|{timestamp}|{user_name}|{user_role}|{action}|{category}|{details}"

            lines.append(log_line)
            return self._write_file(filename, lines)

        except Exception as e:
            print(f"AdminModel: Error adding activity log to file: {e}")
            return False

    def get_activity_logs(self, filters: Dict = None) -> List[Dict[str, Any]]:
        """
        Get activity logs with optional filters

        Args:
            filters: Dict with optional filters (date_start, date_end, user_role, category, search_text)

        Returns:
            List of activity log dictionaries
        """
        if self.is_database_connected():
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

                results = self._execute_query(query, tuple(params) if params else None, fetch_all=True)

                if results:
                    logs = []
                    for row in results:
                        logs.append({
                            'id': row.get('id', 0),
                            'timestamp': str(row.get('timestamp', '')) if row.get('timestamp') else '',
                            'user_name': row.get('user_name', ''),
                            'user_role': row.get('user_role', ''),
                            'action': row.get('action', ''),
                            'category': row.get('category', ''),
                            'details': row.get('details', '')
                        })
                    return logs

            except Exception as e:
                print(f"AdminModel: Error getting filtered logs: {e}")

        # File fallback
        return self._load_activity_logs_from_file()

    def _load_activity_logs_from_file(self) -> List[Dict[str, Any]]:
        """Load activity logs from file (fallback)"""
        logs = []
        filename = "activity_logs.txt"

        try:
            lines = self._read_file(filename)
            for line in lines:
                if line.strip():
                    parts = line.strip().split('|')
                    if len(parts) >= 7:
                        log = {
                            'id': int(parts[0]) if parts[0].isdigit() else 0,
                            'timestamp': parts[1] if len(parts) > 1 else "",
                            'user_name': parts[2] if len(parts) > 2 else "",
                            'user_role': parts[3] if len(parts) > 3 else "",
                            'action': parts[4] if len(parts) > 4 else "",
                            'category': parts[5] if len(parts) > 5 else "",
                            'details': parts[6] if len(parts) > 6 else ""
                        }
                        logs.append(log)
        except Exception as e:
            print(f"AdminModel: Error loading activity logs from file: {e}")

        return logs

    # =========================================================
    # USER MANAGEMENT METHODS
    # =========================================================

    def login_admin(self, email: str, password: str) -> Tuple[bool, Optional[Dict]]:
        """
        Login admin user

        Args:
            email: Admin email
            password: Admin password

        Returns:
            Tuple of (success, user_data or error_message)
        """
        if self.is_database_connected():
            try:
                query = """
                SELECT id, name, email, phone, age, sex, role, created_at
                FROM users 
                WHERE email = %s AND password = %s AND role = 'Admin'
                LIMIT 1
                """
                user = self._execute_query(query, (email, password), fetch_one=True)

                if user:
                    return True, user
                else:
                    return False, "Invalid admin credentials"

            except Exception as e:
                print(f"AdminModel: Error in login_admin: {e}")
                return False, f"Login error: {str(e)}"

        # File fallback
        users = self._load_users_from_file()
        for user in users:
            if user.get('role') == 'Admin' and user.get('email') == email and user.get('password') == password:
                return True, user

        return False, "Invalid admin credentials"

    def login_patient(self, email: str, password: str) -> Tuple[bool, Optional[Dict]]:
        """
        Login patient user

        Args:
            email: Patient email
            password: Patient password

        Returns:
            Tuple of (success, user_data or error_message)
        """
        if self.is_database_connected():
            try:
                query = """
                SELECT id, name, email, phone, age, sex, role, created_at
                FROM users 
                WHERE email = %s AND password = %s AND role = 'Patient'
                LIMIT 1
                """
                user = self._execute_query(query, (email, password), fetch_one=True)

                if user:
                    return True, user
                else:
                    return False, "Invalid email or password"

            except Exception as e:
                print(f"AdminModel: Error in login_patient: {e}")
                return False, f"Login error: {str(e)}"

        # File fallback
        users = self._load_users_from_file()
        for user in users:
            if user.get('role') == 'Patient' and user.get('email') == email and user.get('password') == password:
                return True, user

        return False, "Invalid email or password"

    def register_user(self, user_data: Dict) -> Tuple[bool, Any]:
        """
        Register a new user (patient only)

        Args:
            user_data: Dict with name, email, phone, age, sex, password

        Returns:
            Tuple of (success, user_id or error_message)
        """
        if self.is_database_connected():
            try:
                # Check if email already exists
                check_query = "SELECT id FROM users WHERE email = %s"
                existing = self._execute_query(check_query, (user_data.get('email'),), fetch_one=True)

                if existing:
                    return False, "Email already registered"

                # Insert new user
                query = """
                INSERT INTO users (name, email, phone, age, sex, password, role)
                VALUES (%s, %s, %s, %s, %s, %s, 'Patient')
                """
                user_id = self._execute_query(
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
                    # Log the activity
                    self.add_activity_log(
                        user_data.get('name', 'Unknown'),
                        'Patient',
                        'User Registration',
                        'User Management',
                        f"New patient registered: {user_data.get('name', 'Unknown')}"
                    )
                    return True, user_id
                else:
                    return False, "Failed to register user"

            except Exception as e:
                print(f"AdminModel: Error in register_user: {e}")
                return False, f"Registration error: {str(e)}"

        # File fallback
        return self._register_user_to_file(user_data)

    def _register_user_to_file(self, user_data: Dict) -> Tuple[bool, Any]:
        """Register user to file (fallback)"""
        users = self._load_users_from_file()

        # Check if email exists
        for user in users:
            if user.get('email') == user_data.get('email'):
                return False, "Email already registered"

        # Generate ID
        user_id = 101
        if users:
            max_id = max((user.get('id', 100) for user in users), default=100)
            user_id = max_id + 1

        user_data['id'] = user_id
        user_data['role'] = 'Patient'
        user_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        users.append(user_data)

        # Save to file
        lines = []
        for user in users:
            line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
            line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
            line += f"{user.get('role', 'Patient')}|{user.get('created_at', '')}"
            lines.append(line)

        if self._write_file("users.txt", lines):
            # Log the activity
            self.add_activity_log(
                user_data.get('name', 'Unknown'),
                'Patient',
                'User Registration',
                'User Management',
                f"New patient registered: {user_data.get('name', 'Unknown')}"
            )
            return True, user_id

        return False, "Failed to save user"

    def update_user_profile(self, user_id: int, user_data: Dict) -> bool:
        """
        Update user profile

        Args:
            user_id: ID of the user to update
            user_data: Dict with updated user data

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                query = """
                UPDATE users 
                SET name = %s, email = %s, phone = %s, age = %s, sex = %s
                WHERE id = %s
                """
                result = self._execute_query(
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
                return result is True

            except Exception as e:
                print(f"AdminModel: Error in update_user_profile: {e}")
                return False

        # File fallback
        users = self._load_users_from_file()
        for user in users:
            if user.get('id') == user_id:
                user['name'] = user_data.get('name')
                user['email'] = user_data.get('email')
                user['phone'] = user_data.get('phone')
                user['age'] = user_data.get('age')
                user['sex'] = user_data.get('sex')
                break

        # Save to file
        lines = []
        for user in users:
            line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
            line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
            line += f"{user.get('role', 'Patient')}|{user.get('created_at', '')}"
            lines.append(line)

        return self._write_file("users.txt", lines)

    def delete_user(self, user_id: int) -> bool:
        """
        Delete a user

        Args:
            user_id: ID of the user to delete

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                # Get user info for logging
                query = "SELECT name, email, role FROM users WHERE id = %s"
                user = self._execute_query(query, (user_id,), fetch_one=True)

                if user:
                    # Delete the user
                    delete_query = "DELETE FROM users WHERE id = %s"
                    result = self._execute_query(delete_query, (user_id,), commit=True)

                    if result:
                        # Log the activity
                        self.add_activity_log(
                            user.get('name', 'Unknown'),
                            'Admin' if user.get('role') == 'Admin' else 'Patient',
                            'User Deletion',
                            'User Management',
                            f"User deleted: {user.get('name', 'Unknown')} ({user.get('email', 'Unknown')})"
                        )
                        return True

            except Exception as e:
                print(f"AdminModel: Error in delete_user: {e}")
                return False

        # File fallback
        users = self._load_users_from_file()
        original_count = len(users)
        users = [user for user in users if user.get('id') != user_id]

        if len(users) < original_count:
            lines = []
            for user in users:
                line = f"{user.get('id', 0)}|{user.get('name', '')}|{user.get('email', '')}|{user.get('phone', '')}|"
                line += f"{user.get('age', 'N/A')}|{user.get('sex', '')}|{user.get('password', '')}|"
                line += f"{user.get('role', 'Patient')}|{user.get('created_at', '')}"
                lines.append(line)

            return self._write_file("users.txt", lines)

        return False

    # =========================================================
    # APPOINTMENT MANAGEMENT METHODS
    # =========================================================

    def add_appointment(self, appointment_data: Dict) -> Optional[int]:
        """
        Add a new appointment

        Args:
            appointment_data: Dict with appointment details

        Returns:
            Appointment ID if successful, None otherwise
        """
        if self.is_database_connected():
            try:
                # Get or create dentist
                dentist_name = appointment_data.get('dentist', 'Dr. Emily White')
                dentist_query = "SELECT id FROM dentists WHERE name = %s"
                dentist = self._execute_query(dentist_query, (dentist_name,), fetch_one=True)

                if not dentist:
                    dentist_insert = "INSERT INTO dentists (name) VALUES (%s)"
                    self._execute_query(dentist_insert, (dentist_name,), commit=True)
                    dentist = self._execute_query(dentist_query, (dentist_name,), fetch_one=True)

                dentist_id = dentist['id'] if dentist else 1

                # Get or create service
                service_name = appointment_data.get('service', 'Dental Filling')
                service_query = "SELECT id FROM services WHERE name = %s"
                service = self._execute_query(service_query, (service_name,), fetch_one=True)

                if not service:
                    service_insert = "INSERT INTO services (name, price) VALUES (%s, %s)"
                    cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                    try:
                        cost = float(cost_str)
                    except:
                        cost = 0.0
                    self._execute_query(service_insert, (service_name, cost), commit=True)
                    service = self._execute_query(service_query, (service_name,), fetch_one=True)

                service_id = service['id'] if service else 1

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
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                # Parse time
                time_str = appointment_data.get('time', '')
                try:
                    if 'AM' in time_str.upper() or 'PM' in time_str.upper():
                        time_obj = datetime.strptime(time_str, "%I:%M %p")
                    else:
                        time_obj = datetime.strptime(time_str, "%H:%M")
                except:
                    time_obj = datetime.strptime("09:00 AM", "%I:%M %p")

                query = """
                INSERT INTO appointments 
                (patient_id, patient_name, patient_email, appointment_date, appointment_time, 
                 dentist_id, service_id, cost, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                appointment_id = self._execute_query(
                    query,
                    (
                        1,  # Default patient ID
                        appointment_data.get('patient'),
                        appointment_data.get('email'),
                        date_obj.date(),
                        time_obj.time(),
                        dentist_id,
                        service_id,
                        cost,
                        appointment_data.get('status', 'Confirmed')
                    ),
                    commit=True, return_last_id=True
                )

                if appointment_id:
                    # Log the activity
                    self.add_activity_log(
                        appointment_data.get('patient', 'Unknown'),
                        'Patient',
                        'Appointment Booking',
                        'Appointments',
                        f"New appointment booked: {appointment_data.get('service', 'Unknown')}"
                    )
                    return appointment_id

            except Exception as e:
                print(f"AdminModel: Error in add_appointment: {e}")
                return None

        # File fallback
        return self._add_appointment_to_file(appointment_data)

    def _add_appointment_to_file(self, appointment_data: Dict) -> Optional[int]:
        """Add appointment to file (fallback)"""
        appointments = self._load_appointments_from_file()

        # Generate ID
        appointment_id = 100
        if appointments:
            max_id = max((appt.get('id', 99) for appt in appointments), default=99)
            appointment_id = max_id + 1

        appointment_data['id'] = appointment_id
        appointment_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if 'status' not in appointment_data:
            appointment_data['status'] = 'Confirmed'

        appointment_data['date'] = str(appointment_data.get('date', ''))
        appointments.append(appointment_data)

        # Save to file
        lines = []
        for appt in appointments:
            line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
            line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
            line += f"{appt.get('cost', '')}|{appt.get('status', 'Confirmed')}|{appt.get('created_at', '')}"
            lines.append(line)

        if self._write_file("appointments.txt", lines):
            # Log the activity
            self.add_activity_log(
                appointment_data.get('patient', 'Unknown'),
                'Patient',
                'Appointment Booking',
                'Appointments',
                f"New appointment booked: {appointment_data.get('service', 'Unknown')}"
            )
            return appointment_id

        return None

    def update_appointment(self, appointment_id: int, appointment_data: Dict) -> bool:
        """
        Update an existing appointment

        Args:
            appointment_id: ID of the appointment to update
            appointment_data: Dict with updated appointment data

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                query = """
                UPDATE appointments 
                SET patient_name = %s, patient_email = %s, appointment_date = %s, 
                    appointment_time = %s, cost = %s, status = %s
                WHERE id = %s
                """

                # Parse date
                date_str = appointment_data.get('date', '')
                date_obj = datetime.now()
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except:
                    try:
                        date_obj = datetime.strptime(date_str, "%m/%d/%Y")
                    except:
                        date_obj = datetime.now()

                # Parse cost
                cost_str = appointment_data.get('cost', '0').replace('₱', '').replace(',', '').strip()
                try:
                    cost = float(cost_str)
                except:
                    cost = 0.0

                result = self._execute_query(
                    query,
                    (
                        appointment_data.get('patient'),
                        appointment_data.get('email'),
                        date_obj.date(),
                        appointment_data.get('time', '09:00'),
                        cost,
                        appointment_data.get('status', 'Confirmed'),
                        appointment_id
                    ),
                    commit=True
                )

                if result:
                    # Log the activity
                    self.add_activity_log(
                        appointment_data.get('patient', 'Unknown'),
                        'Patient',
                        'Appointment Update',
                        'Appointments',
                        f"Appointment updated (ID: {appointment_id})"
                    )
                    return True

            except Exception as e:
                print(f"AdminModel: Error in update_appointment: {e}")
                return False

        # File fallback
        appointments = self._load_appointments_from_file()
        for i, appt in enumerate(appointments):
            if appt.get('id') == appointment_id:
                appointments[i] = {
                    'id': appointment_id,
                    'patient': appointment_data.get('patient', appt.get('patient')),
                    'email': appointment_data.get('email', appt.get('email')),
                    'date': appointment_data.get('date', appt.get('date')),
                    'time': appointment_data.get('time', appt.get('time')),
                    'dentist': appointment_data.get('dentist', appt.get('dentist')),
                    'service': appointment_data.get('service', appt.get('service')),
                    'cost': appointment_data.get('cost', appt.get('cost')),
                    'status': appointment_data.get('status', appt.get('status')),
                    'created_at': appt.get('created_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                }
                break

        # Save to file
        lines = []
        for appt in appointments:
            line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
            line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
            line += f"{appt.get('cost', '')}|{appt.get('status', 'Confirmed')}|{appt.get('created_at', '')}"
            lines.append(line)

        return self._write_file("appointments.txt", lines)

    def cancel_appointment(self, appointment_id: int) -> bool:
        """
        Cancel an appointment by ID

        Args:
            appointment_id: ID of the appointment to cancel

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                query = "SELECT patient_name, service FROM appointments WHERE id = %s"
                appointment = self._execute_query(query, (appointment_id,), fetch_one=True)

                if appointment:
                    update_query = "UPDATE appointments SET status = 'Cancelled' WHERE id = %s"
                    result = self._execute_query(update_query, (appointment_id,), commit=True)

                    if result:
                        # Log the activity
                        self.add_activity_log(
                            appointment.get('patient_name', 'Unknown'),
                            'Patient',
                            'Appointment Cancellation',
                            'Appointments',
                            f"Appointment cancelled: {appointment.get('service', 'Unknown')}"
                        )
                        return True

            except Exception as e:
                print(f"AdminModel: Error in cancel_appointment: {e}")
                return False

        # File fallback
        appointments = self._load_appointments_from_file()
        for appt in appointments:
            if appt.get('id') == appointment_id:
                appt['status'] = 'Cancelled'
                break

        # Save to file
        lines = []
        for appt in appointments:
            line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
            line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
            line += f"{appt.get('cost', '')}|{appt.get('status', 'Confirmed')}|{appt.get('created_at', '')}"
            lines.append(line)

        return self._write_file("appointments.txt", lines)

    def delete_appointment(self, appointment_id: int) -> bool:
        """
        Permanently delete an appointment

        Args:
            appointment_id: ID of the appointment to delete

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                # Get appointment info for logging
                query = "SELECT patient_name, service FROM appointments WHERE id = %s"
                appointment = self._execute_query(query, (appointment_id,), fetch_one=True)

                if appointment:
                    # Delete the appointment
                    delete_query = "DELETE FROM appointments WHERE id = %s"
                    result = self._execute_query(delete_query, (appointment_id,), commit=True)

                    if result:
                        # Log the activity
                        self.add_activity_log(
                            appointment.get('patient_name', 'Unknown'),
                            'Patient',
                            'Appointment Deletion',
                            'Appointments',
                            f"Appointment permanently deleted: {appointment.get('service', 'Unknown')}"
                        )
                        return True

            except Exception as e:
                print(f"AdminModel: Error in delete_appointment: {e}")
                return False

        # File fallback
        appointments = self._load_appointments_from_file()
        original_count = len(appointments)
        appointments = [appt for appt in appointments if appt.get('id') != appointment_id]

        if len(appointments) < original_count:
            lines = []
            for appt in appointments:
                line = f"{appt.get('id', 0)}|{appt.get('patient', '')}|{appt.get('email', '')}|{appt.get('date', '')}|"
                line += f"{appt.get('time', '')}|{appt.get('dentist', '')}|{appt.get('service', '')}|"
                line += f"{appt.get('cost', '')}|{appt.get('status', 'Confirmed')}|{appt.get('created_at', '')}"
                lines.append(line)

            return self._write_file("appointments.txt", lines)

        return False

    # =========================================================
    # SERVICES MANAGEMENT METHODS
    # =========================================================

    def add_service(self, service_data: Dict) -> Optional[int]:
        """
        Add a new service

        Args:
            service_data: Dict with service details (code, name, description, price)

        Returns:
            Service ID if successful, None otherwise
        """
        if self.is_database_connected():
            try:
                # Parse price
                price_str = service_data.get('price', '0').replace('₱', '').replace(',', '').strip()
                try:
                    price = float(price_str)
                except:
                    price = 0.0

                query = """
                INSERT INTO services (code, name, description, price)
                VALUES (%s, %s, %s, %s)
                """
                service_id = self._execute_query(
                    query,
                    (
                        service_data.get('code'),
                        service_data.get('name'),
                        service_data.get('description'),
                        price
                    ),
                    commit=True, return_last_id=True
                )

                if service_id:
                    # Log the activity
                    self.add_activity_log(
                        'Admin',
                        'Admin',
                        'Service Addition',
                        'Services',
                        f"New service added: {service_data.get('name', 'Unknown')}"
                    )
                    return service_id

            except Exception as e:
                print(f"AdminModel: Error in add_service: {e}")
                return None

        # File fallback
        return self._add_service_to_file(service_data)

    def _add_service_to_file(self, service_data: Dict) -> Optional[int]:
        """Add service to file (fallback)"""
        services = self._load_services_from_file()

        # Generate ID
        service_id = 115
        if services:
            max_id = max((s.get('id', 114) for s in services), default=114)
            service_id = max_id + 1

        service_data['id'] = service_id
        if not service_data.get('price', '').startswith('₱'):
            service_data['price'] = f"₱{service_data.get('price', '0.00')}"

        services.append(service_data)

        # Save to file
        lines = []
        for service in services:
            line = f"{service.get('id', 0)}|{service.get('code', '')}|{service.get('name', '')}|"
            line += f"{service.get('description', '')}|{service.get('price', '')}"
            lines.append(line)

        if self._write_file("services.txt", lines):
            # Log the activity
            self.add_activity_log(
                'Admin',
                'Admin',
                'Service Addition',
                'Services',
                f"New service added: {service_data.get('name', 'Unknown')}"
            )
            return service_id

        return None

    def update_service(self, service_id: int, service_data: Dict) -> bool:
        """
        Update an existing service

        Args:
            service_id: ID of the service to update
            service_data: Dict with updated service data

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                # Parse price
                price_str = service_data.get('price', '0').replace('₱', '').replace(',', '').strip()
                try:
                    price = float(price_str)
                except:
                    price = 0.0

                query = """
                UPDATE services 
                SET code = %s, name = %s, description = %s, price = %s
                WHERE id = %s
                """
                result = self._execute_query(
                    query,
                    (
                        service_data.get('code'),
                        service_data.get('name'),
                        service_data.get('description'),
                        price,
                        service_id
                    ),
                    commit=True
                )

                if result:
                    # Log the activity
                    self.add_activity_log(
                        'Admin',
                        'Admin',
                        'Service Update',
                        'Services',
                        f"Service updated: {service_data.get('name', 'Unknown')}"
                    )
                    return True

            except Exception as e:
                print(f"AdminModel: Error in update_service: {e}")
                return False

        # File fallback
        services = self._load_services_from_file()
        for i, service in enumerate(services):
            if service.get('id') == service_id:
                services[i] = {
                    'id': service_id,
                    'code': service_data.get('code', service.get('code')),
                    'name': service_data.get('name', service.get('name')),
                    'description': service_data.get('description', service.get('description')),
                    'price': service_data.get('price', service.get('price'))
                }
                break

        # Save to file
        lines = []
        for service in services:
            line = f"{service.get('id', 0)}|{service.get('code', '')}|{service.get('name', '')}|"
            line += f"{service.get('description', '')}|{service.get('price', '')}"
            lines.append(line)

        return self._write_file("services.txt", lines)

    def delete_service(self, service_id: int) -> bool:
        """
        Delete a service

        Args:
            service_id: ID of the service to delete

        Returns:
            True if successful, False otherwise
        """
        if self.is_database_connected():
            try:
                # Get service info for logging
                query = "SELECT name, code FROM services WHERE id = %s"
                service = self._execute_query(query, (service_id,), fetch_one=True)

                if service:
                    # Delete the service
                    delete_query = "DELETE FROM services WHERE id = %s"
                    result = self._execute_query(delete_query, (service_id,), commit=True)

                    if result:
                        # Log the activity
                        self.add_activity_log(
                            'Admin',
                            'Admin',
                            'Service Deletion',
                            'Services',
                            f"Service deleted: {service.get('name', 'Unknown')}"
                        )
                        return True

            except Exception as e:
                print(f"AdminModel: Error in delete_service: {e}")
                return False

        # File fallback
        services = self._load_services_from_file()
        original_count = len(services)
        services = [service for service in services if service.get('id') != service_id]

        if len(services) < original_count:
            lines = []
            for service in services:
                line = f"{service.get('id', 0)}|{service.get('code', '')}|{service.get('name', '')}|"
                line += f"{service.get('description', '')}|{service.get('price', '')}"
                lines.append(line)

            return self._write_file("services.txt", lines)

        return False

    def get_all_dentists(self) -> List[Dict[str, Any]]:
        """
        Get all dentists

        Returns:
            List of dentist dictionaries
        """
        dentists = []

        if self.is_database_connected():
            try:
                query = """
                SELECT id, name, specialty, is_active
                FROM dentists 
                WHERE is_active = TRUE
                ORDER BY name
                """
                results = self._execute_query(query, fetch_all=True)

                if results:
                    for row in results:
                        dentists.append({
                            'id': row.get('id', 0),
                            'name': row.get('name', ''),
                            'specialty': row.get('specialty', ''),
                            'is_active': row.get('is_active', True)
                        })

                print(f"AdminModel: Loaded {len(dentists)} dentists")

            except Exception as e:
                print(f"AdminModel: Error in get_all_dentists: {e}")

        # Return default dentists if none found
        if not dentists:
            dentists = [
                {'id': 1, 'name': 'Dr. Emily White', 'specialty': 'General Dentistry', 'is_active': True},
                {'id': 2, 'name': 'Dr. James Smith', 'specialty': 'Orthodontics', 'is_active': True},
                {'id': 3, 'name': 'Dr. Sarah Johnson', 'specialty': 'Pediatric Dentistry', 'is_active': True},
                {'id': 4, 'name': 'Dr. Michael Brown', 'specialty': 'Oral Surgery', 'is_active': True}
            ]

        return dentists

    # =========================================================
    # HELPER METHODS
    # =========================================================

    def get_service_by_name(self, service_name: str) -> Optional[Dict[str, Any]]:
        """
        Get service details by name

        Args:
            service_name: Name of the service

        Returns:
            Service dictionary or None if not found
        """
        services = self.get_all_services()
        for service in services:
            if service.get('name') == service_name:
                return service
        return None

    def get_patient_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """F
        Get patient details by email

        Args:
            email: Email of the patient

        Returns:
            Patient dictionary or None if not found
        """
        patients = self.get_all_patients()
        for patient in patients:
            if patient.get('email') == email:
                return patient
        return None

    def close_connection(self):
        """Close database connection if using direct connection"""
        # DatabaseConnection from data_managers handles connection pooling
        # No need to close here
        print("AdminModel: Cleanup complete")