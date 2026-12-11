import os, uuid
from functools import wraps
from flask import Flask, request, jsonify, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import config
from database.db import get_db, init_db
from matching.engine import find_matches

app = Flask(__name__, static_folder=config.FRONTEND_DIR, static_url_path="")
app.secret_key = config.SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
os.makedirs(config.UPLOAD_DIR, exist_ok=True)
init_db()

def login_required(admin=False):
    def deco(fn):
        @wraps(fn)
        def wrap(*a, **k):
            if "uid" not in session:
                return jsonify(error="Please log in."), 401
            if admin and session.get("role") != "admin":
                return jsonify(error="Admins only."), 403
            return fn(*a, **k)
        return wrap
    return deco

def rows(q, args=()):
    conn = get_db(); r = [dict(x) for x in conn.execute(q, args).fetchall()]; conn.close(); return r

# ---------- pages ----------
@app.route("/")
def home():
    return app.send_static_file("index.html")

@app.route("/uploads/<path:name>")
def uploads(name):
    return send_from_directory(config.UPLOAD_DIR, name)

# ---------- auth ----------
@app.post("/api/register")
def register():
    d = request.get_json() or {}
    if not all(d.get(k) for k in ("name", "email", "password")) or len(d["password"]) < 6:
        return jsonify(error="Name, email and a password of 6+ characters are required."), 400
    conn = get_db()
    try:
        conn.execute("INSERT INTO users(name,email,roll_no,password_hash) VALUES (?,?,?,?)",
                     (d["name"], d["email"].lower(), d.get("roll_no"), generate_password_hash(d["password"])))
        conn.commit()
    except Exception:
        return jsonify(error="That email is already registered."), 409
    finally:
        conn.close()
    return jsonify(ok=True), 201

@app.post("/api/login")
def login():
    d = request.get_json() or {}
    conn = get_db()
    u = conn.execute("SELECT * FROM users WHERE email=?", ((d.get("email") or "").lower(),)).fetchone()
    conn.close()
    if not u or not check_password_hash(u["password_hash"], d.get("password") or ""):
        return jsonify(error="Wrong email or password."), 401
    session.update(uid=u["id"], role=u["role"], name=u["name"])
    return jsonify(name=u["name"], role=u["role"])

@app.post("/api/logout")
def logout():
    session.clear(); return jsonify(ok=True)

@app.get("/api/me")
def me():
    if "uid" not in session: return jsonify(error="Not logged in."), 401
    return jsonify(id=session["uid"], name=session["name"], role=session["role"])

# ---------- items ----------
@app.post("/api/items")
@login_required()
def create_item():
    f = request.form
    if f.get("kind") not in ("lost", "found") or not f.get("title") or not f.get("category"):
        return jsonify(error="Type, title and category are required."), 400
    image = None
    file = request.files.get("image")
    if file and file.filename:
        ext = file.filename.rsplit(".", 1)[-1].lower()
        if ext not in config.ALLOWED_EXT:
            return jsonify(error="Photo must be PNG, JPG or WEBP."), 400
        image = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        file.save(os.path.join(config.UPLOAD_DIR, image))
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO items(user_id,kind,title,category,colour,brand,description,location,image) VALUES (?,?,?,?,?,?,?,?,?)",
        (session["uid"], f["kind"], f["title"], f["category"], f.get("colour"), f.get("brand"),
         f.get("description"), f.get("location"), image))
    conn.commit(); new_id = cur.lastrowid; conn.close()
    return jsonify(id=new_id), 201

@app.get("/api/items")
@login_required()
def list_items():
    q, kind, cat = request.args.get("q", "").strip(), request.args.get("kind"), request.args.get("category")
    sql, args = "SELECT i.*, u.name AS owner FROM items i JOIN users u ON u.id=i.user_id WHERE i.status!='returned'", []
    if kind in ("lost", "found"): sql += " AND i.kind=?"; args.append(kind)
    if cat: sql += " AND i.category=?"; args.append(cat)
    if q:
        sql += " AND (i.title LIKE ? OR i.description LIKE ? OR i.brand LIKE ? OR i.colour LIKE ? OR i.location LIKE ?)"
        args += [f"%{q}%"] * 5
    return jsonify(rows(sql + " ORDER BY i.created_at DESC", args))

@app.get("/api/my/items")
@login_required()
def my_items():
    return jsonify(rows("SELECT * FROM items WHERE user_id=? ORDER BY created_at DESC", (session["uid"],)))

@app.get("/api/items/<int:item_id>/matches")
@login_required()
def matches(item_id):
    item = rows("SELECT * FROM items WHERE id=?", (item_id,))
    if not item: return jsonify(error="Item not found."), 404
    item = item[0]
    other = "found" if item["kind"] == "lost" else "lost"
    cands = rows("SELECT * FROM items WHERE kind=? AND status='open' AND user_id!=?", (other, item["user_id"]))
    return jsonify(find_matches(item, cands, config.MATCH_THRESHOLD))

@app.get("/api/stats")
@login_required()
def stats():
    r = rows("""SELECT
      SUM(kind='lost' AND status!='returned') AS lost,
      SUM(kind='found' AND status!='returned') AS found,
      SUM(status='returned') AS returned FROM items""")[0]
    return jsonify({k: v or 0 for k, v in r.items()})

# ---------- claims ----------
@app.post("/api/items/<int:item_id>/claim")
@login_required()
def claim(item_id):
    msg = ((request.get_json() or {}).get("message") or "").strip()
    if len(msg) < 10:
        return jsonify(error="Describe something only the owner would know (10+ characters)."), 400
    item = rows("SELECT * FROM items WHERE id=?", (item_id,))
    if not item or item[0]["status"] != "open": return jsonify(error="Item is not available."), 404
    if item[0]["user_id"] == session["uid"]: return jsonify(error="You cannot claim your own report."), 400
    conn = get_db()
    conn.execute("INSERT INTO claims(item_id,claimant_id,message) VALUES (?,?,?)", (item_id, session["uid"], msg))
    conn.commit(); conn.close()
    return jsonify(ok=True), 201

@app.get("/api/my/claims")
@login_required()
def my_claims():
    """Claims I made, and claims made on items I reported."""
    made = rows("""SELECT c.*, i.title FROM claims c JOIN items i ON i.id=c.item_id
                   WHERE c.claimant_id=? ORDER BY c.created_at DESC""", (session["uid"],))
    received = rows("""SELECT c.*, i.title, u.name AS claimant FROM claims c
                       JOIN items i ON i.id=c.item_id JOIN users u ON u.id=c.claimant_id
                       WHERE i.user_id=? ORDER BY c.created_at DESC""", (session["uid"],))
    return jsonify(made=made, received=received)

@app.post("/api/claims/<int:cid>/decide")
@login_required()
def decide(cid):
    decision = (request.get_json() or {}).get("decision")
    if decision not in ("approved", "rejected"): return jsonify(error="Invalid decision."), 400
    c = rows("""SELECT c.*, i.user_id AS owner FROM claims c JOIN items i ON i.id=c.item_id WHERE c.id=?""", (cid,))
    if not c or c[0]["owner"] != session["uid"]: return jsonify(error="Not allowed."), 403
    conn = get_db()
    conn.execute("UPDATE claims SET status=? WHERE id=?", (decision, cid))
    if decision == "approved":
        conn.execute("UPDATE items SET status='claimed' WHERE id=?", (c[0]["item_id"],))
    conn.commit(); conn.close()
    return jsonify(ok=True)

@app.post("/api/items/<int:item_id>/returned")
@login_required()
def mark_returned(item_id):
    conn = get_db()
    cur = conn.execute("UPDATE items SET status='returned' WHERE id=? AND user_id=?", (item_id, session["uid"]))
    conn.commit(); conn.close()
    return (jsonify(ok=True), 200) if cur.rowcount else (jsonify(error="Not allowed."), 403)

# ---------- admin ----------
@app.get("/api/admin/items")
@login_required(admin=True)
def admin_items():
    return jsonify(rows("SELECT i.*, u.name AS owner FROM items i JOIN users u ON u.id=i.user_id ORDER BY i.created_at DESC"))

@app.delete("/api/admin/items/<int:item_id>")
@login_required(admin=True)
def admin_delete(item_id):
    conn = get_db()
    conn.execute("DELETE FROM claims WHERE item_id=?", (item_id,))
    conn.execute("DELETE FROM items WHERE id=?", (item_id,))
    conn.commit(); conn.close()
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(debug=True)
