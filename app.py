
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)


# --------------------------------
# 1. MySQL Database Configuration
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
# 2. Create Citizens Table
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
# 3. Create Garbage Reports Table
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
# 4. Citizen Registration API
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
# 5. Citizen Login API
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
# 6. Run Application
# --------------------------------

if __name__ == "__main__":

    create_table()
    create_reports_table()

    app.run(debug=True, port=5000, use_reloader=False)
