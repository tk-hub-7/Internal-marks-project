from flask import Blueprint, render_template, request, jsonify, session
from models import get_db, to_object_id
from datetime import datetime

bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@bp.route('/data', methods=['GET'])
def data_dashboard():
    """Data dashboard page"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    return render_template('faculty/data_dashboard.html')

@bp.route('/visualize', methods=['POST'])
def visualize_data():
    """Generate visualization data with charts"""
    if 'faculty_id' not in session:
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    import matplotlib
    matplotlib.use('Agg')  # Use non-GUI backend
    import matplotlib.pyplot as plt
    import io
    import base64
    
    data = request.get_json()
    filter_type = data.get('filter_type')
    filter_value = data.get('filter_value')
    analysis_type = data.get('analysis_type', 'marks')  # 'marks' or 'attendance'
    chart_type = data.get('chart_type', 'bar')
    branch = data.get('branch')
    semester = data.get('semester')
    
    db = get_db()
    charts = []
    
    try:
        if filter_type == 'subject' and branch and semester:
            # Get subject details
            subject = db.subjects.find_one({
                'subject_code': filter_value,
                'branch': branch,
                'year': semester
            })
            
            if not subject:
                return jsonify({
                    'success': False,
                    'message': 'Subject not found'
                }), 404
            
            subject_id = str(subject['_id'])
            
            if analysis_type == 'marks':
                # Get all marks for this subject
                marks_records = list(db.marks.find({'subject_id': subject_id}))
                
                if not marks_records:
                    return jsonify({
                        'success': False,
                        'message': 'No marks data available for this subject'
                    }), 404
                
                # Calculate distribution (marks out of 30)
                ranges = {
                    '0-12': 0,    # Fail (0-40%)
                    '12-18': 0,   # Pass (40-60%)
                    '18-22': 0,   # First Class (60-73%)
                    '22-27': 0,   # Distinction (73-90%)
                    '27-30': 0    # Outstanding (90-100%)
                }
                
                for record in marks_records:
                    best_marks = max(record.get('mid1_marks', 0), record.get('mid2_marks', 0))
                    if best_marks < 12:
                        ranges['0-12'] += 1
                    elif best_marks < 18:
                        ranges['12-18'] += 1
                    elif best_marks < 22:
                        ranges['18-22'] += 1
                    elif best_marks < 27:
                        ranges['22-27'] += 1
                    else:
                        ranges['27-30'] += 1
                
                # Create chart
                fig, ax = plt.subplots(figsize=(10, 6))
                labels = list(ranges.keys())
                values = list(ranges.values())
                
                if chart_type == 'pie':
                    ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90)
                    ax.set_title(f'Marks Distribution (Out of 30) - {subject["subject_name"]} ({branch} {semester})')
                else:
                    ax.bar(labels, values, color='skyblue')
                    ax.set_xlabel('Marks Range (Out of 30)')
                    ax.set_ylabel('Number of Students')
                    ax.set_title(f'Marks Distribution (Out of 30) - {subject["subject_name"]} ({branch} {semester})')
                    ax.grid(axis='y', alpha=0.3)
                
            elif analysis_type == 'attendance':
                # Get students in this branch and semester
                students = list(db.students.find({
                    'branch': branch,
                    'semester': semester
                }))
                
                if not students:
                    return jsonify({
                        'success': False,
                        'message': 'No students found for this branch and semester'
                    }), 404
                
                # Count total attendance codes generated for this branch and semester
                total_codes = db.attendance_codes.count_documents({
                    'branch': branch,
                    'semester': semester
                })
                
                if total_codes == 0:
                    return jsonify({
                        'success': False,
                        'message': 'No attendance codes generated yet for this branch and semester'
                    }), 404
                
                # Calculate attendance percentages based on codes generated
                attendance_ranges = {
                    '0-20%': 0,
                    '20-40%': 0,
                    '40-60%': 0,
                    '60-80%': 0,
                    '80-100%': 0
                }
                
                for student in students:
                    student_id = str(student['_id'])
                    # Count how many times this student marked attendance
                    present_count = db.attendance.count_documents({
                        'student_id': student_id,
                        'status': 'present'
                    })
                    
                    # Calculate percentage based on total codes generated
                    percentage = (present_count / total_codes) * 100
                    
                    if percentage < 20:
                        attendance_ranges['0-20%'] += 1
                    elif percentage < 40:
                        attendance_ranges['20-40%'] += 1
                    elif percentage < 60:
                        attendance_ranges['40-60%'] += 1
                    elif percentage < 80:
                        attendance_ranges['60-80%'] += 1
                    else:
                        attendance_ranges['80-100%'] += 1
                
                # Create chart
                fig, ax = plt.subplots(figsize=(10, 6))
                labels = list(attendance_ranges.keys())
                values = list(attendance_ranges.values())
                
                if chart_type == 'pie':
                    ax.pie(values, labels=labels, autopct='%1.1f%%', startangle=90)
                    ax.set_title(f'Attendance Distribution - {subject["subject_name"]} ({branch} {semester})\nTotal Classes: {total_codes}')
                else:
                    ax.bar(labels, values, color='lightgreen')
                    ax.set_xlabel('Attendance Percentage')
                    ax.set_ylabel('Number of Students')
                    ax.set_title(f'Attendance Distribution - {subject["subject_name"]} ({branch} {semester})\nTotal Classes: {total_codes}')
                    ax.grid(axis='y', alpha=0.3)
            
            # Convert plot to base64 image
            buf = io.BytesIO()
            plt.tight_layout()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            image_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            # Prepare student details for each range
            student_details = {}
            
            if analysis_type == 'marks':
                # Get student details for each marks range
                for record in marks_records:
                    best_marks = max(record.get('mid1_marks', 0), record.get('mid2_marks', 0))
                    student = db.students.find_one({'_id': to_object_id(record['student_id'])})
                    
                    if student:
                        range_key = None
                        if best_marks < 12:
                            range_key = '0-12'
                        elif best_marks < 18:
                            range_key = '12-18'
                        elif best_marks < 22:
                            range_key = '18-22'
                        elif best_marks < 27:
                            range_key = '22-27'
                        else:
                            range_key = '27-30'
                        
                        if range_key not in student_details:
                            student_details[range_key] = []
                        
                        student_details[range_key].append({
                            'name': student['name'],
                            'roll_number': student['roll_number'],
                            'marks': best_marks
                        })
            
            elif analysis_type == 'attendance':
                # Get student details for each attendance range
                for student in students:
                    student_id = str(student['_id'])
                    present_count = db.attendance.count_documents({
                        'student_id': student_id,
                        'status': 'present'
                    })
                    
                    percentage = (present_count / total_codes) * 100
                    
                    range_key = None
                    if percentage < 20:
                        range_key = '0-20%'
                    elif percentage < 40:
                        range_key = '20-40%'
                    elif percentage < 60:
                        range_key = '40-60%'
                    elif percentage < 80:
                        range_key = '60-80%'
                    else:
                        range_key = '80-100%'
                    
                    if range_key not in student_details:
                        student_details[range_key] = []
                    
                    student_details[range_key].append({
                        'name': student['name'],
                        'roll_number': student['roll_number'],
                        'attendance': f'{present_count}/{total_codes}',
                        'percentage': round(percentage, 1)
                    })
            
            charts.append({
                'title': f'{analysis_type.capitalize()} Analysis - {subject["subject_name"]}',
                'image': image_base64,
                'student_details': student_details,
                'analysis_type': analysis_type
            })
        
        return jsonify({
            'success': True,
            'charts': charts
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error generating chart: {str(e)}'
        }), 500
