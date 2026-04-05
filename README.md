# Student Management Portal

A comprehensive web-based student management system with faculty and student portals, biometric attendance tracking, marks management, and data visualization.

## Features

### Faculty Features
- ✅ Registration and Login with OTP-based password reset
- ✅ Student Management (Add, Remove, Import via Google Forms-like interface)
- ✅ Subject Management (Add, Delete by branch and year)
- ✅ Marks Entry (Mid-1 and Mid-2, 30 marks each)
- ✅ Total Marks Report (Best of two mids calculation)
- ✅ Attendance Management (View, Modify student attendance)
- ✅ Data Dashboards (Filter by branch, year, subject with charts)
- ✅ Excel Report Downloads (Marks, Attendance, Eligible Students)

### Student Features
- ✅ Login with Roll Number and Captcha
- ✅ Biometric Registration (Fingerprint and Facial Recognition)
- ✅ Mark Attendance (Once per 24 hours)
- ✅ View Personal Records

### Attendance System
- ✅ Biometric authentication (Fingerprint simulation + Facial recognition)
- ✅ OTP-based registration
- ✅ 24-hour restriction for students
- ✅ Faculty override capability
- ✅ 75% attendance eligibility tracking

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: MongoDB
- **Frontend**: HTML5, CSS3, JavaScript
- **Charts**: Chart.js, Matplotlib
- **Excel**: openpyxl, pandas
- **Email**: Flask-Mail (SMTP)
- **Authentication**: Flask-Bcrypt, OTP

## Installation

### Prerequisites
- Python 3.8+
- MongoDB 4.0+
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd c:\Users\Karthik\Desktop\miniproject2
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MongoDB**
   - Install MongoDB from https://www.mongodb.com/try/download/community
   - Start MongoDB service:
     ```bash
     mongod
     ```

5. **Configure environment variables**
   - Copy `.env.example` to `.env`
   - Update the following variables:
     ```
     MONGO_URI=mongodb://localhost:27017/
     DB_NAME=student_management
     
     # Gmail SMTP for OTP emails
     MAIL_USERNAME=your-email@gmail.com
     MAIL_PASSWORD=your-app-password
     MAIL_DEFAULT_SENDER=your-email@gmail.com
     
     SECRET_KEY=your-secret-key-here
     ```

6. **Get Gmail App Password** (for OTP emails)
   - Go to Google Account settings
   - Enable 2-Factor Authentication
   - Generate an App Password for "Mail"
   - Use this password in `.env` file

7. **Run the application**
   ```bash
   python app.py
   ```

8. **Access the application**
   - Open browser and navigate to: `http://localhost:5000`

## Usage Guide

### For Faculty

1. **Register**
   - Click "Faculty Portal" → "Register"
   - Enter name, mobile, email, and password
   - Login with credentials

2. **Manage Students**
   - Go to "Manage Students"
   - Select semester and branch
   - Click "Generate Form Link" to create student registration form
   - Share link with students
   - Students fill the form with their details
   - Click "Load Students" to view registered students
   - Manually add/remove students as needed

3. **Manage Subjects**
   - Go to "Manage Subjects"
   - Add subjects with branch and year
   - Delete subjects when needed

4. **Enter Marks**
   - Go to "Marks Entry"
   - Select branch, year, and subject
   - Enter Mid-1 and Mid-2 marks (0-30) for each student
   - Save marks

5. **View Reports**
   - Go to "Total Marks Report"
   - Select semester and branch
   - View best of two mids for each subject
   - Download Excel report

6. **Manage Attendance**
   - Go to "Attendance Management"
   - View all attendance records
   - Modify student attendance if needed
   - Check eligible students (>75% attendance)
   - Download attendance reports

7. **Data Dashboards**
   - Go to "Data Dashboards"
   - Apply filters (branch, year, subject)
   - View performance charts
   - Download visualization reports

### For Students

1. **Login**
   - Click "Student Portal" → "Login"
   - Enter roll number and captcha
   - Click Login

2. **Register Biometrics**
   - Go to "Attendance" → "Student Attendance"
   - Click "Register Biometrics"
   - Request OTP (sent to email)
   - Enter OTP
   - Register fingerprint pattern
   - Register face using webcam

3. **Mark Attendance**
   - Go to "Attendance" → "Student Attendance"
   - Choose fingerprint or facial recognition
   - Verify biometric
   - Attendance marked (once per day)

## Project Structure

```
miniproject2/
├── app.py                  # Main Flask application
├── config.py               # Configuration settings
├── models.py               # MongoDB collections
├── utils.py                # Utility functions
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── routes/                # API routes
│   ├── __init__.py
│   ├── auth.py           # Authentication routes
│   ├── students.py       # Student management
│   ├── subjects.py       # Subject management
│   ├── marks.py          # Marks management
│   ├── attendance.py     # Attendance system
│   └── dashboard.py      # Data visualization
├── static/               # Static files
│   ├── css/
│   │   └── style.css    # Main stylesheet
│   └── js/
│       ├── main.js      # Main JavaScript
│       ├── captcha.js   # Captcha generation
│       ├── biometric.js # Biometric handling
│       └── charts.js    # Chart.js configuration
└── templates/            # HTML templates
    ├── index.html        # Landing page
    ├── faculty/          # Faculty templates
    │   ├── login.html
    │   ├── register.html
    │   ├── dashboard.html
    │   ├── manage_students.html
    │   ├── manage_subjects.html
    │   ├── marks_entry.html
    │   ├── marks_report.html
    │   ├── attendance.html
    │   └── data_dashboard.html
    └── student/          # Student templates
        ├── login.html
        ├── dashboard.html
        ├── attendance_register.html
        └── attendance_mark.html
```

## API Endpoints

### Authentication
- `POST /auth/faculty/register` - Faculty registration
- `POST /auth/faculty/login` - Faculty login
- `POST /auth/faculty/forgot-password` - Request OTP
- `POST /auth/faculty/reset-password` - Reset password
- `POST /auth/student/login` - Student login
- `GET /auth/logout` - Logout

### Students
- `POST /students/generate-form-link` - Generate form link
- `POST /students/submit-form` - Submit student form
- `POST /students/list` - Get students
- `POST /students/add` - Add student
- `DELETE /students/delete/<id>` - Delete student

### Subjects
- `POST /subjects/add` - Add subject
- `POST /subjects/list` - Get subjects
- `DELETE /subjects/delete/<id>` - Delete subject

### Marks
- `POST /marks/students` - Get students for marks entry
- `POST /marks/save` - Save marks
- `POST /marks/report-data` - Get marks report
- `POST /marks/download` - Download Excel

### Attendance
- `POST /attendance/request-otp` - Request OTP
- `POST /attendance/verify-otp` - Verify OTP
- `POST /attendance/register-biometric` - Register biometric
- `POST /attendance/mark` - Mark attendance
- `POST /attendance/list` - Get attendance records
- `POST /attendance/update` - Update attendance
- `POST /attendance/eligible` - Get eligible students
- `POST /attendance/download` - Download attendance Excel
- `POST /attendance/download-eligible` - Download eligible Excel

### Dashboard
- `POST /dashboard/stats` - Get statistics
- `POST /dashboard/visualize` - Get chart data
- `POST /dashboard/download-report` - Download report

## Database Collections

- **faculty** - Faculty user accounts
- **students** - Student records
- **subjects** - Subject information
- **marks** - Student marks (Mid-1, Mid-2)
- **attendance** - Attendance records
- **biometric_data** - Fingerprint and facial data
- **otp_records** - OTP verification records

## Security Features

- Password hashing with bcrypt
- OTP-based email verification
- Session management
- CSRF protection
- Input validation
- Secure biometric data storage

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge

**Note**: Webcam access required for facial recognition

## Troubleshooting

### MongoDB Connection Error
- Ensure MongoDB is running: `mongod`
- Check MONGO_URI in `.env` file

### Email Not Sending
- Verify Gmail credentials in `.env`
- Enable "Less secure app access" or use App Password
- Check internet connection

### Webcam Not Working
- Allow camera permissions in browser
- Check if camera is being used by another application

## Future Enhancements

- Real fingerprint scanner integration
- SMS OTP option
- Mobile app
- Advanced analytics
- Automated report scheduling
- Multi-language support

## License

This project is for educational purposes.

## Support

For issues or questions, please contact the administrator.
