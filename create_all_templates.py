"""
Complete Template Generator for Student Management Portal
Run this script to generate all remaining HTML templates
"""

import os

# Base directory
BASE_DIR = r"c:\Users\Karthik\Desktop\miniproject2\templates"

# Ensure directories exist
os.makedirs(os.path.join(BASE_DIR, "faculty"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "student"), exist_ok=True)

# Template definitions
TEMPLATES = {
    "faculty/register.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Faculty Registration</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <div class="auth-container" style="min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 2rem;">
        <div class="card fade-in" style="max-width: 500px; width: 100%;">
            <a href="{{ url_for('index') }}" style="color: var(--text-secondary); text-decoration: none; display: inline-block; margin-bottom: 1rem;">
                <i class="fas fa-arrow-left"></i> Back
            </a>
            <div style="text-align: center; margin-bottom: 2rem;">
                <div style="width: 80px; height: 80px; margin: 0 auto 1rem; background: var(--primary-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 2rem; color: white;">
                    <i class="fas fa-user-plus"></i>
                </div>
                <h2>Faculty Registration</h2>
                <p style="color: var(--text-secondary);">Create your faculty account</p>
            </div>
            <form id="registerForm">
                <div class="form-group">
                    <label class="form-label"><i class="fas fa-user"></i> Full Name</label>
                    <input type="text" class="form-control" id="name" placeholder="Enter your full name" required>
                </div>
                <div class="form-group">
                    <label class="form-label"><i class="fas fa-phone"></i> Mobile Number</label>
                    <input type="tel" class="form-control" id="mobile" placeholder="10-digit mobile number" required>
                </div>
                <div class="form-group">
                    <label class="form-label"><i class="fas fa-envelope"></i> Email</label>
                    <input type="email" class="form-control" id="email" placeholder="Enter your email" required>
                </div>
                <div class="form-group">
                    <label class="form-label"><i class="fas fa-lock"></i> Password</label>
                    <input type="password" class="form-control" id="password" placeholder="Create a strong password" required>
                </div>
                <button type="submit" class="btn btn-primary btn-block btn-lg">
                    <i class="fas fa-user-plus"></i> Register
                </button>
            </form>
            <div style="margin-top: 1rem; text-align: center; padding-top: 1rem; border-top: 1px solid rgba(255, 255, 255, 0.1);">
                <p style="color: var(--text-secondary);">Already have an account? <a href="{{ url_for('auth.faculty_login') }}" style="color: var(--primary-color); text-decoration: none; font-weight: 600;">Login here</a></p>
            </div>
        </div>
    </div>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
    <script>
        document.getElementById('registerForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('name').value;
            const mobile = document.getElementById('mobile').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            
            if (!validateEmail(email)) {
                showAlert('Please enter a valid email', 'error');
                return;
            }
            if (!validateMobile(mobile)) {
                showAlert('Please enter a valid 10-digit mobile number', 'error');
                return;
            }
            
            const submitBtn = e.target.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Registering...';
            
            const result = await apiCall('/auth/faculty/register', 'POST', { name, mobile, email, password });
            
            if (result.success) {
                showAlert(result.message, 'success');
                setTimeout(() => window.location.href = "{{ url_for('auth.faculty_login') }}", 1500);
            } else {
                showAlert(result.message, 'error');
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-user-plus"></i> Register';
            }
        });
    </script>
</body>
</html>""",

    "faculty/forgot_password.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Forgot Password</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <div class="auth-container" style="min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 2rem;">
        <div class="card fade-in" style="max-width: 450px; width: 100%;">
            <a href="{{ url_for('auth.faculty_login') }}" style="color: var(--text-secondary); text-decoration: none; display: inline-block; margin-bottom: 1rem;">
                <i class="fas fa-arrow-left"></i> Back to Login
            </a>
            <div style="text-align: center; margin-bottom: 2rem;">
                <div style="width: 80px; height: 80px; margin: 0 auto 1rem; background: var(--warning-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 2rem; color: white;">
                    <i class="fas fa-key"></i>
                </div>
                <h2>Reset Password</h2>
                <p style="color: var(--text-secondary);">Enter your email to receive OTP</p>
            </div>
            <div id="step1">
                <form id="otpForm">
                    <div class="form-group">
                        <label class="form-label"><i class="fas fa-envelope"></i> Email</label>
                        <input type="email" class="form-control" id="email" placeholder="Enter your registered email" required>
                    </div>
                    <button type="submit" class="btn btn-warning btn-block btn-lg">
                        <i class="fas fa-paper-plane"></i> Send OTP
                    </button>
                </form>
            </div>
            <div id="step2" style="display: none;">
                <form id="resetForm">
                    <div class="form-group">
                        <label class="form-label"><i class="fas fa-lock"></i> OTP</label>
                        <input type="text" class="form-control" id="otp" placeholder="Enter 6-digit OTP" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label"><i class="fas fa-key"></i> New Password</label>
                        <input type="password" class="form-control" id="newPassword" placeholder="Enter new password" required>
                    </div>
                    <button type="submit" class="btn btn-primary btn-block btn-lg">
                        <i class="fas fa-check"></i> Reset Password
                    </button>
                </form>
            </div>
        </div>
    </div>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
    <script>
        let userEmail = '';
        document.getElementById('otpForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            userEmail = document.getElementById('email').value;
            const submitBtn = e.target.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
            
            const result = await apiCall('/auth/faculty/forgot-password', 'POST', { email: userEmail });
            
            if (result.success) {
                showAlert(result.message, 'success');
                document.getElementById('step1').style.display = 'none';
                document.getElementById('step2').style.display = 'block';
            } else {
                showAlert(result.message, 'error');
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-paper-plane"></i> Send OTP';
            }
        });
        
        document.getElementById('resetForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const otp = document.getElementById('otp').value;
            const newPassword = document.getElementById('newPassword').value;
            const submitBtn = e.target.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Resetting...';
            
            const result = await apiCall('/auth/faculty/reset-password', 'POST', { email: userEmail, otp, new_password: newPassword });
            
            if (result.success) {
                showAlert(result.message, 'success');
                setTimeout(() => window.location.href = "{{ url_for('auth.faculty_login') }}", 1500);
            } else {
                showAlert(result.message, 'error');
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fas fa-check"></i> Reset Password';
            }
        });
    </script>
</body>
</html>""",

    "faculty/dashboard.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Faculty Dashboard</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <div style="background: var(--bg-secondary); padding: 1.5rem 0; border-bottom: 2px solid rgba(102, 126, 234, 0.3); margin-bottom: 2rem;">
        <div class="container">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <h3 style="margin: 0; background: var(--primary-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        <i class="fas fa-graduation-cap"></i> Faculty Dashboard
                    </h3>
                    <p style="margin: 0.5rem 0 0 0; color: var(--text-secondary);">Welcome, {{ faculty_name }}!</p>
                </div>
                <a href="{{ url_for('auth.logout') }}" class="btn btn-danger btn-sm">
                    <i class="fas fa-sign-out-alt"></i> Logout
                </a>
            </div>
        </div>
    </div>
    <div class="container">
        <div class="row">
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('students.manage_students') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--primary-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-users"></i>
                        </div>
                        <h4>Manage Students</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Add, remove, and view students</p>
                    </div>
                </div>
            </div>
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('subjects.manage_subjects') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--success-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-book"></i>
                        </div>
                        <h4>Manage Subjects</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Add and delete subjects</p>
                    </div>
                </div>
            </div>
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('marks.marks_entry') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--warning-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-edit"></i>
                        </div>
                        <h4>Marks Entry</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Enter student marks</p>
                    </div>
                </div>
            </div>
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('marks.marks_report') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--secondary-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-chart-bar"></i>
                        </div>
                        <h4>Total Marks Report</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">View and download reports</p>
                    </div>
                </div>
            </div>
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('attendance.faculty_manage_attendance') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-clipboard-check"></i>
                        </div>
                        <h4>Attendance</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Manage attendance records</p>
                    </div>
                </div>
            </div>
            <div class="col-4">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('dashboard.data_dashboard') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-chart-pie"></i>
                        </div>
                        <h4>Data Dashboards</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Visualize performance data</p>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>""",

    "student/dashboard.html": """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Dashboard</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <div style="background: var(--bg-secondary); padding: 1.5rem 0; border-bottom: 2px solid rgba(0, 242, 254, 0.3); margin-bottom: 2rem;">
        <div class="container">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <h3 style="margin: 0; background: var(--success-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                        <i class="fas fa-user-graduate"></i> Student Dashboard
                    </h3>
                    <p style="margin: 0.5rem 0 0 0; color: var(--text-secondary);">Welcome, {{ student_name }}!</p>
                </div>
                <a href="{{ url_for('auth.logout') }}" class="btn btn-danger btn-sm">
                    <i class="fas fa-sign-out-alt"></i> Logout
                </a>
            </div>
        </div>
    </div>
    <div class="container">
        <div class="row">
            <div class="col-6">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('attendance.student_register_biometric') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--primary-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-fingerprint"></i>
                        </div>
                        <h4>Register Biometrics</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Register fingerprint and face</p>
                    </div>
                </div>
            </div>
            <div class="col-6">
                <div class="card glow-on-hover" style="cursor: pointer;" onclick="window.location.href='{{ url_for('attendance.student_mark_attendance') }}'">
                    <div style="text-align: center;">
                        <div style="width: 60px; height: 60px; margin: 0 auto 1rem; background: var(--success-gradient); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem; color: white;">
                            <i class="fas fa-clipboard-check"></i>
                        </div>
                        <h4>Mark Attendance</h4>
                        <p style="color: var(--text-secondary); font-size: 0.9rem;">Mark your daily attendance</p>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
</body>
</html>"""
}

# Write all templates
for filename, content in TEMPLATES.items():
    filepath = os.path.join(BASE_DIR, filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Created: {filename}")

print("\n✓ All core templates generated successfully!")
print("\nNote: Additional templates for manage_students, manage_subjects, marks_entry, etc.")
print("will need to be created based on specific requirements.")
