
# from dotenv import load_dotenv
# load_dotenv()
# import os
# from werkzeug.utils import secure_filename
# from flask import send_from_directory, abort
# from flask import Flask, render_template, request, redirect, url_for, session,jsonify,flash
# import mysql.connector
# # from werkzeug.security import generate_password_hash
# from werkzeug.security import generate_password_hash, check_password_hash

# app = Flask(__name__)

# app.secret_key = os.getenv("FLASK_SECRET_KEY")
import os
from dotenv import load_dotenv

# Load .env from the same folder as app.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH)

from werkzeug.utils import secure_filename
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, flash,
    send_from_directory, abort
)
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY was not loaded. Check your .env file.")

print("Flask secret key loaded successfully.")

print("Secret key loaded:", bool(app.secret_key))

# Medical Report Upload Configuration
UPLOAD_FOLDER = os.path.join(
    app.root_path, 'uploads', 'reports'
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}
def detect_intent(message):

    message = message.lower().strip()

    # Appointment booking
    if any(word in message for word in [
        "appointment", "book", "schedule", "reserve"
    ]):
        return "BOOK_APPOINTMENT"

    # Find doctors
    elif any(word in message for word in [
        "doctor", "doctors", "specialist", "cardiologist",
        "neurologist", "dermatologist", "physician"
    ]):
        return "VIEW_DOCTORS"

    # Medical reports
    elif any(word in message for word in [
        "report", "reports", "medical record", "test result"
    ]):
        return "VIEW_REPORTS"

    # Patient profile
    elif any(word in message for word in [
        "profile", "my details", "personal information"
    ]):
        return "VIEW_PROFILE"

    # Appointment history
    elif any(word in message for word in [
        "history", "previous booking", "past appointment"
    ]):
        return "APPOINTMENT_HISTORY"

    else:
        return "UNKNOWN"

# MySQL Database Connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="rhgng",
        database="hospital_db"
    )

@app.route('/')
def home():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM doctors")
    doctors = cursor.fetchall()

    cursor.execute("SELECT * FROM departments")
    departments = cursor.fetchall()

    cursor.close()
    conn.close()

    # return render_template('index.html', doctors=doctors)
    return render_template(
    'index.html',
    doctors=doctors,
    departments=departments
)

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['full_name'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        password = request.form['password']

        hashed_password = generate_password_hash(password)

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        try:
            # Check whether email is already registered
            cursor.execute(
                "SELECT patient_id FROM patients WHERE email = %s",
                (email,)
            )

            existing_patient = cursor.fetchone()

            if existing_patient:
                return render_template(
                    'register.html',
                    error="This email is already registered. Please log in.",
                    entered_name=name,
                    entered_email=email,
                    entered_phone=phone
                )

            # Insert new patient
            cursor.execute("""
                INSERT INTO patients
                (full_name, email, phone, password_hash)
                VALUES (%s, %s, %s, %s)
            """, (name, email, phone, hashed_password))

            db.commit()

            return render_template(
                'register.html',
                success="Registration successful! You can now log in."
            )

        except Exception:
            db.rollback()

            return render_template(
                'register.html',
                error="Registration could not be completed. Please try again.",
                entered_name=name,
                entered_email=email,
                entered_phone=phone
            )

        finally:
            cursor.close()
            db.close()

    return render_template('register.html')

@app.route('/appointment', methods=['GET', 'POST'])
def appointment():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        doctor_name = request.form['doctor_name']
        appointment_date = request.form['appointment_date']
        appointment_time = request.form['appointment_time']
        reason = request.form['reason']

        patient_id = session['patient_id']

        db = get_db_connection()
        cursor = db.cursor()

        query = """
        INSERT INTO appointments
        (patient_id, doctor_name, appointment_date, appointment_time, reason)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            patient_id,
            doctor_name,
            appointment_date,
            appointment_time,
            reason
        )

        cursor.execute(query, values)
        db.commit()

        cursor.close()
        db.close()

        return redirect(url_for('appointment', booked=1))

    success = request.args.get('booked')

    return render_template(
        'appointment.html',
        success=success
    )

@app.route('/appointment-history')
def appointment_history():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    patient_id = session['patient_id']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    query = """
    SELECT * FROM appointments
    WHERE patient_id = %s
    ORDER BY appointment_date DESC
    """

    cursor.execute(query, (patient_id,))

    appointments = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'appointment_history.html',
        appointments=appointments
    )
@app.route('/doctors')
def doctors():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM doctors")

    doctors = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'doctors.html',
        doctors=doctors
    )
@app.route('/medical-reports')
def medical_reports():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    patient_id = session['patient_id']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    query = """
    SELECT * FROM medical_reports
    WHERE patient_id = %s
    ORDER BY report_date DESC
    """

    cursor.execute(query, (patient_id,))

    reports = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'medical_reports.html',
        reports=reports
    )
@app.route('/doctor-upload-report/<int:patient_id>', methods=['POST'])
def doctor_upload_report(patient_id):

    # Check doctor login
    if 'doctor_id' not in session or session.get('role') != 'doctor':
        return redirect(url_for('doctor_login'))

    # Get form details
    report_name = request.form.get('report_name', '').strip()
    report_type = request.form.get('report_type', '').strip()
    description = request.form.get('description', '').strip()

    report_file = request.files.get('report_file')

    # Check file
    if not report_file or report_file.filename == '':
        return "Please select a report file.", 400

    # Check allowed extension
    allowed_extensions = {'pdf', 'png', 'jpg', 'jpeg'}

    filename = secure_filename(report_file.filename)

    if '.' not in filename:
        return "Invalid file format.", 400

    extension = filename.rsplit('.', 1)[1].lower()

    if extension not in allowed_extensions:
        return "Only PDF, PNG, JPG and JPEG files are allowed.", 400

    # Check patient exists
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT patient_id FROM patients WHERE patient_id = %s",
        (patient_id,)
    )

    patient = cursor.fetchone()

    if not patient:
        cursor.close()
        db.close()
        return "Patient not found.", 404

    try:
        # Create unique filename
        import uuid

        unique_filename = f"{uuid.uuid4().hex}_{filename}"

        # Save file
        report_file.save(
            os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        )

        # Save report details in database
        cursor.execute("""
            INSERT INTO medical_reports
            (patient_id, report_name, report_type, report_date,
             description, file_path)
            VALUES (%s, %s, %s, CURDATE(), %s, %s)
        """, (
            patient_id,
            report_name,
            report_type,
            description,
            unique_filename
        ))

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()

    return redirect(url_for(
        'doctor_search_patient',
        patient_id=patient_id,
        uploaded=1
    ))
# VIEW MEDICAL REPORT
# =====================================
# VIEW MEDICAL REPORT
# =====================================

@app.route('/view-medical-report/<int:report_id>')
def view_medical_report(report_id):

    is_patient = 'patient_id' in session

    is_front_desk = (
        session.get('role') == 'front_desk'
        and 'front_desk_id' in session
    )

    if not is_patient and not is_front_desk:
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT file_path
        FROM medical_reports
        WHERE report_id = %s
    """, (report_id,))

    report = cursor.fetchone()

    cursor.close()
    db.close()

    if not report or not report['file_path']:
        abort(404)

    filename = os.path.basename(report['file_path'])

    return send_from_directory(
        app.config['UPLOAD_FOLDER'],
        filename,
        as_attachment=False
    )
@app.route('/profile')
def profile():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    patient_id = session['patient_id']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    query = "SELECT * FROM patients WHERE patient_id = %s"

    cursor.execute(query, (patient_id,))

    patient = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template(
        'profile.html',
        patient=patient
    )
@app.route('/assistant')
def assistant():
    if 'patient_id' not in session:
        return redirect(url_for('login'))

    return render_template('assistant.html')


@app.route('/assistant-command', methods=['POST'])
def assistant_command():

    if 'patient_id' not in session:
        return jsonify({
            "response": "Please log in first."
        }), 401

    data = request.get_json()
    message = data.get('message', '')
    intent = detect_intent(message)

    if intent == "BOOK_APPOINTMENT":
        return jsonify({
            "intent": intent,
            "response": "Opening appointment booking page.",
            "redirect": "/appointment"
        })

    elif intent == "VIEW_DOCTORS":
        return jsonify({
            "intent": intent,
            "response": "Showing available doctors.",
            "redirect": "/doctors"
        })

    elif intent == "VIEW_REPORTS":
        return jsonify({
            "intent": intent,
            "response": "Opening your medical reports.",
            "redirect": "/medical-reports"
        })

    elif intent == "VIEW_PROFILE":
        return jsonify({
            "intent": intent,
            "response": "Opening your profile.",
            "redirect": "/profile"
        })

    elif intent == "APPOINTMENT_HISTORY":
        return jsonify({
            "intent": intent,
            "response": "Opening your appointment history.",
            "redirect": "/appointment-history"
        })

    else:
        return jsonify({
            "intent": "UNKNOWN",
            "response": "Sorry, I couldn't understand your request. Could you please rephrase it?",
            "redirect": None
        })

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        try:
            query = "SELECT * FROM patients WHERE email = %s"
            cursor.execute(query, (email,))

            patient = cursor.fetchone()

        finally:
            cursor.close()
            db.close()

        if patient and check_password_hash(patient['password_hash'], password):

            session['patient_id'] = patient['patient_id']
            session['patient_name'] = patient['full_name']

            return redirect(url_for('dashboard'))

        else:
            flash('Invalid email or password. Please try again.', 'error')

            return render_template('login.html', entered_email=email)

    return render_template('login.html')
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('login'))
@app.route('/chatbot')
def chatbot():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    return render_template('chatbot.html')
@app.route('/consultation-history')
def consultation_history():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            mh.*,
            d.doctor_name,
            d.specialization
        FROM medical_history mh
        JOIN doctors d
        ON mh.doctor_id = d.doctor_id
        WHERE mh.patient_id = %s
        ORDER BY mh.consultation_date DESC
    """, (session['patient_id'],))

    consultations = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        'consultation_history.html',
        consultations=consultations
    )

@app.route('/dashboard')
def dashboard():

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # Fetch consultation history
    cursor.execute("""
        SELECT
            mh.diagnosis,
            mh.symptoms,
            mh.treatment,
            mh.prescription,
            mh.description,
            mh.consultation_date,
            d.doctor_name,
            d.specialization
        FROM medical_history mh
        JOIN doctors d
        ON mh.doctor_id = d.doctor_id
        WHERE mh.patient_id = %s
        ORDER BY mh.consultation_date DESC
    """, (session['patient_id'],))

    consultations = cursor.fetchall()


    # Fetch appointment history
    cursor.execute("""
        SELECT
            appointment_id,
            doctor_name,
            appointment_date,
            appointment_time,
            reason,
            status,
            payment_status,
            payment_method,
            payment_date,
            payment_time,
            cancellation_reason
        FROM appointments
        WHERE patient_id = %s
        ORDER BY appointment_date DESC, appointment_time DESC
    """, (session['patient_id'],))

    appointments = cursor.fetchall()


    cursor.close()
    db.close()

    return render_template(
        'dashboard.html',
        patient_name=session['patient_name'],
        patient_id=session['patient_id'],
        consultations=consultations,
        appointments=appointments
    )
# DOCTOR LOGIN

@app.route('/doctor-login', methods=['GET', 'POST'])
def doctor_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        query = "SELECT * FROM doctors WHERE email = %s"
        cursor.execute(query, (email,))

        doctor = cursor.fetchone()

        cursor.close()
        db.close()

        if doctor and doctor['password_hash'] and check_password_hash(
            doctor['password_hash'], password
        ):

            session.clear()

            session['doctor_id'] = doctor['doctor_id']
            session['doctor_name'] = doctor['doctor_name']
            session['role'] = 'doctor'

            return redirect(url_for('doctor_dashboard'))

        else:
            return render_template(
                'doctor_login.html',
                error="Invalid email or password"
            )

    return render_template('doctor_login.html')
@app.route('/doctor-consultation/<int:patient_id>', methods=['GET', 'POST'])
def doctor_consultation(patient_id):

    if 'doctor_id' not in session or session.get('role') != 'doctor':
        return redirect(url_for('doctor_login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:
        doctor_id = session['doctor_id']

        # Get patient details
        cursor.execute("""
            SELECT *
            FROM patients
            WHERE patient_id = %s
        """, (patient_id,))

        patient = cursor.fetchone()

        if not patient:
            return "Patient not found.", 404

        # Get doctor's specialization
        cursor.execute("""
            SELECT specialization
            FROM doctors
            WHERE doctor_id = %s
        """, (doctor_id,))

        doctor = cursor.fetchone()

        if not doctor:
            return "Doctor not found.", 404

        specialization = doctor['specialization']

        if request.method == 'POST':

            # Get selected appointment ID
            appointment_id = request.form.get(
                'appointment_id', ''
            ).strip()

            if not appointment_id.isdigit():
                return "Please select a valid Appointment ID.", 400

            appointment_id = int(appointment_id)

            # IMPORTANT: Validate appointment BEFORE saving consultation
            cursor.execute("""
                SELECT appointment_id, patient_id, status
                FROM appointments
                WHERE appointment_id = %s
                AND patient_id = %s
                AND doctor_name = %s
                AND status IN ('Pending', 'Confirmed')
                FOR UPDATE
            """, (
                appointment_id,
                patient_id,
                specialization
            ))

            appointment = cursor.fetchone()

            # Reject if appointment does not match
            if not appointment:
                db.rollback()

                return (
                    "Appointment ID does not match this patient "
                    "or doctor. Consultation was not saved.",
                    400
                )

            # Get consultation details
            diagnosis = request.form.get('diagnosis', '').strip()
            symptoms = request.form.get('symptoms', '').strip()
            treatment = request.form.get('treatment', '').strip()
            prescription = request.form.get('prescription', '').strip()
            description = request.form.get('description', '').strip()

            # Save consultation against the exact appointment
            cursor.execute("""
                INSERT INTO medical_history
                (
                    patient_id,
                    appointment_id,
                    doctor_id,
                    diagnosis,
                    symptoms,
                    treatment,
                    prescription,
                    description
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                patient_id,
                appointment_id,
                doctor_id,
                diagnosis,
                symptoms,
                treatment,
                prescription,
                description
            ))

            # Complete ONLY the matching appointment
            cursor.execute("""
                UPDATE appointments
                SET status = 'Completed'
                WHERE appointment_id = %s
                AND patient_id = %s
                AND status IN ('Pending', 'Confirmed')
            """, (
                appointment_id,
                patient_id
            ))

            # Commit both operations together
            db.commit()

            return redirect(url_for(
                'doctor_search_patient',
                patient_id=patient_id,
                saved=1
            ))

        # Display only this patient's active appointments
        # matching the logged-in doctor's specialization
        cursor.execute("""
            SELECT
                appointment_id,
                appointment_date,
                appointment_time,
                doctor_name,
                status
            FROM appointments
            WHERE patient_id = %s
            AND doctor_name = %s
            AND status IN ('Pending', 'Confirmed')
            ORDER BY appointment_date DESC,
                     appointment_time DESC,
                     appointment_id DESC
        """, (
            patient_id,
            specialization
        ))

        appointments = cursor.fetchall()

        return render_template(
            'doctor_consultation.html',
            patient=patient,
            appointments=appointments
        )

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()
@app.route('/doctor-search-patient', methods=['GET', 'POST'])
def doctor_search_patient():

    if 'doctor_id' not in session or session.get('role') != 'doctor':
        return redirect(url_for('doctor_login'))

    patient = None
    consultations = []
    error = None
    success = request.args.get('saved')
    registration_id = ''

    if request.method == 'POST':
        registration_id = request.form.get(
            'patient_id', ''
        ).strip().upper()

    elif request.args.get('patient_id'):
        registration_id = str(request.args.get('patient_id'))

    if registration_id:

        search_id = registration_id

        if search_id.startswith('SC-'):
            search_id = search_id[3:]

        if search_id.isdigit():

            patient_id = int(search_id)

            db = get_db_connection()
            cursor = db.cursor(dictionary=True)

            # Fetch patient information
            cursor.execute(
                "SELECT * FROM patients WHERE patient_id = %s",
                (patient_id,)
            )

            patient = cursor.fetchone()

            if patient:

                registration_id = f"SC-{patient_id:05d}"

                # Fetch previous consultations
                cursor.execute("""
                    SELECT
                        mh.history_id,
                        mh.diagnosis,
                        mh.symptoms,
                        mh.treatment,
                        mh.prescription,
                        mh.description,
                        mh.consultation_date,
                        d.doctor_name
                    FROM medical_history mh
                    JOIN doctors d
                    ON mh.doctor_id = d.doctor_id
                    WHERE mh.patient_id = %s
                    ORDER BY mh.consultation_date DESC
                """, (patient_id,))

                consultations = cursor.fetchall()

            else:
                error = "No patient found with this Registration ID."

            cursor.close()
            db.close()

        else:
            error = "Please enter a valid Registration ID."

    return render_template(
        'doctor_search_patient.html',
        patient=patient,
        error=error,
        success=success,
        registration_id=registration_id,
        consultations=consultations
    )



# DOCTOR DASHBOARD

@app.route('/doctor-dashboard')
def doctor_dashboard():

    if 'doctor_id' not in session or session.get('role') != 'doctor':
        return redirect(url_for('doctor_login'))

    return render_template(
        'doctor_dashboard.html',
        doctor_name=session['doctor_name']
    )
# =====================================
# FRONT DESK LOGIN
# =====================================

@app.route('/front-desk-login', methods=['GET', 'POST'])
def front_desk_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM front_desk_users WHERE email = %s",
            (email,)
        )

        staff = cursor.fetchone()

        cursor.close()
        db.close()

        if staff and check_password_hash(
            staff['password_hash'], password
        ):

            session.clear()

            session['front_desk_id'] = staff['front_desk_id']
            session['front_desk_name'] = staff['staff_name']
            session['role'] = 'front_desk'

            return redirect(url_for('front_desk_dashboard'))

        else:
            return render_template(
                'front_desk_login.html',
                error="Invalid email or password"
            )

    return render_template('front_desk_login.html')

# FRONT DESK DASHBOARD
# =====================================

@app.route('/front-desk-dashboard', methods=['GET', 'POST'])
def front_desk_dashboard():

    if 'front_desk_id' not in session or session.get('role') != 'front_desk':
        return redirect(url_for('front_desk_login'))

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # =====================================
    # DASHBOARD STATISTICS
    # =====================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM patients
    """)
    total_patients = cursor.fetchone()['total']

    # Count unique appointments:
    # patient_id + appointment_date + appointment_time
    # Use the latest appointment record for each combination.

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM (
            SELECT MAX(appointment_id) AS appointment_id
            FROM appointments
            GROUP BY patient_id, appointment_date, appointment_time
        ) AS unique_appointments
    """)
    total_appointments = cursor.fetchone()['total']

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM (
            SELECT MAX(appointment_id) AS appointment_id
            FROM appointments
            GROUP BY patient_id, appointment_date, appointment_time
        ) AS unique_appointments
        INNER JOIN appointments a
            ON unique_appointments.appointment_id = a.appointment_id
        WHERE a.status = 'Pending'
    """)
    pending_appointments = cursor.fetchone()['total']

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM (
            SELECT MAX(appointment_id) AS appointment_id
            FROM appointments
            GROUP BY patient_id, appointment_date, appointment_time
        ) AS unique_appointments
        INNER JOIN appointments a
            ON unique_appointments.appointment_id = a.appointment_id
        WHERE a.status = 'Completed'
    """)
    completed_appointments = cursor.fetchone()['total']

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM (
            SELECT MAX(appointment_id) AS appointment_id
            FROM appointments
            GROUP BY patient_id, appointment_date, appointment_time
        ) AS unique_appointments
        INNER JOIN appointments a
            ON unique_appointments.appointment_id = a.appointment_id
        WHERE a.status = 'Cancelled'
    """)
    cancelled_appointments = cursor.fetchone()['total']

    # =====================================
    # INITIALIZE VARIABLES
    # =====================================

    patient = None
    appointments = []
    consultations = []
    reports = []
    patient_list = []

    selected_view = request.args.get(
        'view', ''
    ).strip().lower()

    error = None
    registration_id = ''

    # =====================================
    # CLICKABLE CARD PATIENT LISTS
    # =====================================

    allowed_views = [
        'all',
        'appointments',
        'pending',
        'completed',
        'cancelled'
    ]

    if selected_view in allowed_views:

        # ---------------------------------
        # ALL REGISTERED PATIENTS
        # ---------------------------------

        if selected_view == 'all':

            cursor.execute("""
                SELECT
                    patient_id,
                    full_name,
                    email,
                    phone,
                    created_at
                FROM patients
                ORDER BY created_at DESC
            """)

        # ---------------------------------
        # APPOINTMENTS
        # ---------------------------------

        else:

            if selected_view == 'appointments':

                cursor.execute("""
                    SELECT
                        p.patient_id,
                        p.full_name,
                        p.email,
                        p.phone,
                        a.appointment_date,
                        a.appointment_time,
                        a.status
                    FROM (
                        SELECT MAX(appointment_id) AS appointment_id
                        FROM appointments
                        GROUP BY
                            patient_id,
                            appointment_date,
                            appointment_time
                    ) AS unique_appointments

                    INNER JOIN appointments a
                        ON unique_appointments.appointment_id =
                           a.appointment_id

                    INNER JOIN patients p
                        ON a.patient_id = p.patient_id

                    ORDER BY
                        a.appointment_date DESC,
                        a.appointment_time DESC
                """)

            # ---------------------------------
            # PENDING / COMPLETED / CANCELLED
            # ---------------------------------

            else:

                status_value = selected_view.capitalize()

                cursor.execute("""
                    SELECT
                        p.patient_id,
                        p.full_name,
                        p.email,
                        p.phone,
                        a.appointment_date,
                        a.appointment_time,
                        a.status
                    FROM (
                        SELECT MAX(appointment_id) AS appointment_id
                        FROM appointments
                        GROUP BY
                            patient_id,
                            appointment_date,
                            appointment_time
                    ) AS unique_appointments

                    INNER JOIN appointments a
                        ON unique_appointments.appointment_id =
                           a.appointment_id

                    INNER JOIN patients p
                        ON a.patient_id = p.patient_id

                    WHERE a.status = %s

                    ORDER BY
                        a.appointment_date DESC,
                        a.appointment_time DESC
                """, (status_value,))

        patient_list = cursor.fetchall()

        # Add registration ID
        for item in patient_list:

            item['registration_id'] = (
                f"SC-{item['patient_id']:05d}"
            )

    # =====================================
    # PATIENT SEARCH
    # =====================================

    registration_id = request.values.get(
        'registration_id',
        request.values.get('patient_id', '')
    ).strip().upper()

    if registration_id:

        search_id = registration_id

        if search_id.startswith('SC-'):
            search_id = search_id[3:]

        if search_id.isdigit():

            patient_id = int(search_id)

            # ---------------------------------
            # PATIENT DETAILS
            # ---------------------------------

            cursor.execute("""
                SELECT
                    patient_id,
                    full_name,
                    email,
                    phone,
                    created_at
                FROM patients
                WHERE patient_id = %s
            """, (patient_id,))

            patient = cursor.fetchone()

            if patient:

                patient['registration_id'] = (
                    f"SC-{patient_id:05d}"
                )

                # ---------------------------------
                # APPOINTMENT DETAILS
                # ---------------------------------

                cursor.execute("""
                    SELECT
                        appointment_id,
                        doctor_name,
                        appointment_date,
                        appointment_time,
                        reason,
                        status,
                        payment_status,
                        payment_method,
                        payment_date,
                        payment_time
                    FROM appointments
                    WHERE patient_id = %s
                    ORDER BY
                        appointment_date DESC,
                        appointment_time DESC
                """, (patient_id,))

                appointments = cursor.fetchall()

                # ---------------------------------
                # CONSULTATION DETAILS
                # ---------------------------------

                cursor.execute("""
                    SELECT
                        mh.history_id,
                        mh.diagnosis,
                        mh.symptoms,
                        mh.treatment,
                        mh.prescription,
                        mh.description,
                        mh.consultation_date,
                        d.doctor_name,
                        d.specialization
                    FROM medical_history mh

                    INNER JOIN doctors d
                        ON mh.doctor_id = d.doctor_id

                    WHERE mh.patient_id = %s

                    ORDER BY mh.consultation_date DESC
                """, (patient_id,))

                consultations = cursor.fetchall()

                # ---------------------------------
                # MEDICAL REPORTS
                # ---------------------------------

                cursor.execute("""
                    SELECT
                        report_id,
                        report_name,
                        report_type,
                        report_date,
                        description
                    FROM medical_reports
                    WHERE patient_id = %s
                    ORDER BY report_date DESC
                """, (patient_id,))

                reports = cursor.fetchall()

            else:

                error = (
                    "No patient found with this Registration ID."
                )

        else:

            error = (
                "Please enter a valid Patient Registration ID."
            )

    # =====================================
    # CLOSE DATABASE
    # =====================================

    cursor.close()
    db.close()

    # =====================================
    # RENDER FRONT DESK DASHBOARD
    # =====================================

    return render_template(
        'front_desk_dashboard.html',

        staff_name=session.get('front_desk_name'),

        total_patients=total_patients,
        total_appointments=total_appointments,
        pending_appointments=pending_appointments,
        completed_appointments=completed_appointments,
        cancelled_appointments=cancelled_appointments,

        patient=patient,
        appointments=appointments,
        consultations=consultations,
        reports=reports,

        patient_list=patient_list,
        selected_view=selected_view,

        error=error,
        registration_id=registration_id
    )

@app.route('/front-desk-update-appointment/<int:appointment_id>', methods=['POST'])
def front_desk_update_appointment(appointment_id):

    if 'front_desk_id' not in session or session.get('role') != 'front_desk':
        return redirect(url_for('front_desk_login'))

    new_status = request.form.get('status', '').strip()

    # Front Desk can only confirm a pending appointment.
    if new_status not in ['Pending', 'Confirmed']:
        return "Invalid appointment status.", 400

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT patient_id, status
        FROM appointments
        WHERE appointment_id = %s
    """, (appointment_id,))

    appointment = cursor.fetchone()

    if not appointment:
        cursor.close()
        db.close()
        return "Appointment not found.", 404

    if appointment['status'] != 'Pending':
        cursor.close()
        db.close()
        return "Only pending appointments can be updated.", 400

    cursor.execute("""
        UPDATE appointments
        SET status = %s
        WHERE appointment_id = %s
    """, (new_status, appointment_id))

    db.commit()

    patient_id = appointment['patient_id']

    cursor.close()
    db.close()

    return redirect(url_for(
        'front_desk_dashboard',
        patient_id=patient_id,
        status_done=1
    ))


# =====================================
# FRONT DESK PAYMENT
# =====================================

@app.route('/front-desk-payment/<int:appointment_id>', methods=['POST'])
def front_desk_payment(appointment_id):

    # FRONT DESK LOGIN CHECK

    if 'front_desk_id' not in session or session.get('role') != 'front_desk':
        return redirect(url_for('front_desk_login'))

    # GET FORM DATA

    payment_status = request.form.get(
        'payment_status', ''
    ).strip()

    payment_method = request.form.get(
        'payment_method', ''
    ).strip()

    payment_date = request.form.get(
        'payment_date', ''
    ).strip()

    payment_time = request.form.get(
        'payment_time', ''
    ).strip()

    # VALIDATE PAYMENT STATUS

    if payment_status not in ['Paid', 'Unpaid']:
        return "Invalid payment status.", 400

    # VALIDATE PAYMENT METHOD

    if payment_method not in ['Cash', 'UPI', 'Card']:
        return "Invalid payment method.", 400

    # VALIDATE DATE AND TIME

    if not payment_date or not payment_time:
        return "Please enter payment date and time.", 400

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    try:

        # FETCH APPOINTMENT

        cursor.execute("""
            SELECT
                appointment_id,
                patient_id,
                status,
                payment_status
            FROM appointments
            WHERE appointment_id = %s
            FOR UPDATE
        """, (appointment_id,))

        appointment = cursor.fetchone()

        if not appointment:
            db.rollback()
            return "Appointment not found.", 404

        # ALLOW PAYMENT ONLY FOR PENDING OR CONFIRMED

        if appointment['status'] not in ['Pending', 'Confirmed']:
            db.rollback()
            return "Payment cannot be changed for this appointment.", 400

        # DETERMINE APPOINTMENT STATUS

        if payment_status == 'Paid':
            new_status = 'Confirmed'

        else:
            new_status = 'Pending'

        # UPDATE PAYMENT AND APPOINTMENT DETAILS

        cursor.execute("""
            UPDATE appointments
            SET
                payment_status = %s,
                payment_method = %s,
                payment_date = %s,
                payment_time = %s,
                status = %s
            WHERE appointment_id = %s
        """, (
            payment_status,
            payment_method,
            payment_date,
            payment_time,
            new_status,
            appointment_id
        ))

        db.commit()

        patient_id = appointment['patient_id']

        return redirect(url_for(
            'front_desk_dashboard',
            registration_id=f"SC-{patient_id:05d}",
            payment_done=1
        ))

    except Exception:

        db.rollback()
        raise

    finally:

        cursor.close()
        db.close()

# FRONT DESK LOGOUT
# =====================================

@app.route('/front-desk-logout')
def front_desk_logout():

    if session.get('role') != 'front_desk':
        return redirect(url_for('front_desk_login'))

    session.clear()

    return redirect(url_for('front_desk_login'))
from medical_rag import (
    retrieve_medical_information,
    generate_medical_answer
)

@app.route('/chatbot-message', methods=['POST'])
def chatbot_message():

    # Check patient login
    if 'patient_id' not in session:
        return jsonify({
            "reply": "Please log in first.",
            "sources": []
        }), 401

    data = request.get_json(silent=True) or {}

    message = data.get('message', '').strip()
    lower_message = message.lower()

    if not message:
        return jsonify({
            "reply": "Please enter a question.",
            "sources": []
        }), 400

    if len(message) > 1000:
        return jsonify({
            "reply": "Please keep your question below 1000 characters.",
            "sources": []
        }), 400

    # --------------------------------
    # 1. EMERGENCY DETECTION
    # --------------------------------

    emergency_terms = [
        "chest pain",
        "difficulty breathing",
        "cannot breathe",
        "can't breathe",
        "severe bleeding",
        "unconscious",
        "signs of stroke",
        "not breathing",
        "heart attack",
        "severe allergic reaction"
    ]

    if any(term in lower_message for term in emergency_terms):

        return jsonify({
            "reply": (
                "Your message may describe a medical emergency. "
                "Please seek immediate medical attention or call "
                "India's emergency number 112. Do not wait for "
                "an online chatbot response."
            ),
            "sources": []
        })

    # --------------------------------
    # 2. GREETING DETECTION
    # --------------------------------

    greetings = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
        "how are you",
        "who are you",
        "what can you do"
    ]

    clean_message = lower_message.strip("!?.,")

    if clean_message in greetings:

        return jsonify({
            "reply": (
                "Hello! Welcome to SmartCare Hospital. "
                "I am your AI Medical Information Assistant. "
                "I can help you understand health conditions, "
                "symptoms, causes, prevention and general health information. "
                "How can I help you today?"
            ),
            "sources": []
        })

    # --------------------------------
    # 3. MEDICAL QUESTION DETECTION
    # --------------------------------

    medical_keywords = [
        "health",
        "medical",
        "disease",
        "disorder",
        "symptom",
        "symptoms",
        "pain",
        "fever",
        "infection",
        "diabetes",
        "blood pressure",
        "sugar level",
        "weight",
        "obesity",
        "headache",
        "migraine",
        "stomach",
        "heart",
        "kidney",
        "liver",
        "cancer",
        "pregnancy",
        "menstrual",
        "period",
        "thyroid",
        "cholesterol",
        "asthma",
        "cough",
        "cold",
        "dengue",
        "malaria",
        "covid",
        "depression",
        "anxiety",
        "stress",
        "mental health",
        "sleep",
        "nutrition",
        "diet",
        "medicine",
        "medication",
        "treatment",
        "prevention",
        "exercise",
        "allergy",
        "allergic",
        "rash",
        "skin",
        "vomiting",
        "diarrhea",
        "constipation",
        "dizziness",
        "breathing",
        "blood",
        "infection",
        "back pain",
        "joint pain",
        "pregnant",
        "doctor",
        "hospital"
    ]

    is_medical_question = any(
        keyword in lower_message
        for keyword in medical_keywords
    )

    # --------------------------------
    # 4. EMOTIONAL MESSAGE DETECTION
    # --------------------------------

    emotional_keywords = [
        "angry",
        "upset",
        "frustrated",
        "annoyed",
        "disappointed",
        "sad",
        "happy",
        "thank you",
        "thanks",
        "sorry",
        "not helpful",
        "you are wrong",
        "i don't like",
        "i do not like"
    ]

    is_emotional_message = any(
        keyword in lower_message
        for keyword in emotional_keywords
    )

    if is_emotional_message and not is_medical_question:

        return jsonify({
            "reply": (
                "I'm sorry if my previous response wasn't helpful. "
                "I'm here to assist you. Please let me know what "
                "you would like help with."
            ),
            "sources": []
        })

    # --------------------------------
    # 5. REJECT UNRELATED QUESTIONS
    # --------------------------------

    if not is_medical_question:

        return jsonify({
            "reply": (
                "I'm SmartCare Hospital's AI Medical Information Assistant. "
                "I currently specialise in health and medical information. "
                "Please ask me a question related to health, diseases, "
                "symptoms, prevention or general medical information."
            ),
            "sources": []
        })

    # --------------------------------
    # 6. SEARCH MEDICAL INFORMATION
    # --------------------------------

    try:

        sources = retrieve_medical_information(message)

        if not sources:

            return jsonify({
                "reply": (
                    "I couldn't find sufficiently relevant information "
                    "from the trusted medical sources currently available. "
                    "Please try rephrasing your question or consult "
                    "a healthcare professional."
                ),
                "sources": []
            })

        # --------------------------------
        # 7. GENERATE GEMINI ANSWER
        # --------------------------------

        answer = generate_medical_answer(message, sources)

        return jsonify({
            "reply": answer,
            "sources": [
                {
                    "title": source["title"],
                    "url": source["url"]
                }
                for source in sources
            ]
        })

    except Exception as error:

        print("Medical chatbot error:", error)

        return jsonify({
            "reply": (
                "Sorry, the medical assistant is temporarily "
                "unavailable. Please try again."
            ),
            "sources": []
        }), 500
@app.route('/cancel-appointment/<int:appointment_id>', methods=['POST'])
def cancel_appointment(appointment_id):

    if 'patient_id' not in session:
        return redirect(url_for('login'))

    cancellation_reason = request.form.get(
        'cancellation_reason', ''
    ).strip()

    if not cancellation_reason:
        return "Please enter a cancellation reason.", 400

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT appointment_id, status
        FROM appointments
        WHERE appointment_id = %s
        AND patient_id = %s
    """, (appointment_id, session['patient_id']))

    appointment = cursor.fetchone()

    if not appointment:
        cursor.close()
        db.close()
        return "Appointment not found.", 404

    if appointment['status'] not in ['Pending', 'Confirmed']:
        cursor.close()
        db.close()
        return "This appointment cannot be cancelled.", 400

    cursor.execute("""
        UPDATE appointments
        SET status = 'Cancelled',
            cancellation_reason = %s
        WHERE appointment_id = %s
        AND patient_id = %s
    """, (
        cancellation_reason,
        appointment_id,
        session['patient_id']
    ))

    db.commit()

    cursor.close()
    db.close()
    flash('Your appointment has been cancelled successfully!', 'success')

    return redirect(url_for('appointment_history'))

    

if __name__ == '__main__':
    app.run(debug=True)