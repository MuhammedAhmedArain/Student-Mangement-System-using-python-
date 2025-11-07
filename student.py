import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# --- Configuration and Data Persistence ---

DATA_FILE = 'student_data.json'

def load_data():
    """Loads all application data from the JSON file."""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            messagebox.showwarning("Data Load Error", "Could not decode existing data file. Starting with new data.")
            return {
                "students": [],
                "attendance": [],
                "grades": [],
                "fees": []
            }
    return {
        "students": [],
        "attendance": [],
        "grades": [],
        "fees": []
    }

def save_data(data):
    """Saves all application data to the JSON file."""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except IOError as e:
        messagebox.showerror("Save Error", f"Could not save data to file: {e}")

# --- Main Application Class ---

class SMSApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Student Management System")
        self.geometry("1000x700")
        self.data = load_data()
        self.student_id_counter = self._get_next_student_id()
        
        # New variable to hold status variables for the current attendance session
        self.current_day_attendance_vars = {} 

        # Main container to hold either the login screen or the main app
        self.container = ttk.Frame(self)
        self.container.pack(fill='both', expand=True)

        self.login_frame = None
        self.main_app_frame = None

        self._configure_styles()
        
        # Start with the login screen
        self._create_login_ui()

    def _get_next_student_id(self):
        """Calculates the next available student ID."""
        if not self.data['students']:
            return 1001
        return max(s['id'] for s in self.data['students']) + 1

    def _configure_styles(self):
        """Configures the visual styles for Tkinter widgets."""
        style = ttk.Style(self)
        style.theme_use('clam') # Use 'clam' theme as a base for modern look

        # Set main colors
        primary = '#4A90E2' # Blue
        secondary = '#E6E6FA' # Light Lavender
        bg_color = '#FFFFFF' # White

        self.configure(bg=bg_color)
        style.configure('.', font=('Inter', 10), background=bg_color, foreground='#333333')
        style.configure('TNotebook', background=bg_color, borderwidth=0)
        style.map('TNotebook.Tab', background=[('selected', primary)], foreground=[('selected', 'white')])

        style.configure('TFrame', background=bg_color)
        style.configure('TLabel', background=bg_color, foreground='#333333')
        style.configure('TButton', foreground='white', background=primary, font=('Inter', 10, 'bold'), borderwidth=0)
        style.map('TButton', background=[('active', '#3C70B2')]) # Darker blue on hover

        style.configure('TEntry', fieldbackground='white', foreground='#333333', borderwidth=1, relief="flat", padding=5)
        
        # Custom style for the centered login card
        style.configure('Login.TFrame', background='#F0F8FF', borderwidth=1, relief='solid')
        
        # Treeview style for tables
        style.configure("Treeview.Heading", font=('Inter', 10, 'bold'), background=primary, foreground='white')
        style.configure("Treeview", font=('Inter', 10), rowheight=25, fieldbackground=secondary, background=secondary)
        style.map('Treeview', background=[('selected', primary)])


    def _create_login_ui(self):
        """Creates and centers the login interface."""
        self.login_frame = ttk.Frame(self.container)
        self.login_frame.pack(expand=True, fill='both')
        self.login_frame.grid_rowconfigure(0, weight=1)
        self.login_frame.grid_columnconfigure(0, weight=1)
        
        # Login Card (centered)
        login_card = ttk.Frame(self.login_frame, padding="30", style='Login.TFrame')
        login_card.grid(row=0, column=0, padx=10, pady=10)
        login_card.columnconfigure(1, weight=1)
        
        # Title (Updated as requested)
        ttk.Label(login_card, text="Welcome to my Student Management System", font=('Inter', 18, 'bold'), anchor='center', foreground='#3C70B2').grid(row=0, column=0, columnspan=2, pady=(0, 25))
        
        # Username
        ttk.Label(login_card, text="Admin Name:", font=('Inter', 10, 'bold')).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.login_username_entry = ttk.Entry(login_card, width=30)
        self.login_username_entry.insert(0, "Admin")
        self.login_username_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Password
        ttk.Label(login_card, text="Password:", font=('Inter', 10, 'bold')).grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.login_password_entry = ttk.Entry(login_card, show='*', width=30)
        self.login_password_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Bind <Return> key to login attempt
        self.login_password_entry.bind('<Return>', lambda event=None: self._attempt_login())
        
        # Login Button
        ttk.Button(login_card, text="Login to System", command=self._attempt_login, style='TButton').grid(row=3, column=0, columnspan=2, pady=25, sticky='ew')

    def _attempt_login(self):
        """Checks credentials and loads the main app if successful."""
        username = self.login_username_entry.get().strip()
        password = self.login_password_entry.get().strip()
        
        # Hardcoded Credentials
        if username == "Admin" and password == "1234":
            self.login_frame.destroy()
            self._create_main_app_content()
        else:
            messagebox.showerror("Login Failed", "Invalid Admin Name or Password.")
            self.login_password_entry.delete(0, tk.END)

    def _logout(self):
        """Destroys the main application interface and returns to the login screen."""
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            # Destroy the main application content frame
            self.main_app_frame.destroy()
            self.main_app_frame = None
            
            # Clear any temporary state
            self.current_day_attendance_vars.clear() 
            
            # Recreate the login interface
            self._create_login_ui()

    def _create_main_app_content(self):
        """Sets up the main notebook (tabbed interface) after successful login."""
        self.main_app_frame = ttk.Frame(self.container)
        self.main_app_frame.pack(expand=True, fill='both')
        
        # --- Control Panel for Title and Logout ---
        control_panel = ttk.Frame(self.main_app_frame, padding="10 10 10 0")
        control_panel.pack(fill='x', padx=10)
        control_panel.grid_columnconfigure(0, weight=1) # Title column
        control_panel.grid_columnconfigure(1, weight=0) # Button column

        # Title Label (Updated as requested)
        ttk.Label(control_panel, text="Student Management System", font=('Inter', 14, 'bold'), foreground='#4A90E2').grid(row=0, column=0, sticky='w')
        
        # Logout Button
        ttk.Button(control_panel, text="Logout 🚪", command=self._logout, style='TButton').grid(row=0, column=1, sticky='e')
        # ---------------------------------------------

        self.notebook = ttk.Notebook(self.main_app_frame)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # Create main tabs
        self.create_student_tab()
        self.create_attendance_tab()
        self.create_grades_tab()
        self.create_fees_tab()

    # --- Student Management Tab ---

    def create_student_tab(self):
        """Creates the frame and widgets for Student management."""
        frame = ttk.Frame(self.notebook, padding="15 15 15 15")
        self.notebook.add(frame, text=' 👨‍🎓 Students ')

        # Configure grid for the student tab
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=3)

        # 1. Add Student Section (Left)
        add_frame = ttk.LabelFrame(frame, text=" Add New Student ", padding="15 15 15 15")
        add_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')
        add_frame.columnconfigure(1, weight=1)

        # Input fields
        self.s_name = self.create_input(add_frame, "Name:", 0)
        self.s_dob = self.create_input(add_frame, "D.O.B (YYYY-MM-DD):", 1)
        self.s_contact = self.create_input(add_frame, "Contact:", 2)
        
        ttk.Button(add_frame, text="Add Student", command=self.add_student_record, style='TButton').grid(row=3, column=0, columnspan=2, pady=15, sticky='ew')

        # 2. View Students Section (Right)
        view_frame = ttk.LabelFrame(frame, text=" View All Students ", padding="15 15 15 15")
        view_frame.grid(row=0, column=1, padx=10, pady=10, sticky='nsew')
        view_frame.rowconfigure(0, weight=1)
        view_frame.columnconfigure(0, weight=1)

        self.student_tree = self.create_treeview(view_frame, 
            cols=('ID', 'Name', 'DOB', 'Contact'),
            headings={'ID': 'Student ID', 'Name': 'Full Name', 'DOB': 'Date of Birth', 'Contact': 'Contact Info'}
        )
        self.student_tree.grid(row=0, column=0, sticky='nsew')
        
        # --- Specific Column Configuration for Students Tab ---
        self.student_tree.column('ID', width=70, minwidth=50)
        self.student_tree.column('Name', width=200, minwidth=150)
        self.student_tree.column('DOB', width=120, minwidth=100)
        self.student_tree.column('Contact', width=150, minwidth=100)
        # -----------------------------------------------------

        # Scrollbar for student tree
        vsb = ttk.Scrollbar(view_frame, orient="vertical", command=self.student_tree.yview)
        vsb.grid(row=0, column=1, sticky='ns')
        self.student_tree.configure(yscrollcommand=vsb.set)

        self.load_student_data_to_tree()

    def create_input(self, parent, label_text, row):
        """Helper to create Label and Entry field pairs."""
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky='w', pady=5, padx=5)
        entry = ttk.Entry(parent)
        entry.grid(row=row, column=1, sticky='ew', pady=5, padx=5)
        return entry

    def create_treeview(self, parent, cols, headings):
        """
        Helper to create a configured Treeview widget.
        NOTE: This function now only sets headings and text alignment.
        Specific column widths must be set in the calling function.
        """
        tree = ttk.Treeview(parent, columns=cols, show='headings')
        for col in cols:
            tree.heading(col, text=headings[col])
            tree.column(col, anchor='center')
        return tree

    def load_student_data_to_tree(self):
        """Loads student data from self.data into the Treeview."""
        self.student_tree.delete(*self.student_tree.get_children())
        for s in sorted(self.data['students'], key=lambda x: x['id']):
            self.student_tree.insert('', 'end', values=(s['id'], s['name'], s['dob'], s['contact']))

    def add_student_record(self):
        """Handles the logic for adding a new student."""
        name = self.s_name.get().strip()
        dob = self.s_dob.get().strip()
        contact = self.s_contact.get().strip()

        if not name or not dob:
            messagebox.showerror("Input Error", "Name and Date of Birth are required.")
            return

        try:
            # Simple date validation (YYYY-MM-DD format)
            datetime.strptime(dob, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Input Error", "Date of Birth must be in YYYY-MM-DD format.")
            return

        new_student = {
            "id": self.student_id_counter,
            "name": name,
            "dob": dob,
            "contact": contact
        }

        self.data['students'].append(new_student)
        self.student_id_counter += 1
        save_data(self.data)
        
        self.load_student_data_to_tree()
        self.s_name.delete(0, tk.END)
        self.s_dob.delete(0, tk.END)
        self.s_contact.delete(0, tk.END)
        messagebox.showinfo("Success", f"Student {name} added with ID: {new_student['id']}")

    # --- Attendance Tab ---

    def create_attendance_tab(self):
        """Creates the frame and widgets for Attendance management."""
        frame = ttk.Frame(self.notebook, padding="15 15 15 15")
        self.notebook.add(frame, text=' 📅 Attendance ')
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1) # Row 2 holds the View Treeview

        # 1. Date Controls Frame (Row 0)
        date_control_frame = ttk.Frame(frame)
        date_control_frame.grid(row=0, column=0, pady=10, sticky='nw')
        
        # Date Input
        ttk.Label(date_control_frame, text="Attendance Date (YYYY-MM-DD):", font=('Inter', 10, 'bold')).pack(side='left', padx=5, pady=5)
        self.a_date = ttk.Entry(date_control_frame, width=15)
        self.a_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.a_date.pack(side='left', padx=10, pady=5)

        ttk.Button(date_control_frame, text="Fetch Students for Date", command=self.fetch_students_for_attendance, style='TButton').pack(side='left', padx=15, pady=5)
        ttk.Button(date_control_frame, text="View Records for Current Date", command=lambda: self.view_attendance_by_date(), style='TButton').pack(side='left', padx=5, pady=5)
        
        # 2. Dynamic Marking Frame (Row 1)
        # This frame will be populated with student list and save button dynamically
        self.marking_outer_frame = ttk.LabelFrame(frame, text=" Mark Attendance ", padding="10")
        self.marking_outer_frame.grid(row=1, column=0, sticky='ew', pady=10)
        self.marking_outer_frame.columnconfigure(0, weight=1)

        # 3. Attendance Treeview (Row 2)
        attendance_view_frame = ttk.LabelFrame(frame, text=" Attendance Records ", padding="10")
        attendance_view_frame.grid(row=2, column=0, sticky='nsew', pady=10)
        attendance_view_frame.rowconfigure(0, weight=1)
        attendance_view_frame.columnconfigure(0, weight=1)
        
        self.attendance_tree = self.create_treeview(attendance_view_frame, 
            cols=('ID', 'Name', 'Date', 'Status'),
            headings={'ID': 'Student ID', 'Name': 'Student Name', 'Date': 'Date', 'Status': 'Status'}
        )
        self.attendance_tree.grid(row=0, column=0, sticky='nsew')
        
        # --- Specific Column Configuration for Attendance Tab ---
        self.attendance_tree.column('ID', width=80)
        self.attendance_tree.column('Name', width=200)
        self.attendance_tree.column('Date', width=120)
        self.attendance_tree.column('Status', width=100)
        # --------------------------------------------------------

        vsb_a = ttk.Scrollbar(attendance_view_frame, orient="vertical", command=self.attendance_tree.yview)
        vsb_a.grid(row=0, column=1, sticky='ns')
        self.attendance_tree.configure(yscrollcommand=vsb_a.set)
        
        # Load attendance for today by default
        self.view_attendance_by_date()

    def clear_frame(self, frame):
        """Destroys all widgets in a frame."""
        for widget in frame.winfo_children():
            widget.destroy()

    def fetch_students_for_attendance(self):
        """Loads all students and prepares the UI for marking attendance for the selected date."""
        date_str = self.a_date.get().strip()
        
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Input Error", "Invalid Date format (use YYYY-MM-DD).")
            return
            
        if not self.data['students']:
            messagebox.showinfo("No Students", "Please add students first in the 'Students' tab.")
            return

        # 1. Clear the marking frame
        self.clear_frame(self.marking_outer_frame)
        self.current_day_attendance_vars.clear()
        
        # Create an inner frame for scrollability
        marking_canvas = tk.Canvas(self.marking_outer_frame, borderwidth=0, background='#FFFFFF')
        marking_canvas.pack(side="left", fill="both", expand=True)
        
        vsb = ttk.Scrollbar(self.marking_outer_frame, orient="vertical", command=marking_canvas.yview)
        vsb.pack(side="right", fill="y")
        marking_canvas.configure(yscrollcommand=vsb.set)
        
        self.student_list_frame = ttk.Frame(marking_canvas, padding="10", style='TFrame')
        marking_canvas.create_window((0, 0), window=self.student_list_frame, anchor="nw")
        
        self.student_list_frame.bind(
            "<Configure>",
            lambda e: marking_canvas.configure(scrollregion=marking_canvas.bbox("all"), width=self.marking_outer_frame.winfo_width() - 30)
        )
        self.student_list_frame.columnconfigure(1, weight=1) # Student Name column

        # Get existing attendance for pre-filling statuses
        existing_attendance = {
            a['student_id']: a['status'] 
            for a in self.data['attendance'] if a['date'] == date_str
        }

        # 2. Populate the student list
        ttk.Label(self.student_list_frame, text="Student Name", font=('Inter', 10, 'bold')).grid(row=0, column=1, sticky='w', padx=10, pady=5)
        ttk.Label(self.student_list_frame, text="Status", font=('Inter', 10, 'bold')).grid(row=0, column=2, sticky='w', padx=10, pady=5)
        ttk.Separator(self.student_list_frame, orient='horizontal').grid(row=1, column=0, columnspan=3, sticky='ew')

        row = 2
        for student in sorted(self.data['students'], key=lambda s: s['id']):
            s_id = student['id']
            
            # ID Label
            ttk.Label(self.student_list_frame, text=s_id, width=8).grid(row=row, column=0, sticky='w', padx=5, pady=3)
            # Name Label
            ttk.Label(self.student_list_frame, text=student['name']).grid(row=row, column=1, sticky='w', padx=5, pady=3)
            
            # Status Combobox
            status_var = tk.StringVar(self)
            initial_status = existing_attendance.get(s_id, 'Absent')
            status_var.set(initial_status)
            self.current_day_attendance_vars[s_id] = status_var # Store the variable for saving
            
            status_combo = ttk.Combobox(self.student_list_frame, textvariable=status_var, 
                                        values=['Present', 'Absent'], state='readonly', width=10)
            status_combo.grid(row=row, column=2, sticky='w', padx=10, pady=3)
            
            row += 1

        # 3. Add Save Button
        ttk.Separator(self.student_list_frame, orient='horizontal').grid(row=row, column=0, columnspan=3, sticky='ew', pady=5)
        row += 1
        ttk.Button(self.student_list_frame, text="Save Day's Attendance", command=self.save_day_attendance, style='TButton').grid(row=row, column=0, columnspan=3, pady=10, sticky='ew', padx=5)
        
        self.marking_outer_frame.update_idletasks() # Ensure sizes are calculated

    def save_day_attendance(self):
        """Saves all marked attendance records for the currently loaded date."""
        if not self.current_day_attendance_vars:
            messagebox.showwarning("Warning", "No students loaded for attendance marking.")
            return

        date_str = self.a_date.get().strip()
        updated_count = 0
        added_count = 0
        
        # Iterate over the Tkinter variables holding the status for each student
        for student_id, status_var in self.current_day_attendance_vars.items():
            status = status_var.get()
            
            # Check if record already exists for this student on this date
            record_found = False
            for record in self.data['attendance']:
                if record['student_id'] == student_id and record['date'] == date_str:
                    # Update existing record if status changed
                    if record['status'] != status:
                        record['status'] = status
                        updated_count += 1
                    record_found = True
                    break

            # If no existing record, append a new one
            if not record_found:
                self.data['attendance'].append({
                    "student_id": student_id,
                    "date": date_str,
                    "status": status
                })
                added_count += 1

        save_data(self.data)
        self.view_attendance_by_date(date_str) # Refresh view
        
        self.current_day_attendance_vars.clear()
        self.clear_frame(self.marking_outer_frame) # Clear the marking list after saving

        messagebox.showinfo("Success", 
                            f"Attendance saved for {date_str}.\n"
                            f"Added: {added_count}, Updated: {updated_count}.")


    def view_attendance_by_date(self, date_filter=None):
        """Displays attendance records for a specified date or the one in the entry field."""
        date_str = date_filter if date_filter else self.a_date.get().strip()
        
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Input Error", "Invalid Date format (use YYYY-MM-DD).")
            return

        self.attendance_tree.delete(*self.attendance_tree.get_children())
        
        filtered_records = [a for a in self.data['attendance'] if a['date'] == date_str]
        
        if not filtered_records:
            self.attendance_tree.insert('', 'end', values=('', f'No records found for {date_str}.', '', ''), tags=('empty',))
            return

        # Map student IDs to names for display
        student_map = {s['id']: s['name'] for s in self.data['students']}
        
        for record in filtered_records:
            student_name = student_map.get(record['student_id'], 'UNKNOWN')
            self.attendance_tree.insert('', 'end', values=(
                record['student_id'],
                student_name,
                record['date'],
                record['status']
            ))

    # --- Grades Tab ---

    def create_grades_tab(self):
        """Creates the frame and widgets for Grades management."""
        frame = ttk.Frame(self.notebook, padding="15 15 15 15")
        self.notebook.add(frame, text=' 📝 Grades & Report ')
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=3)

        # 1. Add Grade Section (Left)
        add_frame = ttk.LabelFrame(frame, text=" Save Student Grade ", padding="15 15 15 15")
        add_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')
        add_frame.columnconfigure(1, weight=1)

        self.g_id = self.create_input(add_frame, "Student ID:", 0)
        self.g_subject = self.create_input(add_frame, "Subject:", 1)
        self.g_score = self.create_input(add_frame, "Score (%):", 2)
        
        ttk.Button(add_frame, text="Save Grade", command=self.save_grade, style='TButton').grid(row=3, column=0, columnspan=2, pady=15, sticky='ew')
        ttk.Button(add_frame, text="Generate Grade Report", command=self.generate_grade_report, style='TButton').grid(row=4, column=0, columnspan=2, pady=5, sticky='ew')


        # 2. View Grades Section (Right)
        view_frame = ttk.LabelFrame(frame, text=" View Grades ", padding="15 15 15 15")
        view_frame.grid(row=0, column=1, padx=10, pady=10, sticky='nsew')
        view_frame.rowconfigure(0, weight=1)
        view_frame.columnconfigure(0, weight=1)
        
        self.grades_tree = self.create_treeview(view_frame, 
            cols=('ID', 'Name', 'Subject', 'Score', 'Date'),
            headings={'ID': 'Student ID', 'Name': 'Student Name', 'Subject': 'Subject', 'Score': 'Score (%)', 'Date': 'Date Recorded'}
        )
        self.grades_tree.grid(row=0, column=0, sticky='nsew')
        
        # --- Specific Column Configuration for Grades Tab ---
        self.grades_tree.column('ID', width=70)
        self.grades_tree.column('Name', width=150)
        self.grades_tree.column('Subject', width=120)
        self.grades_tree.column('Score', width=80)
        self.grades_tree.column('Date', width=120)
        # -----------------------------------------------------

        vsb_g = ttk.Scrollbar(view_frame, orient="vertical", command=self.grades_tree.yview)
        vsb_g.grid(row=0, column=1, sticky='ns')
        self.grades_tree.configure(yscrollcommand=vsb_g.set)

        self.load_grade_data_to_tree()

    def load_grade_data_to_tree(self):
        """Loads grade data into the Treeview."""
        self.grades_tree.delete(*self.grades_tree.get_children())
        student_map = {s['id']: s['name'] for s in self.data['students']}
        
        for g in sorted(self.data['grades'], key=lambda x: (x['student_id'], x['date'])):
            student_name = student_map.get(g['student_id'], 'UNKNOWN')
            self.grades_tree.insert('', 'end', values=(
                g['student_id'],
                student_name,
                g['subject'],
                g['score'],
                g.get('date', 'N/A') # Use .get for backward compatibility with old data
            ))

    def save_grade(self):
        """Saves a new grade record."""
        try:
            student_id = int(self.g_id.get().strip())
            subject = self.g_subject.get().strip()
            score = float(self.g_score.get().strip())
            date_recorded = datetime.now().strftime('%Y-%m-%d')
            
            # Validation
            if not subject or not (0 <= score <= 100):
                messagebox.showerror("Input Error", "Subject is required and Score must be between 0 and 100.")
                return

            student = next((s for s in self.data['students'] if s['id'] == student_id), None)
            if not student:
                messagebox.showerror("Error", f"Student ID {student_id} not found.")
                return

            self.data['grades'].append({
                "student_id": student_id,
                "subject": subject,
                "score": score,
                "date": date_recorded
            })

            save_data(self.data)
            self.load_grade_data_to_tree()
            self.g_id.delete(0, tk.END)
            self.g_subject.delete(0, tk.END)
            self.g_score.delete(0, tk.END)
            messagebox.showinfo("Success", f"Grade {score}% saved for Student {student_id} in {subject}.")

        except ValueError:
            messagebox.showerror("Input Error", "Invalid Student ID (must be number) or Score (must be number).")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    def generate_grade_report(self):
        """Generates a detailed report showing average grades per student."""
        if not self.data['grades']:
            messagebox.showinfo("Report", "No grades have been recorded yet.")
            return

        report = {}
        # 1. Aggregate Scores
        for grade in self.data['grades']:
            s_id = grade['student_id']
            score = grade['score']
            if s_id not in report:
                report[s_id] = {'total_score': 0, 'count': 0}
            report[s_id]['total_score'] += score
            report[s_id]['count'] += 1

        report_window = tk.Toplevel(self)
        report_window.title("Student Grade Report")
        report_window.geometry("600x400")
        report_window.configure(bg='#FFFFFF')

        report_tree = self.create_treeview(report_window, 
            cols=('ID', 'Name', 'Total Grades', 'Average Score'),
            headings={'ID': 'Student ID', 'Name': 'Student Name', 'Total Grades': 'Num Grades', 'Average Score': 'Average (%)'}
        )
        report_tree.pack(expand=True, fill='both', padx=10, pady=10)
        
        # --- Specific Column Configuration for Report Window ---
        report_tree.column('ID', width=100)
        report_tree.column('Name', width=200)
        report_tree.column('Total Grades', width=100)
        report_tree.column('Average Score', width=100)
        # -----------------------------------------------------
        
        student_map = {s['id']: s['name'] for s in self.data['students']}

        for s_id, stats in report.items():
            avg = stats['total_score'] / stats['count']
            student_name = student_map.get(s_id, 'UNKNOWN')
            report_tree.insert('', 'end', values=(
                s_id,
                student_name,
                stats['count'],
                f"{avg:.2f}"
            ))

    # --- Fees Tab ---

    def create_fees_tab(self):
        """Creates the frame and widgets for Fees management."""
        frame = ttk.Frame(self.notebook, padding="15 15 15 15")
        self.notebook.add(frame, text=' 💰 Fees ')
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=3)

        # 1. Add Fee Section (Left)
        add_frame = ttk.LabelFrame(frame, text=" Record Monthly Fee Payment ", padding="15 15 15 15")
        add_frame.grid(row=0, column=0, padx=10, pady=10, sticky='nsew')
        add_frame.columnconfigure(1, weight=1)

        self.f_id = self.create_input(add_frame, "Student ID:", 0)
        self.f_month = self.create_input(add_frame, "Month (YYYY-MM):", 1)
        self.f_amount = self.create_input(add_frame, "Amount Paid:", 2)
        self.f_date = self.create_input(add_frame, "Paid Date (YYYY-MM-DD):", 3)
        self.f_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        ttk.Button(add_frame, text="Record Fee Payment", command=self.record_fee_payment, style='TButton').grid(row=4, column=0, columnspan=2, pady=15, sticky='ew')

        # 2. View Fees Section (Right)
        view_frame = ttk.LabelFrame(frame, text=" View Fee Records ", padding="15 15 15 15")
        view_frame.grid(row=0, column=1, padx=10, pady=10, sticky='nsew')
        view_frame.rowconfigure(0, weight=1)
        view_frame.columnconfigure(0, weight=1)
        
        self.fees_tree = self.create_treeview(view_frame, 
            cols=('ID', 'Name', 'Month', 'Amount', 'Paid Date'),
            headings={'ID': 'Student ID', 'Name': 'Student Name', 'Month': 'Month', 'Amount': 'Amount Paid', 'Paid Date': 'Date Recorded'}
        )
        self.fees_tree.grid(row=0, column=0, sticky='nsew')
        
        # --- Specific Column Configuration for Fees Tab ---
        self.fees_tree.column('ID', width=70)
        self.fees_tree.column('Name', width=150)
        self.fees_tree.column('Month', width=100)
        self.fees_tree.column('Amount', width=100)
        self.fees_tree.column('Paid Date', width=120)
        # -----------------------------------------------------

        vsb_f = ttk.Scrollbar(view_frame, orient="vertical", command=self.fees_tree.yview)
        vsb_f.grid(row=0, column=1, sticky='ns')
        self.fees_tree.configure(yscrollcommand=vsb_f.set)

        self.load_fees_data_to_tree()

    def load_fees_data_to_tree(self):
        """Loads fees data into the Treeview."""
        self.fees_tree.delete(*self.fees_tree.get_children())
        student_map = {s['id']: s['name'] for s in self.data['students']}
        
        for f in sorted(self.data['fees'], key=lambda x: (x['student_id'], x['month'])):
            student_name = student_map.get(f['student_id'], 'UNKNOWN')
            self.fees_tree.insert('', 'end', values=(
                f['student_id'],
                student_name,
                f['month'],
                f['amount'],
                f['paid_date']
            ))

    def record_fee_payment(self):
        """Records a new monthly fee payment."""
        try:
            student_id = int(self.f_id.get().strip())
            month_str = self.f_month.get().strip()
            amount = float(self.f_amount.get().strip())
            paid_date = self.f_date.get().strip()
            
            # Validation
            datetime.strptime(month_str, '%Y-%m') # Validate YYYY-MM format
            datetime.strptime(paid_date, '%Y-%m-%d') # Validate YYYY-MM-DD format

            student = next((s for s in self.data['students'] if s['id'] == student_id), None)
            if not student:
                messagebox.showerror("Error", f"Student ID {student_id} not found.")
                return

            # Check if fee for this month already exists
            existing = next((f for f in self.data['fees'] 
                             if f['student_id'] == student_id and f['month'] == month_str), None)

            if existing:
                if messagebox.askyesno("Confirm Update", f"Fee for Student {student_id} for {month_str} already recorded (£{existing['amount']}). Update to £{amount}?"):
                    existing['amount'] = amount
                    existing['paid_date'] = paid_date
                else:
                    return
            else:
                self.data['fees'].append({
                    "student_id": student_id,
                    "month": month_str,
                    "amount": amount,
                    "paid_date": paid_date
                })

            save_data(self.data)
            self.load_fees_data_to_tree()
            self.f_id.delete(0, tk.END)
            self.f_month.delete(0, tk.END)
            self.f_amount.delete(0, tk.END)
            self.f_date.delete(0, tk.END)
            self.f_date.insert(0, datetime.now().strftime('%Y-%m-%d'))
            messagebox.showinfo("Success", f"Fee of £{amount} recorded for Student {student_id} for {month_str}.")

        except ValueError:
            messagebox.showerror("Input Error", "Invalid Student ID (must be number), Amount (must be number), Month (YYYY-MM), or Date (YYYY-MM-DD) format.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

if __name__ == '__main__':
    app = SMSApp()
    app.mainloop()