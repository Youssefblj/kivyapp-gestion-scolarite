# database.py
import sqlite3
from pathlib import Path

DB_PATH = Path("gestion.db")


class Database:
    def __init__(self):
        self.conn = sqlite3.connect(str(DB_PATH))
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        c = self.conn.cursor()

        # --- users ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
        """)

        # --- stagiaires ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS stagiaires (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT,
            prenom TEXT,
            groupe_id INTEGER
        )
        """)

        # --- groupes ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS groupes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT UNIQUE
        )
        """)

        # --- formateurs ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS formateurs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT,
            email TEXT UNIQUE,
            specialite TEXT
        )
        """)

        # --- modules ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS modules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT,
            filiere TEXT,
            heures_totales INTEGER DEFAULT 0
        )
        """)

        # --- notes ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stagiaire_id INTEGER,
            module_id INTEGER,
            note_cc1 REAL,
            note_cc2 REAL,
            note_cc3 REAL,
            note_efm REAL,
            note_finale REAL
        )
        """)

        # --- affectations ---
        c.execute("""
        CREATE TABLE IF NOT EXISTS affectations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            formateur_id INTEGER,
            module_id INTEGER,
            groupe_id INTEGER
        )
        """)

        self.conn.commit()
        self._create_default_data()

    # ================== Données de base ==================
    def _create_default_data(self):
        c = self.conn.cursor()

        # --- Utilisateurs test ---
        c.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)", ("dp", "dp123", "DP"))
        c.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)", ("form", "form123", "Formateur"))

        # --- Groupes ---
        groupes = ["DEV101", "DEV102", "FS201"]
        for g in groupes:
            c.execute("INSERT OR IGNORE INTO groupes (nom) VALUES (?)", (g,))

        # --- Formateurs ---
        formateurs = [
            ("Jean Dupont", "jean.dupont@ecole.com", "Développement"),
            ("Sophie Martin", "sophie.martin@ecole.com", "Design")
        ]
        for f in formateurs:
            c.execute("SELECT COUNT(*) FROM formateurs WHERE email = ?", (f[1],))
            if c.fetchone()[0] == 0:
                c.execute("INSERT INTO formateurs (nom, email, specialite) VALUES (?, ?, ?)", f)

        # --- Modules ---
        modules = [
            ("Python", "Développement", 60),
            ("JavaScript", "Web", 50),
            ("UX Design", "Design", 40),
            ("Base de Données", "Développement", 45)
        ]
        for m in modules:
            c.execute("INSERT OR IGNORE INTO modules (nom, filiere, heures_totales) VALUES (?, ?, ?)", m)

        # --- Stagiaires ---
        stagiaires = [
            ("Youssef", "El Amrani", "DEV101"),
            ("Sara", "Bennani", "DEV101"),
            ("Omar", "Essafi", "DEV102"),
            ("Leila", "Rami", "FS201")
        ]
        for s in stagiaires:
            c.execute("SELECT id FROM groupes WHERE nom = ?", (s[2],))
            g = c.fetchone()
            if g:
                c.execute("INSERT OR IGNORE INTO stagiaires (nom, prenom, groupe_id) VALUES (?, ?, ?)", (s[0], s[1], g["id"]))

        # --- Affectations (liaison formateur → module → groupe) ---
        c.execute("SELECT id FROM formateurs WHERE nom = 'Jean Dupont'")
        f1 = c.fetchone()
        c.execute("SELECT id FROM formateurs WHERE nom = 'Sophie Martin'")
        f2 = c.fetchone()

        c.execute("SELECT id FROM modules WHERE nom = 'Python'")
        m1 = c.fetchone()
        c.execute("SELECT id FROM modules WHERE nom = 'UX Design'")
        m2 = c.fetchone()

        c.execute("SELECT id FROM groupes WHERE nom = 'DEV101'")
        g1 = c.fetchone()
        c.execute("SELECT id FROM groupes WHERE nom = 'FS201'")
        g2 = c.fetchone()

        if f1 and m1 and g1:
            c.execute("INSERT OR IGNORE INTO affectations (formateur_id, module_id, groupe_id) VALUES (?, ?, ?)", (f1["id"], m1["id"], g1["id"]))
        if f2 and m2 and g2:
            c.execute("INSERT OR IGNORE INTO affectations (formateur_id, module_id, groupe_id) VALUES (?, ?, ?)", (f2["id"], m2["id"], g2["id"]))

        self.conn.commit()

    # ================== Authentification ==================
    def verify_user(self, username, password):
        c = self.conn.cursor()
        c.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
        row = c.fetchone()
        return row["role"] if row else None

    # ================== Stagiaires ==================
    def add_stagiaire(self, nom, prenom, groupe_nom):
        c = self.conn.cursor()
        c.execute("SELECT id FROM groupes WHERE nom = ?", (groupe_nom,))
        g = c.fetchone()
        if not g:
            raise ValueError(f"Groupe '{groupe_nom}' introuvable.")
        c.execute("INSERT INTO stagiaires (nom, prenom, groupe_id) VALUES (?, ?, ?)", (nom, prenom, g["id"]))
        self.conn.commit()

    def get_stagiaires(self):
        c = self.conn.cursor()
        c.execute("""
            SELECT s.id, s.nom, s.prenom, g.nom AS groupe_nom
            FROM stagiaires s
            LEFT JOIN groupes g ON s.groupe_id = g.id
            ORDER BY s.id
        """)
        return [dict(r) for r in c.fetchall()]

    def get_stagiaire_by_id(self, sid):
        c = self.conn.cursor()
        c.execute("""
            SELECT s.id, s.nom, s.prenom, g.nom AS groupe_nom
            FROM stagiaires s
            LEFT JOIN groupes g ON s.groupe_id = g.id
            WHERE s.id = ?
        """, (sid,))
        row = c.fetchone()
        return dict(row) if row else None

    def update_stagiaire(self, sid, nom, prenom, groupe_nom):
        c = self.conn.cursor()
        c.execute("SELECT id FROM groupes WHERE nom = ?", (groupe_nom,))
        g = c.fetchone()
        if not g:
            raise ValueError(f"Groupe '{groupe_nom}' introuvable.")
        c.execute("UPDATE stagiaires SET nom=?, prenom=?, groupe_id=? WHERE id=?", (nom, prenom, g["id"], sid))
        self.conn.commit()

    def delete_stagiaire(self, sid):
        c = self.conn.cursor()
        c.execute("DELETE FROM stagiaires WHERE id = ?", (sid,))
        self.conn.commit()

    def count_stagiaires_in_groupe(self, groupe_nom):
        c = self.conn.cursor()
        c.execute("SELECT COUNT(*) FROM stagiaires WHERE groupe_id = (SELECT id FROM groupes WHERE nom = ?)", (groupe_nom,))
        return c.fetchone()[0]

    # ================== Groupes ==================
    def list_groupes(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM groupes")
        return [dict(r) for r in c.fetchall()]

    # ================== Formateurs ==================
    def add_formateur(self, nom, email, specialite):
        c = self.conn.cursor()
        c.execute("INSERT INTO formateurs (nom, email, specialite) VALUES (?, ?, ?)", (nom, email, specialite))
        self.conn.commit()

    def get_formateurs(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM formateurs ORDER BY id DESC")
        return [dict(r) for r in c.fetchall()]

    def delete_formateur(self, fid):
        c = self.conn.cursor()
        c.execute("DELETE FROM formateurs WHERE id = ?", (fid,))
        self.conn.commit()

    # ================== Modules ==================
    def list_modules(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM modules")
        return [dict(r) for r in c.fetchall()]

    # ================== Affectations ==================
    def affecter_formateur(self, formateur_id, groupe_nom, module_nom):
        c = self.conn.cursor()
        c.execute("SELECT id FROM groupes WHERE nom=?", (groupe_nom,))
        g = c.fetchone()
        c.execute("SELECT id FROM modules WHERE nom=?", (module_nom,))
        m = c.fetchone()
        if not g or not m:
            raise ValueError("Groupe ou module introuvable.")
        c.execute("INSERT INTO affectations (formateur_id, module_id, groupe_id) VALUES (?, ?, ?)", (formateur_id, m["id"], g["id"]))
        self.conn.commit()

    # ================== Notes ==================
    def add_note(self, stagiaire_nom, module_nom, note_cc1, note_efm):
        c = self.conn.cursor()
        c.execute("SELECT id FROM stagiaires WHERE nom || ' ' || prenom = ?", (stagiaire_nom,))
        s = c.fetchone()
        c.execute("SELECT id FROM modules WHERE nom = ?", (module_nom,))
        m = c.fetchone()
        if not s or not m:
            raise ValueError("Stagiaire ou module introuvable.")
        note_finale = (note_cc1 * 0.25) + (note_efm * 0.75)
        c.execute("INSERT INTO notes (stagiaire_id, module_id, note_cc1, note_efm, note_finale) VALUES (?, ?, ?, ?, ?)", (s["id"], m["id"], note_cc1, note_efm, note_finale))
        self.conn.commit()
        return note_finale

    def get_notes_par_module(self, module_nom):
        c = self.conn.cursor()
        c.execute("""
            SELECT s.nom || ' ' || s.prenom AS stagiaire, n.note_cc1, n.note_efm, n.note_finale
            FROM notes n
            JOIN stagiaires s ON s.id = n.stagiaire_id
            JOIN modules m ON m.id = n.module_id
            WHERE m.nom = ?
            ORDER BY s.nom
        """, (module_nom,))
        return [dict(r) for r in c.fetchall()]
