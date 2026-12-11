
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
import uuid

from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename


app = Flask(__name__)
CORS(app)


# --------------------------------
# 1. Image Upload Configuration
# --------------------------------

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# --------------------------------
# 2. MySQL Database Configuration
# --------------------------------

def get_db_connection():

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Anu@2006",
        database="garbage_management"
    )

    return conn


# --------------------------------
# 3. Create Citizens Table
# --------------------------------

def create_table():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS citizens (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            mobile VARCHAR(10) NOT NULL,
            village VARCHAR(100) NOT NULL,
            password VARCHAR(255) NOT NULL
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()

    print("Citizens table is ready!")


# --------------------------------
# 4. Create Garbage Reports Table
# --------------------------------

def create_reports_table():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            citizen_id INT NOT NULL,
            image_path VARCHAR(255) NOT NULL,
            location VARCHAR(255) NOT NULL,
            description TEXT NOT NULL,
            status VARCHAR(50) DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (citizen_id) REFERENCES citizens(id)
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()

    print("Reports table is ready!")


# --------------------------------
# 5. Citizen Registration API
# --------------------------------

@app.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request!"}), 400

    name = data.get("name")
    email = data.get("email")
    mobile = data.get("mobile")
    village = data.get("village")
    password = data.get("password")
    confirm_password = data.get("confirmPassword")

    if not all([name, email, mobile, village, password, confirm_password]):
        return jsonify({"message": "Please fill all fields!"}), 400

    if password != confirm_password:
        return jsonify({"message": "Passwords do not match!"}), 400

    hashed_password = generate_password_hash(password)

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO citizens
            (name, email, mobile, village, password)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, email, mobile, village, hashed_password))

        conn.commit()

        return jsonify({
            "message": "Registration successful!"
        }), 201

    except mysql.connector.IntegrityError:

        return jsonify({
            "message": "Email already registered!"
        }), 409

    except mysql.connector.Error as error:

        print("MySQL Error:", error)

        return jsonify({
            "message": "Database connection or storage failed!"
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# --------------------------------
# 6. Citizen Login API
# --------------------------------

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request!"}), 400

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Please enter email and password!"}), 400

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, name, email, password FROM citizens WHERE email = %s",
            (email,)
        )

        citizen = cursor.fetchone()

        if citizen and check_password_hash(citizen["password"], password):

            return jsonify({
                "message": "Login successful!",
                "id": citizen["id"],
                "name": citizen["name"]
            }), 200

        else:

            return jsonify({
                "message": "Invalid email or password!"
            }), 401

    except mysql.connector.Error as error:

        print("MySQL Error:", error)

        return jsonify({
            "message": "Database error!"
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# --------------------------------
# 7. Submit Garbage Report API
# --------------------------------

@app.route("/reports", methods=["POST"])
def submit_report():

    citizen_id = request.form.get("citizen_id")
    location = request.form.get("location")
    description = request.form.get("description")
    image = request.files.get("image")

    if not all([citizen_id, location, description, image]):
        return jsonify({
            "message": "Please fill all fields and upload an image!"
        }), 400

    if not image.filename:
        return jsonify({
            "message": "Please select an image!"
        }), 400

    if not image.mimetype or not image.mimetype.startswith("image/"):
        return jsonify({
            "message": "Please upload a valid image!"
        }), 400

    allowed_extensions = {"png", "jpg", "jpeg", "webp"}

    original_filename = secure_filename(image.filename)

    if "." not in original_filename:
        return jsonify({
            "message": "Invalid image filename!"
        }), 400

    extension = original_filename.rsplit(".", 1)[1].lower()

    if extension not in allowed_extensions:
        return jsonify({
            "message": "Only PNG, JPG, JPEG and WEBP images are allowed!"
        }), 400

    filename = str(uuid.uuid4()) + "." + extension

    image_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id FROM citizens WHERE id = %s",
            (citizen_id,)
        )

        citizen = cursor.fetchone()

        if not citizen:

            return jsonify({
                "message": "Citizen not found!"
            }), 404

        image.save(image_path)

        cursor.execute("""
            INSERT INTO reports
            (citizen_id, image_path, location, description)
            VALUES (%s, %s, %s, %s)
        """, (citizen_id, image_path, location, description))

        conn.commit()

        return jsonify({
            "message": "Garbage report submitted successfully!"
        }), 201

    except mysql.connector.Error as error:

        if conn:
            conn.rollback()

        if os.path.exists(image_path):
            os.remove(image_path)

        print("MySQL Error:", error)

        return jsonify({
            "message": "Failed to save report!"
        }), 500

    except OSError as error:

        if conn:
            conn.rollback()

        print("Image Error:", error)

        return jsonify({
            "message": "Unable to save image!"
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# --------------------------------
# 8. Dashboard Report Statistics API
# --------------------------------

@app.route("/report-stats", methods=["GET"])
def report_stats():

    conn = None
    cursor = None

    try:

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
                SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) AS resolved
            FROM reports
        """)

        result = cursor.fetchone()

        return jsonify({
            "total": result["total"],
            "pending": result["pending"] or 0,
            "resolved": result["resolved"] or 0
        })

    except mysql.connector.Error as error:

        print("Report Statistics Error:", error)

        return jsonify({
            "message": "Unable to fetch report statistics!"
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# --------------------------------
# 9. Run Application
# --------------------------------

if __name__ == "__main__":

    create_table()

    create_reports_table()

    app.run(debug=True, port=5000, use_reloader=False)
