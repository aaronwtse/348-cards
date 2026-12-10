import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)

# railway 
DB_PATH = os.environ.get('DB_PATH') or os.path.join(
    os.environ.get('RAILWAY_VOLUME_MOUNT_PATH', '.'), 'cards.db')

# connection

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def lookups(db):
    """Dropdown data, always read from the database (never hardcoded)."""
    return {
        'sets':     db.execute('SELECT * FROM sets ORDER BY name').fetchall(),
        'types':    db.execute('SELECT * FROM card_types ORDER BY type_name').fetchall(),
        'rarities': db.execute('SELECT * FROM rarities ORDER BY rarity_id').fetchall(),
    }


def form_values():
    """Pull a card's fields out of the submitted form (blank optional -> NULL)."""
    f = request.form
    return (
        f['name'],
        f['cost'],
        f['power'] or None,
        f['price'],
        f['set_id'] or None,
        f['type_id'] or None,
        f['rarity_id'] or None,
    )


# routes

@app.route('/')
def index():
    return render_template('index.html')


# add/edit/delete

@app.route('/cards')
def cards():
    db = get_db()
    all_cards = db.execute('''
        SELECT c.card_id, c.name, c.cost, c.power, c.price,
               s.name AS set_name, s.game,
               t.type_name, r.rarity_name
        FROM cards c
        LEFT JOIN sets s       ON c.set_id = s.set_id
        LEFT JOIN card_types t ON c.type_id = t.type_id
        LEFT JOIN rarities r   ON c.rarity_id = r.rarity_id
        ORDER BY c.name
    ''').fetchall()
    return render_template('cards.html', cards=all_cards)


@app.route('/cards/add', methods=['GET', 'POST'])
def add_card():
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute('BEGIN')
            db.execute('''
                INSERT INTO cards (name, cost, power, price, set_id, type_id, rarity_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', form_values())
            db.commit()
        except Exception as e:
            db.rollback()
            raise e
        return redirect(url_for('cards'))
    return render_template('card_form.html', card=None, **lookups(db))


@app.route('/cards/edit/<int:card_id>', methods=['GET', 'POST'])
def edit_card(card_id):
    db = get_db()
    if request.method == 'POST':
        try:
            db.execute('BEGIN')
            db.execute('''
                UPDATE cards
                SET name=?, cost=?, power=?, price=?, set_id=?, type_id=?, rarity_id=?
                WHERE card_id=?
            ''', form_values() + (card_id,))
            db.commit()
        except Exception as e:
            db.rollback()
            raise e
        return redirect(url_for('cards'))
    card = db.execute('SELECT * FROM cards WHERE card_id = ?', (card_id,)).fetchone()
    return render_template('card_form.html', card=card, **lookups(db))


@app.route('/cards/delete/<int:card_id>', methods=['POST'])
def delete_card(card_id):
    db = get_db()
    try:
        db.execute('BEGIN')
        db.execute('DELETE FROM cards WHERE card_id = ?', (card_id,))
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    return redirect(url_for('cards'))


# report

@app.route('/report')
def report():
    db = get_db()
    results = []
    stats = None
    ran = 'run' in request.args

    if ran:
        # Each filter is optional. Only fixed SQL fragments are appended to the
        # WHERE clause; every user-supplied value goes through a ? placeholder.
        conditions, params = [], []
        a = request.args

        if a.get('set_id'):
            conditions.append('c.set_id = ?');    params.append(a['set_id'])
        if a.get('type_id'):
            conditions.append('c.type_id = ?');   params.append(a['type_id'])
        if a.get('rarity_id'):
            conditions.append('c.rarity_id = ?'); params.append(a['rarity_id'])
        if a.get('min_cost'):
            conditions.append('c.cost >= ?');     params.append(a['min_cost'])
        if a.get('max_cost'):
            conditions.append('c.cost <= ?');     params.append(a['max_cost'])
        if a.get('min_price'):
            conditions.append('c.price >= ?');    params.append(a['min_price'])
        if a.get('max_price'):
            conditions.append('c.price <= ?');    params.append(a['max_price'])

        where = ('WHERE ' + ' AND '.join(conditions)) if conditions else ''

        results = db.execute(f'''
            SELECT c.card_id, c.name, c.cost, c.power, c.price,
                   s.name AS set_name, s.game,
                   t.type_name, r.rarity_name
            FROM cards c
            LEFT JOIN sets s       ON c.set_id = s.set_id
            LEFT JOIN card_types t ON c.type_id = t.type_id
            LEFT JOIN rarities r   ON c.rarity_id = r.rarity_id
            {where}
            ORDER BY c.price DESC
        ''', params).fetchall()

        stats = db.execute(f'''
            SELECT COUNT(*)     AS num_cards,
                   AVG(c.cost)  AS avg_cost,
                   AVG(c.price) AS avg_price,
                   SUM(c.price) AS total_value
            FROM cards c
            {where}
        ''', params).fetchone()

    return render_template('report.html', results=results, stats=stats,
                           ran=ran, **lookups(db))


if __name__ == '__main__':
    app.run(debug=True)