from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "segredo"

# -------------------------
# BANCO DE DADOS
# -------------------------
import os
import sqlite3

def conectar():
    caminho = os.path.join(os.path.dirname(__file__), "database.db")
    return sqlite3.connect(caminho)

def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)
    
    conn.commit()
    conn.close()

criar_tabela()

# -------------------------
# CADASTRO
# -------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user = request.form["username"]
        senha = request.form["password"]

        conn = conectar()
        cursor = conn.cursor()
        
        cursor.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", (user, senha))
        
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# -------------------------
# LOGIN
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        senha = request.form["password"]

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE username=? AND password=?", (user, senha))
        usuario = cursor.fetchone()

        conn.close()

        if usuario:
            session["user"] = user
            return redirect("/dashboard")
    
    return render_template("login.html")

# -------------------------
# DASHBOARD (READ)
# -------------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()

    conn.close()

    return render_template("dashboard.html", usuarios=usuarios)

# -------------------------
# EDITAR (UPDATE)
# -------------------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = conectar()
    cursor = conn.cursor()

    if request.method == "POST":
        user = request.form["username"]

        cursor.execute("UPDATE usuarios SET username=? WHERE id=?", (user, id))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    cursor.execute("SELECT * FROM usuarios WHERE id=?", (id,))
    usuario = cursor.fetchone()
    conn.close()

    return render_template("edit.html", usuario=usuario)

# -------------------------
# DELETAR (DELETE)
# -------------------------
@app.route("/delete/<int:id>")
def delete(id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM usuarios WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# -------------------------
# RODAR
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)