import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / 'instance' / 'breakpoint.db'


def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS scenarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL CHECK(price > 0),
            variable_cost INTEGER NOT NULL CHECK(variable_cost >= 0),
            fixed_cost INTEGER NOT NULL CHECK(fixed_cost >= 0),
            planned_quantity INTEGER NOT NULL CHECK(planned_quantity >= 0),
            created_at TEXT NOT NULL DEFAULT (date('now')),
            updated_at TEXT NOT NULL DEFAULT (date('now'))
        )''')


def all_scenarios():
    with connect() as db:
        return db.execute('SELECT * FROM scenarios ORDER BY id DESC').fetchall()


def get_scenario(sid):
    with connect() as db:
        return db.execute('SELECT * FROM scenarios WHERE id = ?', (sid,)).fetchone()


def save_scenario(data, sid=None):
    with connect() as db:
        if sid:
            db.execute('''UPDATE scenarios SET name=?, price=?, variable_cost=?, fixed_cost=?,
                planned_quantity=?, updated_at=date('now') WHERE id=?''',
                (data['name'], data['price'], data['variable_cost'], data['fixed_cost'], data['planned_quantity'], sid))
        else:
            db.execute('''INSERT INTO scenarios(name,price,variable_cost,fixed_cost,planned_quantity)
                VALUES(?,?,?,?,?)''', (data['name'], data['price'], data['variable_cost'], data['fixed_cost'], data['planned_quantity']))


def delete_scenario(sid):
    with connect() as db:
        db.execute('DELETE FROM scenarios WHERE id=?', (sid,))


def seed_demo():
    examples = [
        ('Кофейня — прибыльный сценарий', 100000, 60000, 8000000, 250),
        ('Магазин одежды — ниже безубыточности', 250000, 150000, 15000000, 50),
        ('Пекарня — неположительная маржа', 90000, 95000, 5000000, 180),
    ]
    with connect() as db:
        for row in examples:
            exists = db.execute('SELECT id FROM scenarios WHERE name=?', (row[0],)).fetchone()
            if not exists:
                db.execute('INSERT INTO scenarios(name,price,variable_cost,fixed_cost,planned_quantity) VALUES(?,?,?,?,?)', row)
