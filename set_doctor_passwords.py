import mysql.connector
from werkzeug.security import generate_password_hash

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="rhgng",
    database="hospital_db"
)

cursor = db.cursor()

doctors = [
    (generate_password_hash("Arun@123"), 1),
    (generate_password_hash("Priya@123"), 2),
    (generate_password_hash("Rahul@123"), 3),
    (generate_password_hash("Sneha@123"), 4)
]

query = """
UPDATE doctors
SET password_hash = %s
WHERE doctor_id = %s
"""

cursor.executemany(query, doctors)

db.commit()

print("Doctor passwords created successfully!")

cursor.close()
db.close()