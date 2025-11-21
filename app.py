from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from predict import summarize
from preprocing import get
import requests
from gtts import gTTS
import os
app = Flask(__name__)

def create_connection():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    conn.commit()
    conn.close()

create_connection()

@app.route("/")
def home():
    URL = "http://newsapi.org/v2/top-headlines?country=in&apiKey=2e0ec8c57e8e4da7aef1822653d387ec"
    r = requests.get(url = URL)
    data = r.json()
    print(data)
    return render_template("Home.html",data=data)


@app.route("/text", methods=["GET", "POST"])
def predict():
    return render_template("text.html")

@app.route("/output", methods=["POST"])
def output():
    text = request.form.get("text")
    summary = summarize(paragraph=text)
    output = ' '.join(summary)
    tts = gTTS(text=output, lang='en')  
    tts.save("output.mp3")
    os.system("start output.mp3")

    return render_template("text.html", output=output)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            return redirect(url_for('home'))
        else:
            return "Invalid username or password"
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template("signup.html")

if __name__ == "__main__":
    app.run(debug=True)
