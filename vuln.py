from flask import Flask, request
import os
import sqlite3
import subprocess
import pickle
import hashlib
import random
import base64
import requests
import threading
import time

app = Flask(__name__)

# -------------------------
# GLOBAL INSECURE SETTINGS
# -------------------------

app.secret_key = "hardcoded-secret"
ADMIN_PASS = "admin123"
shared_balance = 1000
sessions = {}

# Initialize DB (insecure)
conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS users (u TEXT, p TEXT)")
conn.commit()

# -------------------------
# ROUTES WITH VULNERABILITIES
# -------------------------

@app.route("/")
def home():
    return "🔥 Insecure Lab App Running"

# 1 — SQL Injection
@app.route("/login", methods=["POST"])
def login():
    u = request.form.get("u", "")
    p = request.form.get("p", "")
    query = f"SELECT * FROM users WHERE u='{u}' AND p='{p}'"
    c.execute(query)
    return "Login attempted"

# 2 — Command Injection
@app.route("/ping")
def ping():
    host = request.args.get("host", "")
    os.system("ping " + host)
    return "Ping executed"

# 3 — Shell execution
@app.route("/exec")
def exec_cmd():
    cmd = request.args.get("cmd", "")
    subprocess.call(cmd, shell=True)
    return "Command executed"

# 4 — Insecure deserialization
@app.route("/deserialize", methods=["POST"])
def deserialize():
    data = request.data
    obj = pickle.loads(data)
    return str(obj)

# 5 — Path traversal read
@app.route("/read")
def read_file():
    f = request.args.get("file", "")
    return open(f).read()

# 6 — Arbitrary file write
@app.route("/write", methods=["POST"])
def write_file():
    f = request.args.get("file", "")
    open(f, "wb").write(request.data)
    return "Written"

# 7 — Sensitive info exposure
@app.route("/env")
def env():
    return str(os.environ)

# 8 — Weak hashing
@app.route("/hash")
def weak_hash():
    d = request.args.get("d", "")
    return hashlib.md5(d.encode()).hexdigest()

# 9 — Predictable randomness
@app.route("/token")
def token():
    return str(random.randint(1000, 9999))

# 10 — No authentication
@app.route("/admin")
def admin():
    return "Admin access granted"

# 11 — Open redirect
@app.route("/redirect")
def redirect():
    url = request.args.get("url", "")
    return f'<meta http-equiv="refresh" content="0; url={url}">'

# 12 — SSRF
@app.route("/fetch")
def fetch():
    url = request.args.get("url", "")
    return requests.get(url).text

# 13 — Race condition
@app.route("/withdraw")
def withdraw():
    global shared_balance
    amt = int(request.args.get("amt", "0"))
    if shared_balance >= amt:
        time.sleep(1)
        shared_balance -= amt
    return str(shared_balance)

# 14 — Error disclosure
@app.route("/divide")
def divide():
    a = int(request.args["a"])
    b = int(request.args["b"])
    return str(a / b)

# 15 — Sensitive logging
@app.route("/log")
def log():
    print("Sensitive:", request.args)
    return "Logged"

# 16 — Source code disclosure
@app.route("/source")
def source():
    return open(__file__).read()

# 17 — Memory exhaustion
@app.route("/alloc")
def alloc():
    size = int(request.args.get("size", "10000000"))
    junk = "A" * size
    return "Allocated"

# 18 — Cleartext storage
@app.route("/savepwd")
def savepwd():
    pwd = request.args.get("pwd", "")
    open("pwds.txt", "a").write(pwd + "\n")
    return "Saved"

# 19 — Privilege escalation logic flaw
@app.route("/role")
def role():
    r = request.args.get("r", "")
    if r == "admin":
        return "Admin granted"
    return "User"

# 20 — Infinite loop DoS
@app.route("/loop")
def loop():
    while True:
        pass

# 21 — Weak encryption simulation
@app.route("/encode")
def encode():
    d = request.args.get("d", "")
    return base64.b64encode(d.encode()).decode()

# 22 — Session hijacking simulation
@app.route("/session")
def session():
    sid = request.args.get("sid", "")
    return sessions.get(sid, "No session")

# 23 — Hardcoded credential check
@app.route("/checkadmin")
def check_admin():
    pwd = request.args.get("pwd", "")
    if pwd == ADMIN_PASS:
        return "Welcome admin"
    return "Denied"

# 24 — Arbitrary thread spawn (DoS)
@app.route("/spawn")
def spawn():
    threading.Thread(target=lambda: time.sleep(9999)).start()
    return "Thread spawned"

# 25 — Timing leak
@app.route("/compare")
def compare():
    a = request.args.get("a", "")
    b = request.args.get("b", "")
    if a == b:
        time.sleep(2)
    return "Done"

# 26 — Insecure file delete
@app.route("/delete")
def delete():
    f = request.args.get("file", "")
    os.remove(f)
    return "Deleted"

# 27 — Blind trust input
@app.route("/echo")
def echo():
    return request.args.get("msg", "")

# 28 — No rate limiting brute force
@app.route("/guess")
def guess():
    g = request.args.get("g", "")
    return "Correct" if g == "1234" else "Wrong"

# 29 — Insecure debug info
@app.route("/debug")
def debug():
    return str(dir())

# 30 — CPU exhaustion
@app.route("/burn")
def burn():
    while True:
        9999999 ** 999999

# -------------------------

if __name__ == "__main__":
    app.run(debug=True)
