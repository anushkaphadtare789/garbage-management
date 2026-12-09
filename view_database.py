import sqlite3

conn = sqlite3.connect("garbage.db")

cursor = conn.cursor()

cursor.execute("SELECT * FROM citizens")

records = cursor.fetchall()

for record in records:
    print(record)

conn.close()