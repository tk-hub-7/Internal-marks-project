from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from models import get_db
from datetime import datetime, timedelta
import random
import string

bp = Blueprint('attendance', __name__, url_prefix='/attendance')

@bp.route('/manage', methods=['GET'])
def manage_attendance():
    """Attendance management page - redirects to code generation"""
    if 'faculty_id' not in session:
        return redirect(url_for('auth.faculty_login'))
    return redirect(url_for('attendance.generate_code_page'))

@bp.route('/generate-code', methods=['GET'])
def generate_code_page():
    """Faculty page to generate attendance codes"""
    if 'faculty_id' not in session:
        return redirect(url_for('auth.faculty_login'))
    return render_template('faculty/generate_attendance_code.html')

@bp.route('/create-code', methods=['POST'])
def create_attendance_code():
    """Generate a 6-digit attendance code"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    date = data.get('date')
    semester = data.get('semester')
    branch = data.get('branch')
    validity_minutes = int(data.get('validity_minutes', 30))
    
    if not all([date, semester, branch]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    faculty_id = session.get('faculty_id')
    faculty_name = session.get('faculty_name')
    
    # Generate random 6-digit code
    code = ''.join(random.choices(string.digits, k=6))
    
    # Ensure code is unique
    while db.attendance_codes.find_one({'code': code, 'is_active': True}):
        code = ''.join(random.choices(string.digits, k=6))
    
    # Calculate expiry time
    expires_at = datetime.utcnow() + timedelta(minutes=validity_minutes)
    
    # Save code to database
    code_record = {
        'code': code,
        'faculty_id': faculty_id,
        'faculty_name': faculty_name,
        'date': date,
        'semester': semester,
        'branch': branch,
        'validity_minutes': validity_minutes,
        'expires_at': expires_at,
        'created_at': datetime.utcnow(),
        'used_count': 0,
        'is_active': True
    }
    
    db.attendance_codes.insert_one(code_record)
    
    return jsonify({
        'success': True,
        'message': 'Attendance code generated successfully',
        'code': code,
        'expires_at': expires_at.isoformat(),
        'validity_minutes': validity_minutes
    })

@bp.route('/active-codes', methods=['GET'])
def get_active_codes():
    """Get list of active attendance codes for faculty"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    faculty_id = session.get('faculty_id')
    
    # Get all codes created by this faculty
    codes = list(db.attendance_codes.find({
        'faculty_id': faculty_id
    }).sort('created_at', -1).limit(20))
    
    # Convert ObjectId to string and format dates
    for code in codes:
        code['_id'] = str(code['_id'])
        
        # Check if expired (before converting to ISO string)
        if datetime.utcnow() > code['expires_at']:
            code['is_active'] = False
            code['status'] = 'Expired'
        else:
            code['status'] = 'Active'
        
        # Now convert to ISO format for JSON
        code['created_at'] = code['created_at'].isoformat()
        code['expires_at'] = code['expires_at'].isoformat()
    
    return jsonify({
        'success': True,
        'codes': codes
    })

@bp.route('/delete-code/<code_id>', methods=['DELETE'])
def delete_attendance_code(code_id):
    """Delete an attendance code"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    faculty_id = session.get('faculty_id')
    
    try:
        from bson import ObjectId
        
        # Find the code and verify it belongs to this faculty
        code = db.attendance_codes.find_one({
            '_id': ObjectId(code_id),
            'faculty_id': faculty_id
        })
        
        if not code:
            return jsonify({'success': False, 'message': 'Code not found'}), 404
        
        # Delete the code
        db.attendance_codes.delete_one({'_id': ObjectId(code_id)})
        
        return jsonify({
            'success': True,
            'message': 'Code deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error deleting code: {str(e)}'
        }), 500

@bp.route('/student/enter-code', methods=['GET'])
def student_enter_code_page():
    """Student page to enter attendance code"""
    if 'student_id' not in session:
        return redirect(url_for('auth.student_login'))
    return render_template('student/enter_attendance_code.html')

@bp.route('/student/verify-code', methods=['POST'])
def verify_attendance_code():
    """Verify attendance code and mark attendance"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    code = data.get('code', '').strip()
    
    if not code or len(code) != 6:
        return jsonify({'success': False, 'message': 'Please enter a valid 6-digit code'}), 400
    
    db = get_db()
    student_id = session.get('student_id')
    student_semester = session.get('student_semester')
    student_branch = session.get('student_branch')
    
    # Find the code
    code_record = db.attendance_codes.find_one({
        'code': code,
        'is_active': True
    })
    
    if not code_record:
        return jsonify({'success': False, 'message': 'Invalid attendance code'}), 400
    
    # Check if expired
    if datetime.utcnow() > code_record['expires_at']:
        db.attendance_codes.update_one(
            {'_id': code_record['_id']},
            {'$set': {'is_active': False}}
        )
        return jsonify({'success': False, 'message': 'This attendance code has expired'}), 400
    
    # Check if student's semester and branch match
    if code_record['semester'] != student_semester or code_record['branch'] != student_branch:
        return jsonify({
            'success': False,
            'message': f'This code is for {code_record["semester"]} - {code_record["branch"]}. Your details do not match.'
        }), 400
    
    # Update or insert attendance (allows multiple entries per day with different codes)
    db.attendance.update_one(
        {
            'student_id': student_id,
            'date': code_record['date']
        },
        {
            '$set': {
                'status': 'present',
                'marked_at': datetime.utcnow(),
                'verification_method': 'attendance_code',
                'code_used': code,
                'updated_at': datetime.utcnow()
            },
            '$setOnInsert': {
                'created_at': datetime.utcnow()
            }
        },
        upsert=True
    )
    
    # Increment used count
    db.attendance_codes.update_one(
        {'_id': code_record['_id']},
        {'$inc': {'used_count': 1}}
    )
    
    return jsonify({
        'success': True,
        'message': f'Attendance marked successfully for {code_record["date"]}!'
    })

@bp.route('/student/view-attendance', methods=['GET'])
def student_view_attendance():
    """Student attendance view page"""
    if 'student_id' not in session:
        return redirect(url_for('auth.student_login'))
    return render_template('student/view_attendance.html')

@bp.route('/student/records', methods=['GET'])
def get_student_attendance_records():
    """Get attendance records for logged-in student"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    student_id = session.get('student_id')
    
    # Get all attendance records for this student
    records = list(db.attendance.find({
        'student_id': student_id
    }).sort('date', -1))
    
    # Format records
    attendance_records = []
    for record in records:
        attendance_records.append({
            'date': record['date'],
            'status': record['status'],
            'marked_at': record['marked_at'].isoformat() if 'marked_at' in record else None,
            'verification_method': record.get('verification_method', 'unknown')
        })
    
    return jsonify({
        'success': True,
        'records': attendance_records
    })
