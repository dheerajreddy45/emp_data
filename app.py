from flask import Flask,redirect,render_template,url_for,session,request,flash
import mysql.connector
from datetime import timedelta
app = Flask(__name__)
app.secret_key = "abc"
app.permanent_session_lifetime = timedelta(minutes=2)

mydb = mysql.connector.connect(
host  = 'localhost',
user = 'root',
password = '05112003',
database = 'employee_db'
)
cursor = mydb.cursor(dictionary=True)


def check_session():
   if 'user' not in session:
      Flask('Session expired! Please log in again.')
      return False
   return True

@app.route('/')
def index():
    return render_template('index.html')
# registration
@app.route('/register', methods=['GET','POST'])
def register():
   if request.method == "POST":
      username = request.form['username']
      email = request.form['email']
      password = request.form['password']
      cursor.execute("INSERT INTO users(username, password, email) VALUES (%s, %s, %s)",(username,password,email))
      mydb.commit()
      return redirect(url_for('login')) 
    # means it moves to login
   return render_template("register.html")
#now login route
@app.route('/login', methods=["GET", "POST"])
def login():
   if request.method == "POST":
      username = request.form['username']
      password = request.form['password']
      cursor.execute("SELECT * FROM users WHERE username=%s and password=%s",(username,password))
      user = cursor.fetchone()
      if user:
        session.permanent = True
        session['user'] = username
        session['role'] = user.get('role', 'employee')

        if session['role'] == 'admin':
         return redirect(url_for('admin_page'))
        else:
         return redirect(url_for("view"))
      else:
       return render_template("login.html",error="Invalid username or Password!")
   return render_template('login.html')
#adminlogin
@app.route('/admin_login', methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
      username = request.form['username']
      password = request.form['password']
      cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role='admin'", (username, password))
      admin = cursor.fetchone()
      if admin:
         session.permanent = True
         session['user'] = admin['username']
         session['role'] = admin['role']
         return redirect(url_for('admin_page'))
      else:
         return render_template("admin_login.html", error="Invalid Admin Credentials!")
    return render_template("admin_login.html")
#admin page
@app.route('/admin')
def admin_page():
   if  not check_session() or session['role'] != 'admin':
      return redirect(url_for("admin_login"))
   cursor.execute("SELECT * FROM employees")
   employees = cursor.fetchall()
   return render_template("admin.html",employees=employees, user=session['user'])
#now logout
@app.route('/logout')
def logout():
   session.clear()
   flash("You have been logged out succesfully.")
   return redirect(url_for('index'))
#adding employee
@app.route('/add', methods=["GET","POST"])
def add():
   if  not check_session() or session['role'] != 'admin':
      return redirect(url_for('admin_login'))
   if request.method == "POST":
      name = request.form['name']
      age = request.form['age']
      phone = request.form['phone']
      department = request.form['department']
      salary = request.form['salary']
      cursor.execute("INSERT INTO employees(name, age, phone, department, salary) VALUES (%s,%s,%s,%s,%s)",
                     (name,age,phone,department,salary))
      mydb.commit()
      return redirect(url_for('admin_page'))
   return render_template('add.html')
# view employees next
@app.route('/employees')
def view():
   if  not check_session():
      return redirect(url_for('login'))
   # cursor = mydb.cursor(dictionary=True)
   username = session['user']
   role = session.get('role', 'employee')
   if role == 'admin':
    cursor.execute("SELECT * FROM employees")
   else:
      cursor.execute("SELECT * FROM employees WHERE name=%s", (username,))

   employees = cursor.fetchall()
   return render_template('view.html', employees=employees, role=role, user=username)
#edit employees
@app.route('/edit/<int:id>', methods=["GET","POST"])
def edit(id):
   if  not check_session() or session['role'] != 'admin':
      return redirect(url_for('admin_login'))
   if session['role'] != 'admin':
      return "Access Denied Employee cannot change data"
   cursor.execute("SELECT * FROM employees WHERE id=%s",(id,))
   emp = cursor.fetchone()
   if request.method == "POST":
      name = request.form['name']
      age = request.form['age']
      phone = request.form['phone']
      department = request.form['department']
      salary = request.form['salary']
      cursor.execute("UPDATE employees set name=%s, age=%s, phone=%s, department=%s, salary=%s WHERE id=%s",
      (name,age,phone,department,salary,id))
      mydb.commit()
      return redirect(url_for('admin_page'))
   return render_template('edit.html', employee=emp)
#delete 
@app.route('/delete/<int:id>')
def delete(id):
   if  not check_session() or session['role'] != 'admin':
      return "Acess Denied"
   if session['role'] != 'admin':
      return "Access Denied — only admin can delete employees."

   cursor.execute("DELETE FROM employees WHERE id=%s", (id,))
   mydb.commit()
   return redirect(url_for('admin_page'))

if __name__ == "__main__":
   app.run(debug=True)
