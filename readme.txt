flask db migrate
flask db upgrade


CREATE TABLE artists (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;



CREATE TABLE albums (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    release_year INT,
    artist_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (artist_id) REFERENCES artists(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;




CREATE TABLE tracks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    duration_seconds INT,
    track_number INT,
    album_id INT NOT NULL,
    FOREIGN KEY (album_id) REFERENCES albums(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;



# CD Music App — Flask + MySQL (no Docker)

This project is a small Python web application using **Flask** and a **MySQL** backend to manage CD music records (artists, albums (CDs), tracks). This version is explicitly **without Docker** — it assumes you will run MySQL directly on your machine or a separate database server.

---

## Project layout

```
cd-music-app/
├─ .env.example
├─ requirements.txt
├─ run.py
├─ app/
│  ├─ __init__.py
│  ├─ models.py
│  ├─ routes.py
│  ├─ db.py
│  └─ seed.py
└─ README.md
```

---

## requirements.txt

```
Flask==2.3.2
Flask-SQLAlchemy==3.0.3
mysql-connector-python==8.1.0
Flask-Migrate==4.0.4
python-dotenv==1.0.0
marshmallow==3.19.0
```

(You can pin versions differently if you prefer.)

---

## .env.example

```
FLASK_APP=run.py
FLASK_ENV=development
DATABASE_HOST=127.0.0.1
DATABASE_PORT=3306
DATABASE_USER=cduser
DATABASE_PASSWORD=cdpass
DATABASE_NAME=cd_music
```

Copy to `.env` and edit values to match your local MySQL credentials.

---

## SQL: create database & user (example)

Run these commands in your MySQL shell or via `mysql -u root -p`:

```sql
CREATE DATABASE cd_music CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'cduser'@'localhost' IDENTIFIED BY 'cdpass';
GRANT ALL PRIVILEGES ON cd_music.* TO 'cduser'@'localhost';
FLUSH PRIVILEGES;
```

If your MySQL server is remote or uses a different host, change `@'localhost'` accordingly and update `.env`.

---

## app/**init**.py

```python
from flask import Flask
from .db import db, migrate
from .routes import register_routes
import os
from dotenv import load_dotenv

load_dotenv()  # loads .env

def create_app():
    app = Flask(__name__)

    host = os.getenv('DATABASE_HOST', '127.0.0.1')
    port = os.getenv('DATABASE_PORT', '3306')
    user = os.getenv('DATABASE_USER', 'cduser')
    password = os.getenv('DATABASE_PASSWORD', 'cdpass')
    database = os.getenv('DATABASE_NAME', 'cd_music')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f'mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    migrate.init_app(app, db)

    register_routes(app)

    return app
```

---

## app/db.py

```python
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
```

---

## app/models.py

```python
from .db import db
from datetime import datetime

class Artist(db.Model):
    __tablename__ = 'artists'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    albums = db.relationship('Album', backref='artist', cascade='all, delete-orphan')

    def to_dict(self):
        return {'id': self.id, 'name': self.name}

class Album(db.Model):
    __tablename__ = 'albums'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    release_year = db.Column(db.Integer)
    artist_id = db.Column(db.Integer, db.ForeignKey('artists.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    tracks = db.relationship('Track', backref='album', cascade='all, delete-orphan')

    def to_dict(self, include_tracks=False):
        d = {
            'id': self.id,
            'title': self.title,
            'release_year': self.release_year,
            'artist_id': self.artist_id,
        }
        if include_tracks:
            d['tracks'] = [t.to_dict() for t in self.tracks]
        return d

class Track(db.Model):
    __tablename__ = 'tracks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    duration_seconds = db.Column(db.Integer)
    track_number = db.Column(db.Integer)
    album_id = db.Column(db.Integer, db.ForeignKey('albums.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'duration_seconds': self.duration_seconds,
            'track_number': self.track_number,
            'album_id': self.album_id,
        }
```

---

## app/routes.py

```python
from flask import request, jsonify, Blueprint
from .db import db
from .models import Artist, Album, Track

bp = Blueprint('api', __name__, url_prefix='/api')

# Artists
@bp.route('/artists', methods=['GET'])
def list_artists():
    artists = Artist.query.all()
    return jsonify([a.to_dict() for a in artists])

@bp.route('/artists', methods=['POST'])
def create_artist():
    data = request.get_json() or {}
    name = data.get('name')
    if not name:
        return jsonify({'error': 'name required'}), 400
    artist = Artist(name=name)
    db.session.add(artist)
    db.session.commit()
    return jsonify(artist.to_dict()), 201

@bp.route('/artists/<int:artist_id>', methods=['GET'])
def get_artist(artist_id):
    a = Artist.query.get_or_404(artist_id)
    return jsonify(a.to_dict())

@bp.route('/artists/<int:artist_id>', methods=['PUT'])
def update_artist(artist_id):
    a = Artist.query.get_or_404(artist_id)
    data = request.get_json() or {}
    a.name = data.get('name', a.name)
    db.session.commit()
    return jsonify(a.to_dict())

@bp.route('/artists/<int:artist_id>', methods=['DELETE'])
def delete_artist(artist_id):
    a = Artist.query.get_or_404(artist_id)
    db.session.delete(a)
    db.session.commit()
    return '', 204

# Albums
@bp.route('/albums', methods=['GET'])
def list_albums():
    albums = Album.query.all()
    return jsonify([al.to_dict() for al in albums])

@bp.route('/albums', methods=['POST'])
def create_album():
    data = request.get_json() or {}
    title = data.get('title')
    artist_id = data.get('artist_id')
    if not title or not artist_id:
        return jsonify({'error': 'title and artist_id required'}), 400
    album = Album(title=title, release_year=data.get('release_year'), artist_id=artist_id)
    db.session.add(album)
    db.session.commit()
    return jsonify(album.to_dict()), 201

@bp.route('/albums/<int:album_id>', methods=['GET'])
def get_album(album_id):
    include_tracks = request.args.get('tracks') == 'true'
    al = Album.query.get_or_404(album_id)
    return jsonify(al.to_dict(include_tracks=include_tracks))

@bp.route('/albums/<int:album_id>', methods=['PUT'])
def update_album(album_id):
    al = Album.query.get_or_404(album_id)
    data = request.get_json() or {}
    al.title = data.get('title', al.title)
    al.release_year = data.get('release_year', al.release_year)
    db.session.commit()
    return jsonify(al.to_dict())

@bp.route('/albums/<int:album_id>', methods=['DELETE'])
def delete_album(album_id):
    al = Album.query.get_or_404(album_id)
    db.session.delete(al)
    db.session.commit()
    return '', 204

# Tracks
@bp.route('/albums/<int:album_id>/tracks', methods=['POST'])
def add_track(album_id):
    Album.query.get_or_404(album_id)
    data = request.get_json() or {}
    title = data.get('title')
    if not title:
        return jsonify({'error': 'title required'}), 400
    t = Track(
        title=title,
        duration_seconds=data.get('duration_seconds'),
        track_number=data.get('track_number'),
        album_id=album_id,
    )
    db.session.add(t)
    db.session.commit()
    return jsonify(t.to_dict()), 201

@bp.route('/tracks/<int:track_id>', methods=['PUT'])
def update_track(track_id):
    t = Track.query.get_or_404(track_id)
    data = request.get_json() or {}
    t.title = data.get('title', t.title)
    t.duration_seconds = data.get('duration_seconds', t.duration_seconds)
    t.track_number = data.get('track_number', t.track_number)
    db.session.commit()
    return jsonify(t.to_dict())

@bp.route('/tracks/<int:track_id>', methods=['DELETE'])
def delete_track(track_id):
    t = Track.query.get_or_404(track_id)
    db.session.delete(t)
    db.session.commit()
    return '', 204


def register_routes(app):
    app.register_blueprint(bp)
    @app.route('/')
    def index():
        return {'ok': True, 'api': '/api'}
```

---

## app/seed.py

```python
from .db import db
from .models import Artist, Album, Track


def seed_all():
    # Avoid duplicating on repeated runs: check if seeded
    if Artist.query.first():
        print('Looks already seeded — skipping')
        return

    a1 = Artist(name='The Example Band')
    db.session.add(a1)
    db.session.flush()

    al1 = Album(title='Greatest Hits', release_year=1999, artist_id=a1.id)
    db.session.add(al1)
    db.session.flush()

    t1 = Track(title='Hit Single', duration_seconds=210, track_number=1, album_id=al1.id)
    t2 = Track(title='Other Song', duration_seconds=185, track_number=2, album_id=al1.id)
    db.session.add_all([t1, t2])

    db.session.commit()
    print('Seeded sample data')
```

---

## run.py

```python
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
```

---

## Quick start (local, no Docker)

1. Install MySQL server on your OS (macOS: `brew install mysql`, Ubuntu: `apt install mysql-server`, Windows: use MySQL Installer).
2. Start MySQL and create the database + user as shown earlier.
3. Copy `.env.example` → `.env` and edit credentials if necessary.
4. Create and activate a Python virtualenv, then install dependencies:

```bash
python -m venv venv
source venv/bin/activate   # on Windows: venv/Scripts/activate
pip install -r requirements.txt
```

5. Initialize migrations and create tables:

```bash
export FLASK_APP=run.py
flask db init      # only first time
flask db migrate -m "initial"
flask db upgrade
```

(If `flask db init` fails because migrations already exist, skip init.)

6. Seed sample data (optional):

```bash
python -c "from app import create_app; app=create_app();
from app.db import db
with app.app_context():
    from app.seed import seed_all
    seed_all()"
```

7. Run the app:

```bash
python run.py
```

API base: `http://127.0.0.1:5000/api`

---

## Notes & next steps

* This scaffold intentionally keeps authentication, validation and pagination out for brevity. I can add Marshmallow schemas for input validation or convert to FastAPI if you prefer automatic docs.
* If you want Windows-specific instructions for MySQL setup or help connecting to a remote MySQL instance, tell me the OS and I’ll add exact commands.

If you'd like, I can now:

* Convert to **FastAPI** (Pydantic models + OpenAPI docs),
* Add **Marshmallow** validation and error handlers,
* Add JWT **authentication**, or
* Provide a simple **React admin UI** that talks to the API.

Tell me which one and I’ll update the canvas.


No, I didn’t forget — the tables **are created automatically** when you run:

```bash
flask db migrate
flask db upgrade
```

because Flask-Migrate reads the **models** and generates SQL for you.

But if you want the **raw SQL CREATE TABLE statements**, here they are exactly as MySQL would create them based on the models you have.

---

# ✅ MySQL `CREATE TABLE` statements

```sql
CREATE TABLE artists (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE albums (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    release_year INT,
    artist_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (artist_id) REFERENCES artists(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```sql
CREATE TABLE tracks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    duration_seconds INT,
    track_number INT,
    album_id INT NOT NULL,
    FOREIGN KEY (album_id) REFERENCES albums(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

# 📌 Important Notes

* Cascading deletes ensure:

  * deleting an **artist** removes all albums + tracks
  * deleting an **album** removes all tracks
* These SQL tables match the Python models in your canvas.

---

# Want me to add more?

I can add:

✅ SQL script to create the **database + tables + sample data**
✅ A `.sql` file you can run directly (no Flask needed)
✅ Indexes for speed
✅ Extra fields (genre, barcode, label, etc.)

Just tell me!

Hvordan importere

Below is a practical pattern for importing a **flat CSV** (containing artist, album, and track data in one row) into your **normalized** tables (`artists`, `albums`, `tracks`) in MySQL.

---

# ✅ **1. Assume Your CSV Looks Like This**

Example columns (you can adjust names):

```
artist_name,album_title,album_release_year,track_title,track_duration,track_number
Radiohead,OK Computer,1997,Paranoid Android,386,2
Radiohead,OK Computer,1997,Karma Police,260,6
Beatles,Abbey Road,1969,Come Together,259,1
...
```

---

# ✅ **2. Load CSV into a Staging Table**

Create a temporary/raw table with *no constraints*:

```sql
CREATE TABLE staging_music (
    artist_name VARCHAR(255),
    album_title VARCHAR(255),
    album_release_year INT,
    track_title VARCHAR(255),
    track_duration INT,
    track_number INT
);
```

---

## Load CSV

```sql
LOAD DATA INFILE '/path/to/file.csv'
INTO TABLE staging_music
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;
```

---

# ✅ **3. Insert Unique Artists**

```sql
INSERT INTO artists (name)
SELECT DISTINCT artist_name
FROM staging_music
WHERE artist_name IS NOT NULL
ON DUPLICATE KEY UPDATE name = name;
```

---

# ✅ **4. Insert Unique Albums**

Use the artist IDs:

```sql
INSERT INTO albums (title, release_year, artist_id)
SELECT DISTINCT
    s.album_title,
    s.album_release_year,
    a.id
FROM staging_music s
JOIN artists a ON a.name = s.artist_name
WHERE s.album_title IS NOT NULL;
```

---

# ✅ **5. Insert Tracks**

```sql
INSERT INTO tracks (title, duration_seconds, track_number, album_id)
SELECT
    s.track_title,
    s.track_duration,
    s.track_number,
    al.id
FROM staging_music s
JOIN artists ar  ON ar.name = s.artist_name
JOIN albums  al  ON al.title = s.album_title
                AND al.artist_id = ar.id;
```

---

# ☑️ Optional: Clean Up

```sql
DROP TABLE staging_music;
```

---

# ⭐ Summary Workflow

1. **Create `staging_music`** — flat unnormalized import table
2. **LOAD DATA INFILE** the CSV
3. **Insert artists** (dedupe via `INSERT ... SELECT DISTINCT`)
4. **Insert albums** (lookup artist_id)
5. **Insert tracks** (lookup album_id)

---

If you want, I can generate a **stored procedure**, a **single SQL script**, or a **Python/Node import script** to automate the entire process.


Below are **two complete scripts**—one in **Python (with `pymysql`)** and one in **Node.js (with `mysql2`)**—that import a *flat CSV* into your **artists → albums → tracks** normalized schema.

They both:

1. Read a single flat CSV (artist, album, track info per row)
2. Insert unique artists
3. Insert unique albums
4. Insert tracks with correct foreign keys
5. Use prepared statements
6. Automatically avoid duplicates

---

# ✅ **Python Version (using `pymysql`)**

### **Install**

```bash
pip install pymysql python-dotenv
```

---

### **`import_music.py`**

```python
import csv
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

connection = pymysql.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASS", ""),
    database=os.getenv("DB_NAME", "music"),
    charset="utf8mb4",
    cursorclass=pymysql.cursors.DictCursor
)

CSV_FILE = "music.csv"

def get_or_create_artist(cur, name):
    cur.execute("SELECT id FROM artists WHERE name=%s", (name,))
    row = cur.fetchone()
    if row:
        return row["id"]

    cur.execute(
        "INSERT INTO artists (name) VALUES (%s)",
        (name,)
    )
    return cur.lastrowid


def get_or_create_album(cur, title, year, artist_id):
    cur.execute("""
        SELECT id FROM albums
        WHERE title=%s AND artist_id=%s
    """, (title, artist_id))
    row = cur.fetchone()
    if row:
        return row["id"]

    cur.execute("""
        INSERT INTO albums (title, release_year, artist_id)
        VALUES (%s, %s, %s)
    """, (title, year, artist_id))

    return cur.lastrowid


def insert_track(cur, title, duration, track_num, album_id):
    cur.execute("""
        INSERT INTO tracks (title, duration_seconds, track_number, album_id)
        VALUES (%s, %s, %s, %s)
    """, (title, duration, track_num, album_id))


with connection:
    with connection.cursor() as cur:
        with open(CSV_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                artist_id = get_or_create_artist(cur, row["artist_name"])
                album_id = get_or_create_album(
                    cur,
                    row["album_title"],
                    row.get("album_release_year"),
                    artist_id
                )
                insert_track(
                    cur,
                    row["track_title"],
                    row.get("track_duration"),
                    row.get("track_number"),
                    album_id
                )

        connection.commit()

print("Import finished successfully.")
```

---

# ✅ **Node.js Version (using `mysql2` + `csv-parser`)**

### **Install**

```bash
npm install mysql2 csv-parser dotenv
```

---

### **`import_music.js`**

```js
import fs from "fs";
import csv from "csv-parser";
import dotenv from "dotenv";
import mysql from "mysql2/promise";

dotenv.config();

const CSV_FILE = "music.csv";

async function main() {
    const db = await mysql.createConnection({
        host: process.env.DB_HOST || "localhost",
        user: process.env.DB_USER || "root",
        password: process.env.DB_PASS || "",
        database: process.env.DB_NAME || "music",
    });

    async function getOrCreateArtist(name) {
        const [rows] = await db.execute(
            `SELECT id FROM artists WHERE name=?`,
            [name]
        );
        if (rows.length) return rows[0].id;

        const [insert] = await db.execute(
            `INSERT INTO artists (name) VALUES (?)`,
            [name]
        );
        return insert.insertId;
    }

    async function getOrCreateAlbum(title, year, artistId) {
        const [rows] = await db.execute(
            `SELECT id FROM albums WHERE title=? AND artist_id=?`,
            [title, artistId]
        );
        if (rows.length) return rows[0].id;

        const [insert] = await db.execute(
            `INSERT INTO albums (title, release_year, artist_id)
             VALUES (?, ?, ?)`,
            [title, year, artistId]
        );
        return insert.insertId;
    }

    async function insertTrack(title, duration, trackNum, albumId) {
        await db.execute(
            `INSERT INTO tracks (title, duration_seconds, track_number, album_id)
             VALUES (?, ?, ?, ?)`,
            [title, duration, trackNum, albumId]
        );
    }

    console.log("Importing...");

    const rows = [];

    fs.createReadStream(CSV_FILE)
        .pipe(csv())
        .on("data", (row) => rows.push(row))
        .on("end", async () => {
            for (const r of rows) {
                const artistId = await getOrCreateArtist(r.artist_name);
                const albumId = await getOrCreateAlbum(
                    r.album_title,
                    r.album_release_year,
                    artistId
                );
                await insertTrack(
                    r.track_title,
                    r.track_duration,
                    r.track_number,
                    albumId
                );
            }

            console.log("Import complete.");
            await db.end();
        });
}

main();
```

---

# ✅ If You Want More:

I can generate for you:

✔ A version optimized with bulk inserts
✔ A version with async concurrency
✔ Version using SQLAlchemy / Prisma / Drizzle
✔ A script that validates CSV data and reports errors
✔ A script that runs inside Docker

Just tell me what you'd like!
