from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'mysecret123'   # change later for security

# ================= DATABASE INIT =================
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Perfumes Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS perfumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            inspired_by TEXT
        )
    ''')

    # Sales Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            perfume_id INTEGER,
            quantity TEXT,
            sale_price REAL,
            cost_price REAL,
            type TEXT,
            date TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # CHANGE THESE CREDENTIALS
        if email == "admin@gmail.com" and password == "12345":
            session['user'] = email
            return redirect('/')

    return render_template('login.html')

# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# ================= HOME =================
@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute('''
        SELECT sales.id, perfumes.name, perfumes.inspired_by,
               sales.quantity, sales.sale_price, sales.cost_price,
               (sales.sale_price - sales.cost_price) as profit,
               sales.type, sales.date
        FROM sales
        JOIN perfumes ON sales.perfume_id = perfumes.id
        ORDER BY sales.date DESC
    ''')

    sales = c.fetchall()

    total_sale = sum([s[4] for s in sales])
    total_cost = sum([s[5] for s in sales])
    total_profit = sum([s[6] for s in sales])

    conn.close()

    return render_template('index.html',
                           sales=sales,
                           total_sale=total_sale,
                           total_cost=total_cost,
                           total_profit=total_profit)

# ================= ADD + VIEW PERFUMES =================
@app.route('/add_perfume', methods=['GET', 'POST'])
def add_perfume():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        inspired = request.form['inspired']

        c.execute("INSERT INTO perfumes (name, inspired_by) VALUES (?, ?)",
                  (name, inspired))
        conn.commit()

    c.execute("SELECT * FROM perfumes ORDER BY id DESC")
    perfumes = c.fetchall()

    conn.close()
    return render_template('add_perfume.html', perfumes=perfumes)

# ================= DELETE PERFUME =================
@app.route('/delete_perfume/<int:id>')
def delete_perfume(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("DELETE FROM perfumes WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/add_perfume')

# ================= UPDATE PERFUME =================
@app.route('/update_perfume/<int:id>', methods=['GET', 'POST'])
def update_perfume(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        inspired = request.form['inspired']

        c.execute("UPDATE perfumes SET name=?, inspired_by=? WHERE id=?",
                  (name, inspired, id))
        conn.commit()
        conn.close()
        return redirect('/add_perfume')

    c.execute("SELECT * FROM perfumes WHERE id=?", (id,))
    perfume = c.fetchone()
    conn.close()

    return render_template('update_perfume.html', perfume=perfume)

# ================= ADD SALE =================
@app.route('/add_sale', methods=['GET', 'POST'])
def add_sale():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM perfumes")
    perfumes = c.fetchall()

    if request.method == 'POST':
        perfume_id = request.form['perfume']
        quantity = request.form['quantity']
        sale_price = float(request.form['sale_price'])
        cost_price = float(request.form['cost_price'])
        sale_type = request.form['type']
        date = request.form['date']

        c.execute('''
            INSERT INTO sales (perfume_id, quantity, sale_price, cost_price, type, date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (perfume_id, quantity, sale_price, cost_price, sale_type, date))

        conn.commit()
        conn.close()

        return redirect('/')

    conn.close()
    return render_template('add_sale.html', perfumes=perfumes)

# ================= DELETE SALE =================
@app.route('/delete/<int:id>')
def delete_sale(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("DELETE FROM sales WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# ================= RUN =================
if __name__ == '__main__':
    app.run(debug=True)