import random
import string
from datetime import datetime, timedelta
from flask_mail import Message
from flask import current_app
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
import pandas as pd
import io
import base64
from io import BytesIO
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
import seaborn as sns

def generate_otp(length=6):
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))

def send_email(mail, to_email, subject, body):
    """Send email using Flask-Mail"""
    try:
        msg = Message(
            subject=subject,
            recipients=[to_email],
            body=body
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email error: {str(e)}")
        print(f"--------------------------------------------------")
        print(f"DEV MODE - EMAIL SIMULATION")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        print(f"--------------------------------------------------")
        return True  # Return True to simulate success in dev mode

def generate_form_token():
    """Generate a unique token for form links"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=32))

def create_attendance_excel(attendance_data):
    """Create Excel file for attendance data"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Attendance Report"
    
    # Header styling
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    
    # Headers
    headers = ['Roll Number', 'Student Name', 'Date', 'Status', 'Method', 'Modified By']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, record in enumerate(attendance_data, 2):
        ws.cell(row=row, column=1, value=record.get('roll_number', ''))
        ws.cell(row=row, column=2, value=record.get('student_name', ''))
        ws.cell(row=row, column=3, value=record.get('date', ''))
        ws.cell(row=row, column=4, value=record.get('status', ''))
        ws.cell(row=row, column=5, value=record.get('method', ''))
        ws.cell(row=row, column=6, value=record.get('modified_by', ''))
    
    # Adjust column widths
    for col in range(1, 7):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output

def create_marks_excel(marks_data):
    """Create Excel file for marks report"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Marks Report"
    
    # Header styling
    header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    
    # Dynamic headers based on subjects
    headers = ['Roll Number', 'Student Name']
    if marks_data:
        # Get all subjects from first student
        subjects = [s['subject_name'] for s in marks_data[0].get('subjects', [])]
        headers.extend(subjects)
        headers.append('Total')
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, record in enumerate(marks_data, 2):
        ws.cell(row=row, column=1, value=record.get('roll_number', ''))
        ws.cell(row=row, column=2, value=record.get('student_name', ''))
        
        col = 3
        total = 0
        for subject in record.get('subjects', []):
            best_marks = subject.get('best_marks', 0)
            ws.cell(row=row, column=col, value=best_marks)
            total += best_marks
            col += 1
        
        ws.cell(row=row, column=col, value=total)
    
    # Adjust column widths
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 18
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output

def create_eligible_students_excel(students_data):
    """Create Excel file for eligible students (>75% attendance)"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Eligible Students"
    
    # Header styling
    header_fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    header_font = Font(bold=True, color="000000", size=12)
    
    # Headers
    headers = ['Roll Number', 'Student Name', 'Semester', 'Branch', 'Attendance %', 'Status']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Data
    for row, record in enumerate(students_data, 2):
        ws.cell(row=row, column=1, value=record.get('roll_number', ''))
        ws.cell(row=row, column=2, value=record.get('student_name', ''))
        ws.cell(row=row, column=3, value=record.get('semester', ''))
        ws.cell(row=row, column=4, value=record.get('branch', ''))
        ws.cell(row=row, column=5, value=f"{record.get('attendance_percentage', 0):.2f}%")
        ws.cell(row=row, column=6, value=record.get('status', ''))
    
    # Adjust column widths
    for col in range(1, 7):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20
    
    # Save to BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output

def create_chart_image(chart_type, data, title, labels):
    """Create chart image for data visualization"""
    plt.figure(figsize=(10, 6))
    
    # Set style
    sns.set_style("whitegrid")
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E2']
    
    if chart_type == 'pie':
        plt.pie(data, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        plt.axis('equal')
    elif chart_type == 'bar':
        plt.bar(labels, data, color=colors[:len(data)])
        plt.xticks(rotation=45, ha='right')
        plt.ylabel('Count')
    
    plt.title(title, fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    
    # Save to BytesIO
    output = BytesIO()
    plt.savefig(output, format='png', dpi=150, bbox_inches='tight')
    output.seek(0)
    plt.close()
    
    # Convert to base64
    img_base64 = base64.b64encode(output.read()).decode()
    return f"data:image/png;base64,{img_base64}"

def calculate_attendance_percentage(student_id, attendance_collection):
    """Calculate attendance percentage for a student"""
    total_days = attendance_collection.count_documents({'student_id': student_id})
    if total_days == 0:
        return 0
    
    present_days = attendance_collection.count_documents({
        'student_id': student_id,
        'status': 'present'
    })
    
    return (present_days / total_days) * 100

def get_best_marks(mid1, mid2):
    """Get the best marks from two mids"""
    return max(mid1 or 0, mid2 or 0)
