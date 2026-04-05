from flask import Blueprint, render_template, request, jsonify, session, send_file, redirect, url_for
from models import get_db, to_object_id
from datetime import datetime

bp = Blueprint('marks', __name__, url_prefix='/marks')

@bp.route('/entry', methods=['GET'])
def marks_entry():
    """Marks entry page"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    return render_template('faculty/marks_entry.html')

@bp.route('/students', methods=['POST'])
def get_students_for_marks():
    """Get students for marks entry"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    branch = data.get('branch')
    semester = data.get('year')  # This is actually semester code now (1-1, 1-2, etc.)
    subject_id = data.get('subject_id')
    
    if not all([branch, semester, subject_id]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    db = get_db()
    
    # Get students for this semester
    students = list(db.students.find({
        'branch': branch,
        'semester': semester
    }).sort('roll_number', 1))
    
    # Get existing marks
    students_list = []
    for student in students:
        marks = db.marks.find_one({
            'student_id': str(student['_id']),
            'subject_id': subject_id
        })
        
        students_list.append({
            'id': str(student['_id']),
            '_id': str(student['_id']),
            'name': student['name'],
            'roll_number': student['roll_number'],
            'semester': student['semester'],
            'branch': student['branch'],
            'mid1_marks': marks['mid1_marks'] if marks else 0,
            'mid2_marks': marks['mid2_marks'] if marks else 0
        })
    
    return jsonify({
        'success': True,
        'students': students_list
    })

@bp.route('/save', methods=['POST'])
def save_marks():
    """Save marks for students"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    subject_id = data.get('subject_id')
    marks_data = data.get('marks_data')
    
    if not all([subject_id, marks_data]):
        return jsonify({'success': False, 'message': 'Invalid data'}), 400
    
    db = get_db()
    
    # Save marks for each student
    for mark in marks_data:
        student_id = mark.get('student_id')
        mid1 = mark.get('mid1_marks', 0)
        mid2 = mark.get('mid2_marks', 0)
        
        # Validate marks
        if not (0 <= mid1 <= 30 and 0 <= mid2 <= 30):
            return jsonify({'success': False, 'message': 'Marks must be between 0 and 30'}), 400
        
        # Get student
        obj_id = to_object_id(student_id)
        if not obj_id:
            continue
            
        student = db.students.find_one({'_id': obj_id})
        if not student:
            continue
        
        # Update or insert marks
        db.marks.update_one(
            {
                'student_id': student_id,
                'subject_id': subject_id
            },
            {
                '$set': {
                    'student_id': student_id,
                    'subject_id': subject_id,
                    'semester': student['semester'],
                    'branch': student['branch'],
                    'mid1_marks': mid1,
                    'mid2_marks': mid2,
                    'updated_at': datetime.utcnow()
                },
                '$setOnInsert': {
                    'created_at': datetime.utcnow()
                }
            },
            upsert=True
        )
    
    return jsonify({
        'success': True,
        'message': 'Marks saved successfully'
    })

@bp.route('/report-data', methods=['POST'])
def get_report_data():
    """Get marks data for report generation"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    data = request.get_json()
    semester = data.get('semester')
    branch = data.get('branch')
    
    if not all([semester, branch]):
        return jsonify({'success': False, 'message': 'Semester and branch are required'}), 400
    
    db = get_db()
    
    # Get all students for this semester and branch
    students = list(db.students.find({
        'semester': semester,
        'branch': branch
    }).sort('roll_number', 1))
    
    # Get all subjects for this semester and branch
    subjects = list(db.subjects.find({
        'year': semester,
        'branch': branch
    }).sort('subject_code', 1))
    
    # Prepare report data
    report_data = []
    
    for student in students:
        student_obj = {
            'roll_number': student['roll_number'],
            'student_name': student['name'],
            'subjects': []
        }
        
        # Get marks for each subject (in consistent order)
        for subject in subjects:
            marks = db.marks.find_one({
                'student_id': str(student['_id']),
                'subject_id': str(subject['_id'])
            })
            
            mid1 = marks.get('mid1_marks', 0) if marks else 0
            mid2 = marks.get('mid2_marks', 0) if marks else 0
            
            # Best of two logic
            best_marks = max(mid1, mid2)
            
            student_obj['subjects'].append({
                'subject_code': subject['subject_code'],
                'subject_name': subject['subject_name'],
                'mid1': mid1,
                'mid2': mid2,
                'best_marks': best_marks
            })
        
        report_data.append(student_obj)
    
    return jsonify({
        'success': True,
        'report': report_data
    })

@bp.route('/download', methods=['GET'])
def download_report():
    """Download marks report as Excel"""
    if 'faculty_id' not in session:
        return redirect(url_for('auth.faculty_login'))
    
    semester = request.args.get('semester')
    branch = request.args.get('branch')
    
    if not all([semester, branch]):
        return "Semester and branch are required", 400
        
    db = get_db()
    
    # Get all students for this semester and branch
    students = list(db.students.find({
        'semester': semester,
        'branch': branch
    }).sort('roll_number', 1))
    
    # Get all subjects for this semester and branch
    subjects = list(db.subjects.find({
        'year': semester,
        'branch': branch
    }).sort('subject_code', 1))
    
    # Prepare data for DataFrame
    data = []
    
    for student in students:
        row = {
            'Roll Number': student['roll_number'],
            'Name': student['name']
        }
        
        for subject in subjects:
            marks = db.marks.find_one({
                'student_id': str(student['_id']),
                'subject_id': str(subject['_id'])
            })
            
            mid1 = marks.get('mid1_marks', 0) if marks else 0
            mid2 = marks.get('mid2_marks', 0) if marks else 0
            best_marks = max(mid1, mid2)
            
            row[f"{subject['subject_code']}"] = best_marks
            
        data.append(row)
    
    if not data:
        return "No data found for the selected semester and branch", 404
        
    try:
        import pandas as pd
        import io
        
        df = pd.DataFrame(data)
        
        # Save to buffer
        output = io.BytesIO()
        # Use openpyxl as engine
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name=f'Marks {branch} {semester}')
            
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'Marks_Report_{branch}_{semester}.xlsx'
        )
    except Exception as e:
        print(f"Error generating Excel: {str(e)}")
        return f"Error generating report: {str(e)}", 500

@bp.route('/report', methods=['GET'])
def marks_report():
    """Marks report page"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    return render_template('faculty/marks_report.html')

@bp.route('/student/view', methods=['GET'])
def student_view_marks():
    """Student view marks page"""
    if 'student_id' not in session:
        return redirect(url_for('auth.student_login'))
    return render_template('student/view_marks.html')

@bp.route('/student/data', methods=['GET'])
def student_marks_data():
    """Get marks data for logged-in student"""
    if 'student_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    db = get_db()
    
    # Get student info from session
    student_id = session.get('student_id')
    student_roll = session.get('student_roll')
    student_semester = session.get('student_semester')
    student_branch = session.get('student_branch')
    
    # Get student details
    student = db.students.find_one({'_id': to_object_id(student_id)})
    if not student:
        return jsonify({'success': False, 'message': 'Student not found'}), 404
    
    # Get all subjects for this semester and branch
    subjects = list(db.subjects.find({
        'year': student_semester,
        'branch': student_branch
    }).sort('subject_code', 1))
    
    # Get marks for each subject
    marks_list = []
    for subject in subjects:
        marks = db.marks.find_one({
            'student_id': student_id,
            'subject_id': str(subject['_id'])
        })
        
        mid1 = marks.get('mid1_marks', 0) if marks else 0
        mid2 = marks.get('mid2_marks', 0) if marks else 0
        best_marks = max(mid1, mid2)
        
        marks_list.append({
            'subject_code': subject['subject_code'],
            'subject_name': subject['subject_name'],
            'mid1': mid1,
            'mid2': mid2,
            'best_marks': best_marks
        })
    
    return jsonify({
        'success': True,
        'student': {
            'name': student['name'],
            'roll_number': student['roll_number'],
            'semester': student['semester'],
            'branch': student['branch']
        },
        'marks': marks_list
    })

