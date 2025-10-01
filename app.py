from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3, openai, bcrypt

app = Flask(__name__)
app.secret_key = "supersecretkey"
openai.api_key = "sk-your-key"

# --- Database setup ---
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT)")
    conn.commit()
    conn.close()

init_db()

# --- Routes ---
@app.route("/")
def home():
    if "user" in session:
        return redirect("/dashboard")
    return render_template("index.html")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = bcrypt.hashpw(request.form["password"].encode(), bcrypt.gensalt())
        try:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("INSERT INTO users (email,password) VALUES (?,?)", (email,password))
            conn.commit()
            conn.close()
            return redirect("/login")
        except:
            return "User already exists."
    return render_template("signup.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"].encode()
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=?",(email,))
        user = c.fetchone()
        conn.close()
        if user and bcrypt.checkpw(password,user[2]):
            session["user"]=user[1]
            return redirect("/dashboard")
        return "Invalid login"
    return render_template("login.html")

@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    answer = ""
    if request.method=="POST":
        prompt=request.form["prompt"]
        res = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role":"user","content":prompt}]
        )
        answer=res["choices"][0]["message"]["content"]
    return render_template("dashboard.html", user=session["user"], answer=answer)

@app.route("/logout")
def logout():
    session.pop("user",None)
    return redirect("/")

if __name__=="__main__":
    app.run(debug=True)
