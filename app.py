import os
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-only-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///saraconnect.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True); name = db.Column(db.String(120), nullable=False); register_no = db.Column(db.String(40), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False); year = db.Column(db.String(20), nullable=False); email = db.Column(db.String(120), unique=True, nullable=False); phone = db.Column(db.String(20), nullable=False); password_hash = db.Column(db.String(255)); created_at = db.Column(db.DateTime, default=datetime.utcnow)
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True); title = db.Column(db.String(160), nullable=False); event_date = db.Column(db.DateTime, nullable=False); venue = db.Column(db.String(160), nullable=False); category = db.Column(db.String(60), nullable=False); description = db.Column(db.Text, nullable=False); seats = db.Column(db.Integer, default=100)
class Faculty(db.Model):
    id = db.Column(db.Integer, primary_key=True); name = db.Column(db.String(120), nullable=False); department = db.Column(db.String(100), nullable=False); email = db.Column(db.String(120), nullable=False); office_location = db.Column(db.String(120)); photo_url = db.Column(db.String(500))
class Club(db.Model):
    id = db.Column(db.Integer, primary_key=True); name = db.Column(db.String(120), nullable=False); description = db.Column(db.Text, nullable=False); coordinator = db.Column(db.String(120)); icon = db.Column(db.String(60), default='fa-people-group')
class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True); student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False); event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False); timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    student = db.relationship('Student', backref='registrations'); event = db.relationship('Event', backref='registrations')

DEPARTMENTS = ['Artificial Intelligence & Data Science','Computer Science & Engineering','CSE (AI & ML)','Information Technology','Electronics & Communication','Electrical & Electronics','Mechanical Engineering','Civil Engineering','Instrumentation & Control']
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'): flash('Please sign in to access the admin panel.', 'warning'); return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated
def seed():
    if Event.query.count(): return
    soon = datetime.now() + timedelta(days=7)
    db.session.add_all([Event(title='Freshers Connect 2026', event_date=soon, venue='Silver Jubilee Auditorium', category='Campus', description='Your energetic first welcome to campus life, mentors and communities.', seats=400), Event(title='CodeSprint: AI Edition', event_date=soon+timedelta(days=6), venue='Computer Centre', category='Technology', description='Build a thoughtful solution with friends in a guided beginner hackathon.', seats=120), Event(title='Club Carnival', event_date=soon+timedelta(days=13), venue='Main Quadrangle', category='Culture', description='Discover the teams, stages, projects and people that make campus memorable.', seats=600)])
    db.session.add_all([Club(name='Innovation Hub', description='Prototype, pitch and turn curious ideas into real projects.', coordinator='Faculty Coordinator', icon='fa-lightbulb'), Club(name='Code Collective', description='A welcoming peer community for builders, hackers and learners.', coordinator='Faculty Coordinator', icon='fa-code'), Club(name='Rhythm & Arts', description='Perform, create and celebrate campus culture together.', coordinator='Faculty Coordinator', icon='fa-music'), Club(name='NSS & Social Impact', description='Serve communities and make small actions matter.', coordinator='Faculty Coordinator', icon='fa-heart')])
    db.session.add_all([Faculty(name='Dr. A. Priya', department='Computer Science & Engineering', email='cse@saranathan.ac.in', office_location='CSE Block'), Faculty(name='Dr. R. Karthik', department='Artificial Intelligence & Data Science', email='aids@saranathan.ac.in', office_location='AI&DS Block'), Faculty(name='Dr. S. Meena', department='Electronics & Communication', email='ece@saranathan.ac.in', office_location='ECE Block')])
    db.session.commit()
@app.context_processor
def inject(): return {'departments': DEPARTMENTS, 'now': datetime.now()}
@app.route('/')
def home(): return render_template('home.html', events=Event.query.order_by(Event.event_date).limit(3).all(), clubs=Club.query.limit(4).all())
@app.route('/events')
def events(): return render_template('events.html', events=Event.query.order_by(Event.event_date).all())
@app.route('/clubs')
def clubs(): return render_template('clubs.html', clubs=Club.query.all())
@app.route('/faculty')
def faculty(): return render_template('faculty.html', faculty=Faculty.query.all())
@app.route('/timetable')
def timetable(): return render_template('timetable.html')
@app.route('/assistant')
def assistant_page(): return render_template('assistant.html')
@app.post('/api/chat')
def chat():
    message = request.json.get('message','').strip()
    if not message: return jsonify(error='Please enter a question.'), 400
    context = 'SaraConnect is the Saranathan College of Engineering freshers portal. It has departments: ' + ', '.join(DEPARTMENTS) + '. Campus facilities include library, hostel, canteen, transport, NSS and sports. Keep replies concise, helpful and do not invent official details. '
    key = os.getenv('GEMINI_API_KEY')
    if key:
        try:
            from google import genai
            client = genai.Client(api_key=key); response = client.models.generate_content(model=os.getenv('GEMINI_MODEL','gemini-2.0-flash'), contents=context+'\nStudent: '+message)
            return jsonify(reply=response.text)
        except Exception: pass
    return jsonify(reply='I can help you get started! For '+message.lower()+', explore Events, Clubs, Faculty or the timetable. Add GEMINI_API_KEY in your .env to enable live AI answers.')
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        d=request.form
        try:
            student=Student(name=d['name'],register_no=d['register_no'],department=d['department'],year=d['year'],email=d['email'],phone=d['phone'],password_hash=generate_password_hash(d['password']))
            db.session.add(student); db.session.flush()
            if d.get('event_id'): db.session.add(Registration(student_id=student.id,event_id=int(d['event_id'])))
            db.session.commit(); session['student_id']=student.id; flash('Welcome to SaraConnect! Your profile is ready.', 'success'); return redirect(url_for('dashboard'))
        except Exception:
            db.session.rollback(); flash('That register number or email is already registered.', 'danger')
    return render_template('register.html', events=Event.query.order_by(Event.event_date).all())
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        student=Student.query.filter_by(email=request.form['email']).first()
        if student and student.password_hash and check_password_hash(student.password_hash,request.form['password']): session['student_id']=student.id; return redirect(url_for('dashboard'))
        flash('Incorrect email or password.', 'danger')
    return render_template('login.html')
@app.route('/dashboard')
def dashboard():
    if not session.get('student_id'): return redirect(url_for('login'))
    student=db.session.get(Student,session['student_id']); return render_template('dashboard.html', student=student, registrations=student.registrations)
@app.post('/events/<int:event_id>/join')
def join_event(event_id):
    if not session.get('student_id'): return redirect(url_for('register', event_id=event_id))
    if not Registration.query.filter_by(student_id=session['student_id'],event_id=event_id).first(): db.session.add(Registration(student_id=session['student_id'],event_id=event_id)); db.session.commit(); flash('You are registered!', 'success')
    return redirect(url_for('dashboard'))
@app.route('/contact', methods=['GET','POST'])
def contact():
    if request.method=='POST': flash('Thanks — the SaraConnect team will get back to you.', 'success'); return redirect(url_for('contact'))
    return render_template('contact.html')
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method=='POST' and request.form['username']==os.getenv('ADMIN_USERNAME','admin') and request.form['password']==os.getenv('ADMIN_PASSWORD','admin123'): session['admin']=True; return redirect(url_for('admin'))
    if request.method=='POST': flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')
@app.route('/admin')
@admin_required
def admin(): return render_template('admin.html', events=Event.query.all(), students=Student.query.all(), registrations=Registration.query.all())
@app.post('/admin/events')
@admin_required
def add_event():
    d=request.form; db.session.add(Event(title=d['title'],event_date=datetime.fromisoformat(d['event_date']),venue=d['venue'],category=d['category'],description=d['description'],seats=int(d.get('seats',100)))); db.session.commit(); flash('Event added.', 'success'); return redirect(url_for('admin'))
@app.post('/admin/events/<int:event_id>/delete')
@admin_required
def delete_event(event_id):
    event=db.session.get(Event,event_id); db.session.delete(event); db.session.commit(); flash('Event deleted.', 'success'); return redirect(url_for('admin'))
@app.post('/admin/faculty')
@admin_required
def add_faculty():
    d=request.form; db.session.add(Faculty(name=d['name'], department=d['department'], email=d['email'], office_location=d.get('office_location'))); db.session.commit(); flash('Faculty member added.', 'success'); return redirect(url_for('admin'))
@app.post('/admin/clubs')
@admin_required
def add_club():
    d=request.form; db.session.add(Club(name=d['name'], description=d['description'], coordinator=d.get('coordinator'), icon='fa-people-group')); db.session.commit(); flash('Club added.', 'success'); return redirect(url_for('admin'))
@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('home'))

# Initialise the selected database for both `python app.py` and Gunicorn deployments.
with app.app_context():
    db.create_all()
    seed()

if __name__ == '__main__':
    app.run(debug=True)
