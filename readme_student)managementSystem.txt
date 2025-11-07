👨‍🎓 Student Management System (Tkinter GUI)

A complete, user-friendly desktop application built with Python and Tkinter for managing student records, attendance, grades, and fees. All data is securely stored locally using JSON for seamless persistence between sessions.

✨ Key Features

This system provides a comprehensive suite of tools for administrative tasks, accessible via an intuitive tabbed interface:

🔒 Secure Access

Admin Login: Requires secure credentials to access the management interface.

Default Credentials: Username: Admin, Password: 1234

Logout Functionality: Easily log out and return to the secure login screen.

👥 Student Management

Add Students: Register new students, automatically assigning a unique Student ID.

View Students: Display a tabular list of all registered students with their details.

📅 Attendance Tracking

Date-Wise Attendance: Fetch all registered students for a specific date.

Batch Marking: Mark all students as Present or Absent in one swift operation, improving workflow efficiency.

View Records: Easily view saved attendance records filtered by date.

📝 Grades & Reporting

Record Grades: Save individual scores and subjects for students.

Grade Report: Generate a separate report displaying each student's average score across all recorded subjects.

💰 Fee Management

Monthly Payments: Record monthly fee payments for students, including the month, amount paid, and date of payment.

View History: Track and view all historical fee payments.

💾 Data Persistence

All data (students, attendance, grades, fees) is automatically loaded and saved locally in a single file named student_data.json. This ensures that all records are preserved even after the application is closed and reopened.

💻 Technology Used

Language: Python 3.x

GUI Framework: tkinter and ttk (Themed Tkinter for a modern UI look)

Data Storage: json (Standard Python Library)

🚀 How to Run the Project

Since this project uses only standard Python libraries, installation is straightforward:

Clone the repository or download the file student_management_system.py.

Run the script from your terminal:

python student_management_system.py



The application will open on the login screen. Use the default admin credentials (Admin / 1234) to access the system