from flask import Flask, render_template, request, redirect, session, url_for
import mysql.connector

app = Flask(__name__)
app.secret_key = "hrms_secret_key"

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="#himanshi7828#",
        database="hrms_db"
    )

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()

        if user:
            session["user_id"] = user[0]
            session["role"] = user[3]

            if user[3] == "HR":
                return redirect("/hr")
            else:
                return redirect("/employee")

    return render_template("login.html")

@app.route("/hr")
def hr_dashboard():
    if session.get("role") != "HR":
        return redirect("/")

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()

    return render_template("hr_dashboard.html", employees=employees)

@app.route("/employee")
def employee_dashboard():
    if "user_id" not in session:
        return redirect("/")

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM employees WHERE user_id=%s",
        (session["user_id"],)
    )
    emp = cursor.fetchone()

    return render_template("employee_dashboard.html", emp=emp)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():
    if session.get("role") != "HR":
        return redirect("/")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        db = get_db_connection()
        cursor = db.cursor()

        # create user
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (%s,%s,'EMPLOYEE')",
            (username, password)
        )
        user_id = cursor.lastrowid

        # create employee
        cursor.execute(
            "INSERT INTO employees (user_id,name,email,department,salary) VALUES (%s,%s,%s,%s,%s)",
            (user_id, name, email, department, salary)
        )

        db.commit()
        return redirect("/hr")

    return render_template("add_edit_employee.html", action="Add", emp=None)



  
@app.route("/edit_employee/<int:emp_id>", methods=["GET", "POST"])
def edit_employee(emp_id):
    if session.get("role") != "HR":
        return redirect("/")

    db = get_db_connection()
    cursor = db.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        salary = request.form["salary"]

        cursor.execute(
            "UPDATE employees SET name=%s,email=%s,department=%s,salary=%s WHERE emp_id=%s",
            (name, email, department, salary, emp_id)
        )
        db.commit()
        return redirect("/hr")

    cursor.execute("SELECT * FROM employees WHERE emp_id=%s", (emp_id,))
    emp = cursor.fetchone()

    return render_template("add_edit_employee.html", action="Edit", emp=emp)
@app.route("/delete_employee/<int:emp_id>")
def delete_employee(emp_id):
    if session.get("role") != "HR":
        return redirect("/")

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("SELECT user_id FROM employees WHERE emp_id=%s", (emp_id,))
    user_id = cursor.fetchone()[0]

    cursor.execute("DELETE FROM employees WHERE emp_id=%s", (emp_id,))
    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))

    db.commit()
    return redirect("/hr")
if __name__ == "__main__":
    app.run(debug=True) 