SmartCare is a web-based hospital management System


![SmartCare Login Page](screenshots/index.png)
SmartCare is a web-based hospital management system developed using
Flask and MySQL. It provides separate workflows for patients, doctors,
and front-desk staff, bringing important hospital activities together in
one application.

The project also includes an AI-powered medical information chatbot that
retrieves information from selected medical websites and uses Google's
Gemini model to generate a simple response with source references.
Note: This is an academic/demo project. The AI chatbot is for
general medical information only and is not a substitute for advice,
diagnosis, or treatment from a qualified healthcare professional.
- Patient registration and login.
- Patient dashboard and profile.
- Appointment booking and appointment history.
- Consultation history.
- Medical reports section.
- AI medical information chatbot.
- Doctor login and dashboard.
- Search for a patient using the patient ID.
- View the selected patient's details.
- Record consultation information, including diagnosis, symptoms,
treatment, prescription, and description.
- Upload medical reports for patients.
- Update the related appointment status when a consultation is saved.
- Front-desk login and dashboard.
- Search for a patient using the patient ID.
- View patient details, appointments, consultations, and medical
reports in one place.
- Manage payment details and payment status.
- View appointment progress, including pending, confirmed, and
completed statuses.
- Accepts medical questions from the patient.
- Uses Tavily to search selected trusted medical websites.
- Filters retrieved results against an allowlist of medical domains.
- Uses Google Gemini to generate a short, easy-to-understand response
from the retrieved information.
- Displays source references where available.
The chatbot is intended for general health education. It should not be
used to diagnose conditions, prescribe medicines, or replace
professional medical care.
- Backend: Python, Flask
- Database: MySQL
- Frontend: HTML, CSS, JavaScript
- AI response generation: Google Gemini API
- Medical information retrieval: Tavily Search API
- Other Python libraries: See requirements.txt
```text
AI_Hospital_Management_System/
│
├── app.py
├── medical_rag.py
├── requirements.txt
├── set_doctor_passwords.py
│
├── templates/
│   ├── ... HTML templates
│
├── static/
│   ├── ... CSS, JavaScript, and static assets
│
├── medical_knowledge/
│   └── ... optional local medical knowledge files, if used
│
├── uploads/
│   └── ... uploaded medical reports (kept out of Git)
│
├── .env
└── .gitignore
```
The exact contents of the folders may change as the project is
developed. The .env file and uploaded patient reports should remain
private and must not be committed to GitHub.
- Python 3
- MySQL Server
- Git
- API keys for Google Gemini and Tavily if you want to use the AI
medical chatbot
```bash
git clone https://github.com/raks-90/SmartCare-Hospital-Management-System.git
cd SmartCare-Hospital-Management-System
```
Windows PowerShell:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
If PowerShell prevents script activation, use Command Prompt and run:
```bat
venv\Scripts\activate.bat
```
```bash
pip install -r requirements.txt
```
1. Start your MySQL server.
2. Create a database named hospital_db (or use the database name
configured in app.py).
3. Configure the MySQL connection details used by the application.
4. Create the required tables using the database schema for this
project.
Important: The repository's database schema and table definitions
should be kept in sync with the application code. If a SQL schema file
is added to the repository, use it to create the tables. Do not upload
real patient records or production database backups.
Create a .env file in the project root, in the same folder as
app.py.

Add your own keys:
```env
FLASK_SECRET_KEY=replace_with_a_new_random_secret_key
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```
Use your own API keys. Do not copy private keys into this README or
commit the .env file to GitHub.
```bash
python app.py
```
Open the local address printed in the terminal by Flask (commonly
http://127.0.0.1:5000/).
1. A patient registers or logs in and can use the patient dashboard.
2. The patient can book an appointment and view their appointment
history.
3. Front-desk staff can search for a patient and manage
appointment/payment information.
4. A doctor can search for a patient, record consultation details, and
upload a medical report.
5. Saved consultation and appointment information is reflected in the
relevant patient and front-desk views.
Access to each module is controlled by the application's login and
session checks.
- Keep .env out of version control.
- Never commit API keys, database passwords, Flask secret keys, or
other credentials.
- Do not commit uploaded medical reports, patient documents, or real
patient information.
- Use fictional/sample data when demonstrating the project.
- Use strong passwords and appropriate access controls.
- This project is a learning/demo application and should not be
deployed with real patient data without a thorough security,
privacy, and compliance review.
Possible future enhancements include: - Automated tests for important
patient, doctor, and front-desk workflows. - A documented SQL schema and
sample database setup. - More detailed role and permission management. -
Improved validation, error handling, and audit logging. - Deployment
configuration and production security hardening.
Rakshita P Naik

GitHub: [raks-90](https://github.com/raks-90)
If you find an issue or have a suggestion, you can open an issue in this
<<<<<<< HEAD
repository.
=======
repository.
>>>>>>> 6d59de6 (Add README and application screenshots)
