from flask import Flask, render_template, request, redirect # type: ignore
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session

app = Flask(__name__)

app.secret_key = "super-secret-key"


def get_db():
    conn = sqlite3.coonect("crm.db")
    conn.row_factory = sqlite3
    return conn

def init_db():
    conn = sqlite3.connect("crm.db")
    cursor = conn.cursor()
   
    cursor.execute(""" 
               CREATE TABLE IF NOT EXISTS users (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               username TEXT NOT NULL UNIQUE,
               password TEXT NOT NULL
              )
               """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL, 
            phone TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_user(username, password):
    hashed_password = generate_password_hash(password)
    conn = sqlite3.connect(DATABASE) # type: ignore
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, hashed_password)
    )

    conn.commit()
    conn.close()

def add_customer(name, email, phone):
    conn = sqlite3.connect(DATABASE) # type: ignore
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)",
        (name, email, phone)
    )

    conn.commit()
    conn.close()

def get_customers():
    conn = sqlite3.connect(DATABASE) # type: ignore
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customers")
    customers = cursor.fetchall()

    conn.close()
    return customers

def delete_customer(customer_id):
    conn = sqlite3.connect(DATABASE) # type: ignore
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM customers WHERE id = ?",
        (customer_id,)
    )

    conn.commit()
    conn.close()

@app.route("/add_customer", methods=["GET", "POST"])
def add_customer():
    if "user" not in session:
        return redirect("/login")
    
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]

        add_customer(name, email, phone)
        return redirect("/customers")
    
    return render_template("add_customer.html")

@app.route('/')
def home():
    return "Database created successfully!"

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
    
        try:
            add_user(username, password) 
            return redirect("/success")
        except sqlite3.IntegrityError:
            error = "Username already exists"
            
    return    render_template("register.html", error=error)

@app.route("/success")
def success():
    return "Registration successful!"

@app.route("/login", methods=["GET","POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE) # type: ignore
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()
        conn.close()

        print("USER FROM DB:", user)

        if user and check_password_hash(user[0], password):
            session["user"] = username
            print("SESSION AFTER LOGIN:", session)
            return redirect("/customers")
        else:
            error ="Invalid username or password"
        
    return render_template("login.html", error=error)

@app.route("/customers")
def customer():
    if "user" not in session:
        return redirect("/login")

    customers = get_customers()
    return render_template("customers.html", customers=customers)
    
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    
    return f"welcome, {session['user']}! This is dashboard"


@app.route("/delete_customer/<int:id>")
def delete_customer_route(id):
    if "user" not in session:
        return redirect("/login")
    
    delete_customer(id)
    return redirect("/customers")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")
 
if __name__ == "__main__":
    init_db()
    app.run(debug=True)