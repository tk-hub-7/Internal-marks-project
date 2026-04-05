from flask import Blueprint, render_template, request, jsonify, session, current_app
from models import get_db, to_object_id
from utils import generate_form_token
from datetime import datetime

bp = Blueprint('students', __name__, url_prefix='/students')

@bp.route('/manage', methods=['GET'])
def manage_students():
    """Manage students page"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    return render_template('faculty/manage_students.html')

@bp.route('/generate-form-link', methods=['POST'])
def generate_form_link():
    """Generate a registration form link that saves directly to MongoDB"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401

    data = request.get_json()
    semester = data.get('semester')
    branch = data.get('branch')

    if not all([semester, branch]):
        return jsonify({'success': False, 'message': 'Semester and branch are required'}), 400

    # Use a simple token so the URL is shareable
    token = generate_form_token()

    # Build the public URL using ngrok (APP_URL from .env)
    app_url = current_app.config.get('APP_URL', request.host_url.rstrip('/'))

    # Point to the built-in Flask student form — submissions go to MongoDB directly
    form_url = f"{app_url}/students/form/{token}?semester={semester}&branch={branch}"

    return jsonify({
        'success': True,
        'form_url': form_url,
        'message': 'Form link generated successfully'
    })

@bp.route('/form/<token>', methods=['GET'])
def student_form(token):
    """Student registration form"""
    semester = request.args.get('semester')
    branch = request.args.get('branch')
    return render_template('student_form.html', token=token, semester=semester, branch=branch)

@bp.route('/submit-form', methods=['POST'])
def submit_form():
    """Handle student form submission"""
    data = request.get_json()
    
    name = data.get('name')
    semester = data.get('semester')
    branch = data.get('branch')
    roll_number = data.get('roll_number')
    mobile = data.get('mobile')
    email = data.get('email', '')
    
    # Validate required input
    if not all([name, semester, branch, roll_number]):
        print(f"[DEBUG] Submission rejected: Missing required fields. Received: {data}")
        return jsonify({'success': False, 'message': 'Name, Semester, Branch, and Roll Number are required'}), 400
    
    # Handle optional fields
    mobile = mobile if mobile else "Not Provided"
    email = email if email else ""
    
    print(f"[DEBUG] Processing submission for Roll: {roll_number}, Name: {name}")
    
    db = get_db()
    
    # Check if roll number already exists
    if db.students.find_one({'roll_number': roll_number}):
        return jsonify({'success': False, 'message': 'Roll number already exists'}), 400
    
    # Create student record
    student = {
        'name': name,
        'roll_number': roll_number,
        'semester': semester,
        'branch': branch,
        'mobile': mobile,
        'email': email,
        'created_at': datetime.utcnow()
    }
    
    db.students.insert_one(student)
    
    return jsonify({
        'success': True,
        'message': 'Registration successful! Your details have been submitted.'
    })

@bp.route('/list', methods=['POST'])
def list_students():
    """Get students by semester and branch"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    semester = data.get('semester')
    branch = data.get('branch')
    
    if not all([semester, branch]):
        return jsonify({'success': False, 'message': 'Semester and branch are required'}), 400
    
    db = get_db()
    
    # Find students
    students = list(db.students.find({
        'semester': semester,
        'branch': branch
    }).sort('roll_number', 1))
    
    # Convert to dict
    students_list = [{
        'id': str(s['_id']),
        '_id': str(s['_id']),
        'name': s['name'],
        'roll_number': s['roll_number'],
        'semester': s['semester'],
        'branch': s['branch'],
        'mobile': s['mobile'],
        'email': s.get('email', '')
    } for s in students]
    
    return jsonify({
        'success': True,
        'students': students_list
    })

@bp.route('/add', methods=['POST'])
def add_student():
    """Add student manually"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    name = data.get('name')
    roll_number = data.get('roll_number')
    semester = data.get('semester')
    branch = data.get('branch')
    mobile = data.get('mobile')
    email = data.get('email', '')
    
    # Validate input
    if not all([name, roll_number, semester, branch, mobile]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Check if roll number already exists
    if db.students.find_one({'roll_number': roll_number}):
        return jsonify({'success': False, 'message': 'Roll number already exists'}), 400
    
    # Create student record
    student = {
        'name': name,
        'roll_number': roll_number,
        'semester': semester,
        'branch': branch,
        'mobile': mobile,
        'email': email,
        'created_at': datetime.utcnow()
    }
    
    result = db.students.insert_one(student)
    
    return jsonify({
        'success': True,
        'message': 'Student added successfully',
        'student_id': str(result.inserted_id)
    })

@bp.route('/delete/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete student"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    
    # Convert string ID to ObjectId
    obj_id = to_object_id(student_id)
    if not obj_id:
        return jsonify({'success': False, 'message': 'Invalid student ID'}), 400
    
    result = db.students.delete_one({'_id': obj_id})
    
    if result.deleted_count == 0:
        return jsonify({'success': False, 'message': 'Student not found'}), 404
    
    return jsonify({
        'success': True,
        'message': 'Student deleted successfully'
    })

@bp.route('/google-form-webhook', methods=['POST'])
def google_form_webhook():
    """
    Webhook called by Google Apps Script on every Google Form submission.
    Saves the student to MongoDB so they appear in Load Students.
    """
    # Validate secret header
    secret = request.headers.get('X-Webhook-Secret', '')
    expected = current_app.config.get('WEBHOOK_SECRET', '')
    if secret != expected:
        print(f"[WEBHOOK] Rejected: invalid secret")
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401

    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'No JSON data received'}), 400

    name        = str(data.get('name', '')).strip()
    roll_number = str(data.get('roll_number', '')).strip()
    semester    = str(data.get('semester', '')).strip()
    branch      = str(data.get('branch', '')).strip()
    mobile      = str(data.get('mobile', '')).strip() or 'Not Provided'
    email       = str(data.get('email', '')).strip()

    if not all([name, roll_number, semester, branch]):
        print(f"[WEBHOOK] Missing required fields: {data}")
        return jsonify({'success': False, 'message': 'name, roll_number, semester, branch are required'}), 400

    db = get_db()

    # Skip duplicate roll numbers (student re-submitted)
    if db.students.find_one({'roll_number': roll_number}):
        print(f"[WEBHOOK] Duplicate roll_number skipped: {roll_number}")
        return jsonify({'success': True, 'message': 'Student already exists, skipped'}), 200

    student = {
        'name': name,
        'roll_number': roll_number,
        'semester': semester,
        'branch': branch,
        'mobile': mobile,
        'email': email,
        'created_at': datetime.utcnow(),
        'source': 'google_form'
    }
    db.students.insert_one(student)
    print(f"[WEBHOOK] Student saved: {roll_number} - {name}")

    return jsonify({'success': True, 'message': 'Student registered successfully'}), 200
