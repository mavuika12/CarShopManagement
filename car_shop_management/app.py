from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "cars.db"

app = Flask(__name__)
app.secret_key = "replace-with-a-random-secret"  # for flash messages

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not DB_PATH.exists():
        conn = get_db_connection()
        conn.execute("""CREATE TABLE cars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            year INTEGER NOT NULL,
            price REAL NOT NULL,
            status TEXT NOT NULL
        );""")
        # add sample data
        conn.execute("INSERT INTO cars (brand, model, year, price, status) VALUES (?, ?, ?, ?, ?)",
                     ("Toyota", "Corolla", 2018, 450000.00, "Available"))
        conn.execute("INSERT INTO cars (brand, model, year, price, status) VALUES (?, ?, ?, ?, ?)",
                     ("Honda", "Civic", 2019, 550000.00, "Sold"))
        conn.commit()
        conn.close()

@app.route('/')
def index():
    conn = get_db_connection()
    cars = conn.execute("SELECT * FROM cars ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('index.html', cars=cars)

@app.route('/add', methods=('GET','POST'))
def add_car():
    if request.method == 'POST':
        brand = request.form['brand'].strip()
        model = request.form['model'].strip()
        year = request.form['year'].strip()
        price = request.form['price'].strip()
        status = request.form['status'].strip()

        if not (brand and model and year and price and status):
            flash('All fields are required.', 'danger')
        else:
            try:
                year_i = int(year)
                price_f = float(price)
            except ValueError:
                flash('Year must be an integer and Price must be a number.', 'danger')
                return render_template('add_car.html', form=request.form)

            conn = get_db_connection()
            conn.execute("INSERT INTO cars (brand, model, year, price, status) VALUES (?, ?, ?, ?, ?)",
                         (brand, model, year_i, price_f, status))
            conn.commit()
            conn.close()
            flash('Car added successfully.', 'success')
            return redirect(url_for('index'))

    return render_template('add_car.html')

@app.route('/edit/<int:car_id>', methods=('GET','POST'))
def edit_car(car_id):
    conn = get_db_connection()
    car = conn.execute("SELECT * FROM cars WHERE id = ?", (car_id,)).fetchone()
    if car is None:
        conn.close()
        flash('Car not found.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        brand = request.form['brand'].strip()
        model = request.form['model'].strip()
        year = request.form['year'].strip()
        price = request.form['price'].strip()
        status = request.form['status'].strip()

        if not (brand and model and year and price and status):
            flash('All fields are required.', 'danger')
        else:
            try:
                year_i = int(year)
                price_f = float(price)
            except ValueError:
                flash('Year must be an integer and Price must be a number.', 'danger')
                return render_template('edit_car.html', car=car)

            conn.execute("UPDATE cars SET brand=?, model=?, year=?, price=?, status=? WHERE id=?",
                         (brand, model, year_i, price_f, status, car_id))
            conn.commit()
            conn.close()
            flash('Car updated successfully.', 'success')
            return redirect(url_for('index'))

    conn.close()
    return render_template('edit_car.html', car=car)

@app.route('/delete/<int:car_id>', methods=('POST',))
def delete_car(car_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM cars WHERE id = ?", (car_id,))
    conn.commit()
    conn.close()
    flash('Car deleted.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
