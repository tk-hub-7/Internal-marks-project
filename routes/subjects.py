from flask import Blueprint, render_template, request, jsonify, session
from models import get_db, to_object_id
from datetime import datetime

bp = Blueprint('subjects', __name__, url_prefix='/subjects')

@bp.route('/manage', methods=['GET'])
def manage_subjects():
    """Manage subjects page"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    return render_template('faculty/manage_subjects.html')

@bp.route('/add', methods=['POST'])
def add_subject():
    """Add new subject"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    subject_name = data.get('subject_name')
    subject_code = data.get('subject_code')
    branch = data.get('branch')
    year = data.get('year')
    
    # Validate input
    if not all([subject_name, subject_code, branch, year]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Check if subject code already exists
    if db.subjects.find_one({'subject_code': subject_code}):
        return jsonify({'success': False, 'message': 'Subject code already exists'}), 400
    
    # Create subject record
    subject = {
        'subject_name': subject_name,
        'subject_code': subject_code,
        'branch': branch,
        'year': year,
        'created_at': datetime.utcnow()
    }
    
    result = db.subjects.insert_one(subject)
    
    return jsonify({
        'success': True,
        'message': 'Subject added successfully',
        'subject_id': str(result.inserted_id)
    })

@bp.route('/list', methods=['POST'])
def list_subjects():
    """Get subjects by branch and year"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    branch = data.get('branch')
    year = data.get('year')
    
    if not all([branch, year]):
        return jsonify({'success': False, 'message': 'Branch and year are required'}), 400
    
    db = get_db()
    
    # Find subjects
    subjects = list(db.subjects.find({
        'branch': branch,
        'year': year
    }).sort('subject_name', 1))
    
    # Convert to dict
    subjects_list = [{
        'id': str(s['_id']),
        '_id': str(s['_id']),
        'subject_name': s['subject_name'],
        'subject_code': s['subject_code'],
        'branch': s['branch'],
        'year': s['year']
    } for s in subjects]
    
    return jsonify({
        'success': True,
        'subjects': subjects_list
    })

@bp.route('/delete/<subject_id>', methods=['DELETE'])
def delete_subject(subject_id):
    """Delete subject"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    
    obj_id = to_object_id(subject_id)
    if not obj_id:
        return jsonify({'success': False, 'message': 'Invalid subject ID'}), 400
    
    result = db.subjects.delete_one({'_id': obj_id})
    
    if result.deleted_count == 0:
        return jsonify({'success': False, 'message': 'Subject not found'}), 404
    
    return jsonify({
        'success': True,
        'message': 'Subject deleted successfully'
    })

@bp.route('/get-by-filter', methods=['GET'])
def get_subjects_by_filter():
    """Get subjects by branch and semester (for dropdowns)"""
    branch = request.args.get('branch')
    semester = request.args.get('semester')
    
    if not branch or not semester:
        return jsonify({'success': False, 'message': 'Branch and semester are required'}), 400
    
    db = get_db()
    
    # Find subjects matching branch and semester
    subjects = list(db.subjects.find({
        'branch': branch,
        'year': semester  # year field stores semester in format like "1-1", "1-2", etc.
    }).sort('subject_code', 1))
    
    # Convert to list
    subjects_list = [{
        'subject_name': s['subject_name'],
        'subject_code': s['subject_code'],
        'branch': s['branch'],
        'year': s['year']
    } for s in subjects]
    
    return jsonify({
        'success': True,
        'subjects': subjects_list
    })
