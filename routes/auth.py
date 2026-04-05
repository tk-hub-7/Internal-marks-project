from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, current_app
from models import get_db, to_dict
from flask_bcrypt import generate_password_hash, check_password_hash
from utils import generate_otp, send_email
from datetime import datetime, timedelta
import random
import string

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.route('/faculty/register', methods=['GET', 'POST'])
def faculty_register():
    """Faculty registration page"""
    if request.method == 'GET':
        return render_template('faculty/register.html')
    
    # POST request - handle registration
    data = request.get_json()
    name = data.get('name')
    mobile = data.get('mobile')
    email = data.get('email')
    password = data.get('password')
    admin_password = data.get('admin_password')
    
    # Validate input
    if not all([name, mobile, email, password, admin_password]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    # Verify admin password
    expected_admin_pass = current_app.config.get('ADMIN_REGISTRATION_PASSWORD')
    if admin_password != expected_admin_pass:
        return jsonify({'success': False, 'message': 'Invalid Admin Secret Password'}), 401
    
    db = get_db()
    
    # Check if email already exists
    if db.faculty.find_one({'email': email}):
        return jsonify({'success': False, 'message': 'Email already registered'}), 400
    
    # Hash password
    hashed_password = generate_password_hash(password).decode('utf-8')
    
    # Create faculty record
    faculty = {
        'name': name,
        'mobile': mobile,
        'email': email,
        'password': hashed_password,
        'created_at': datetime.utcnow()
    }
    
    result = db.faculty.insert_one(faculty)
    
    return jsonify({
        'success': True,
        'message': 'Registration successful! Please login.',
        'faculty_id': str(result.inserted_id)
    })

@bp.route('/faculty/login', methods=['GET', 'POST'])
def faculty_login():
    """Faculty login page"""
    if request.method == 'GET':
        return render_template('faculty/login.html')
    
    # POST request - handle login
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    # Validate input
    if not all([email, password]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Find faculty
    faculty = db.faculty.find_one({'email': email})
    
    if not faculty:
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
    
    # Check password
    if not check_password_hash(faculty['password'], password):
        return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
    
    # Set session
    session['faculty_id'] = str(faculty['_id'])
    session['faculty_name'] = faculty['name']
    session['faculty_email'] = faculty['email']
    
    return jsonify({
        'success': True,
        'message': 'Login successful!',
        'redirect': url_for('faculty_dashboard')
    })

@bp.route('/faculty/forgot-password', methods=['GET', 'POST'])
def faculty_forgot_password():
    """Faculty forgot password page"""
    if request.method == 'GET':
        return render_template('faculty/forgot_password.html')
    
    # POST request - send OTP
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400
    
    db = get_db()
    
    # Check if faculty exists
    faculty = db.faculty.find_one({'email': email})
    if not faculty:
        return jsonify({'success': False, 'message': 'Email not found'}), 400
    
    # Generate OTP
    otp = generate_otp()
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    
    # Save OTP
    otp_record = {
        'email': email,
        'otp': otp,
        'purpose': 'password_reset',
        'expires_at': expires_at,
        'used': False,
        'created_at': datetime.utcnow()
    }
    db.otp_records.insert_one(otp_record)
    
    # Send email
    mail = current_app.extensions.get('mail')
    subject = 'Password Reset OTP'
    body = f'Your OTP for password reset is: {otp}\\n\\nThis OTP will expire in 10 minutes.'
    
    if send_email(mail, email, subject, body):
        return jsonify({'success': True, 'message': 'OTP sent to your email'})
    else:
        return jsonify({'success': False, 'message': 'Failed to send email. Please try again.'}), 500

@bp.route('/faculty/reset-password', methods=['POST'])
def faculty_reset_password():
    """Reset faculty password with OTP"""
    data = request.get_json()
    email = data.get('email')
    otp = data.get('otp')
    new_password = data.get('new_password')
    
    if not all([email, otp, new_password]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Verify OTP
    otp_record = db.otp_records.find_one({
        'email': email,
        'otp': otp,
        'purpose': 'password_reset',
        'used': False,
        'expires_at': {'$gt': datetime.utcnow()}
    })
    
    if not otp_record:
        return jsonify({'success': False, 'message': 'Invalid or expired OTP'}), 400
    
    # Update password
    hashed_password = generate_password_hash(new_password).decode('utf-8')
    db.faculty.update_one(
        {'email': email},
        {'$set': {'password': hashed_password}}
    )
    
    # Mark OTP as used
    db.otp_records.update_one(
        {'_id': otp_record['_id']},
        {'$set': {'used': True}}
    )
    
    return jsonify({'success': True, 'message': 'Password reset successful! Please login.'})

@bp.route('/student/login', methods=['GET', 'POST'])
def student_login():
    """Student login page with captcha"""
    if request.method == 'GET':
        # Generate captcha
        captcha_text = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        session['captcha'] = captcha_text
        return render_template('student/login.html', captcha=captcha_text)
    
    # POST request - handle login
    data = request.get_json()
    roll_number = data.get('roll_number')
    captcha = data.get('captcha')
    
    # Validate input
    if not all([roll_number, captcha]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    # Verify captcha
    if captcha.upper() != session.get('captcha', '').upper():
        return jsonify({'success': False, 'message': 'Invalid captcha'}), 400
    
    db = get_db()
    
    # Find student
    student = db.students.find_one({'roll_number': roll_number})
    
    if not student:
        return jsonify({'success': False, 'message': 'Invalid roll number'}), 401
    
    # Set session
    session['student_id'] = str(student['_id'])
    session['student_name'] = student['name']
    session['student_roll'] = student['roll_number']
    session['student_semester'] = student['semester']
    session['student_branch'] = student['branch']
    
    # Clear captcha
    session.pop('captcha', None)
    
    return jsonify({
        'success': True,
        'message': 'Login successful!',
        'redirect': url_for('student_dashboard')
    })

@bp.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))

# Forgot Password Routes

@bp.route('/forgot-password', methods=['GET'])
def forgot_password_page():
    """Forgot password page"""
    return render_template('forgot_password.html')

@bp.route('/send-otp', methods=['POST'])
def send_otp():
    """Generate and send OTP to email"""
    data = request.get_json()
    email = data.get('email')
    user_type = data.get('user_type')  # 'faculty' or 'student'
    
    if not email or not user_type:
        return jsonify({'success': False, 'message': 'Email and user type are required'}), 400
    
    db = get_db()
    
    # Check if user exists
    collection = db.faculty if user_type == 'faculty' else db.students
    user = collection.find_one({'email': email})
    
    if not user:
        return jsonify({'success': False, 'message': 'Email not registered'}), 404
    
    # Generate 6-digit OTP
    otp = generate_otp()
    
    # Store OTP in database with 10-minute expiration
    db.otp_codes.update_one(
        {'email': email},
        {
            '$set': {
                'email': email,
                'otp': otp,
                'user_type': user_type,
                'created_at': datetime.utcnow(),
                'expires_at': datetime.utcnow() + timedelta(minutes=10),
                'verified': False
            }
        },
        upsert=True
    )
    
    # Send OTP via email
    subject = 'Password Reset OTP - Student Management System'
    body = f"""
Hello {user.get('name', 'User')},

You requested to reset your password for the Student Management System.

Your OTP is: {otp}

This OTP will expire in 10 minutes.

If you didn't request this, please ignore this email.

Best regards,
Student Management System
"""
    
    try:
        send_email(email, subject, body)
        return jsonify({
            'success': True,
            'message': 'OTP sent to your email successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Failed to send email: {str(e)}'
        }), 500

@bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    """Verify OTP page and verification logic"""
    if request.method == 'GET':
        email = request.args.get('email')
        user_type = request.args.get('user_type')
        return render_template('verify_otp.html', email=email, user_type=user_type)
    
    # POST - verify OTP
    data = request.get_json()
    email = data.get('email')
    otp = data.get('otp')
    user_type = data.get('user_type')
    
    if not all([email, otp, user_type]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Find OTP record
    otp_record = db.otp_codes.find_one({'email': email, 'user_type': user_type})
    
    if not otp_record:
        return jsonify({'success': False, 'message': 'No OTP found for this email'}), 404
    
    # Check if OTP expired
    if datetime.utcnow() > otp_record['expires_at']:
        return jsonify({'success': False, 'message': 'OTP has expired. Please request a new one.'}), 400
    
    # Check if OTP matches
    if otp_record['otp'] != otp:
        return jsonify({'success': False, 'message': 'Invalid OTP'}), 400
    
    # Mark OTP as verified
    db.otp_codes.update_one(
        {'email': email, 'user_type': user_type},
        {'$set': {'verified': True}}
    )
    
    return jsonify({
        'success': True,
        'message': 'OTP verified successfully'
    })

@bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Reset password page and logic"""
    if request.method == 'GET':
        email = request.args.get('email')
        user_type = request.args.get('user_type')
        return render_template('reset_password.html', email=email, user_type=user_type)
    
    # POST - reset password
    data = request.get_json()
    email = data.get('email')
    new_password = data.get('new_password')
    user_type = data.get('user_type')
    
    if not all([email, new_password, user_type]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Check if OTP was verified
    otp_record = db.otp_codes.find_one({'email': email, 'user_type': user_type})
    
    if not otp_record or not otp_record.get('verified'):
        return jsonify({'success': False, 'message': 'Please verify OTP first'}), 400
    
    # Hash new password
    hashed_password = generate_password_hash(new_password).decode('utf-8')
    
    # Update password
    collection = db.faculty if user_type == 'faculty' else db.students
    result = collection.update_one(
        {'email': email},
        {'$set': {'password': hashed_password}}
    )
    
    if result.modified_count == 0:
        return jsonify({'success': False, 'message': 'Failed to update password'}), 500
    
    # Delete OTP record
    db.otp_codes.delete_one({'email': email, 'user_type': user_type})
    
    return jsonify({
        'success': True,
        'message': 'Password reset successfully! You can now login with your new password.'
    })
