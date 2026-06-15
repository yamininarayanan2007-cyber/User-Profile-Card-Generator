from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB_PATH = "profiles.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS profiles
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  bio TEXT,
                  image_url TEXT,
                  role TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/profiles', methods=['GET'])
def get_profiles():
    conn = get_db()
    profiles = conn.execute('SELECT * FROM profiles ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(p) for p in profiles])

@app.route('/profiles', methods=['POST'])
def create_profile():
    data = request.json
    name = data.get('name', '').strip()
    if not name:
        return jsonify({'error': 'Name is required'}), 400
    bio = data.get('bio', '').strip()
    image_url = data.get('image_url', '').strip()
    role = data.get('role', '').strip()
    conn = get_db()
    cursor = conn.execute(
        'INSERT INTO profiles (name, bio, image_url, role) VALUES (?, ?, ?, ?)',
        (name, bio, image_url, role)
    )
    conn.commit()
    profile = conn.execute('SELECT * FROM profiles WHERE id = ?', (cursor.lastrowid,)).fetchone()
    conn.close()
    return jsonify(dict(profile)), 201

@app.route('/profiles/<int:pid>', methods=['DELETE'])
def delete_profile(pid):
    conn = get_db()
    conn.execute('DELETE FROM profiles WHERE id = ?', (pid,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Deleted'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)
