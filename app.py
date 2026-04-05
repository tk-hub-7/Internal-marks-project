from flask import Flask, render_template, session, redirect, url_for
from flask_mail import Mail
from flask_bcrypt import Bcrypt
from config import Config
from models import init_db
from werkzeug.middleware.proxy_fix import ProxyFix
import os

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Add ProxyFix to correctly handle HTTPS headers from ngrok
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Initialize extensions
mail = Mail(app)
bcrypt = Bcrypt(app)

# Initialize MongoDB
init_db(app)

# Import routes
from routes import auth, students, subjects, marks, attendance, dashboard

# Register blueprints
app.register_blueprint(auth.bp)
app.register_blueprint(students.bp)
app.register_blueprint(subjects.bp)
app.register_blueprint(marks.bp)
app.register_blueprint(attendance.bp)
app.register_blueprint(dashboard.bp)

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/faculty/dashboard')
def faculty_dashboard():
    """Faculty dashboard - requires login"""
    if 'faculty_id' not in session:
        return redirect(url_for('auth.faculty_login'))
    return render_template('faculty/dashboard.html', faculty_name=session.get('faculty_name'))

@app.route('/student/dashboard')
def student_dashboard():
    """Student dashboard - requires login"""
    if 'student_id' not in session:
        return redirect(url_for('auth.student_login'))
    return render_template('student/dashboard.html', student_name=session.get('student_name'))

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
