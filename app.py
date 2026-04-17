from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "nivaas_secret_default_2024")
os.makedirs(app.instance_path, exist_ok=True)

# For Render or local SQLite
database_url = os.environ.get("DATABASE_URL", "sqlite:///nivaas.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
elif database_url == "sqlite:///nivaas.db":
    database_url = f"sqlite:///{os.path.join(app.instance_path, 'nivaas.db')}"

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
db_initialized = False

# ════════════════════════════════════════
#  MODELS
# ════════════════════════════════════════

class User(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(80), unique=True, nullable=False)
    password_hash= db.Column(db.String(200), nullable=False)
    role         = db.Column(db.String(20), nullable=False)   # Admin | Owner | Student
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, p): self.password_hash = generate_password_hash(p)
    def check_password(self, p): return check_password_hash(self.password_hash, p)


class PG(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(150), nullable=False)
    area        = db.Column(db.String(150))
    address     = db.Column(db.String(300))
    rent        = db.Column(db.String(120))
    rating      = db.Column(db.Integer, default=0)
    meals       = db.Column(db.String(200))
    meal_types  = db.Column(db.String(200))
    beds        = db.Column(db.String(60))
    amenities   = db.Column(db.String(400))
    rooms       = db.Column(db.String(200))
    rules       = db.Column(db.String(400))
    nearby      = db.Column(db.String(400))
    extra       = db.Column(db.String(400))
    gender      = db.Column(db.String(20), default="Both")   # Boys | Girls | Both
    status      = db.Column(db.String(20), default="pending")# pending | approved | rejected
    owner_id    = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)


class Application(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    student_id  = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    pg_id       = db.Column(db.Integer, db.ForeignKey("pg.id"), nullable=False)
    status      = db.Column(db.String(20), default="pending") # pending | approved | rejected
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    student     = db.relationship("User", foreign_keys=[student_id])
    pg          = db.relationship("PG", backref="applications")

# ════════════════════════════════════════
#  SEED  — mirrors the tkinter APPROVED_PG list exactly
# ════════════════════════════════════════

SEED_PGS = [
    {
        "name": "Bliss Homes 3",
        "area": "Ambawadi, Ahmedabad",
        "address": "Patel Colony, Ambawadi, Ahmedabad",
        "rent": "₹15,500 - ₹19,000",
        "rating": 5,
        "meals": "Breakfast, Lunch, Dinner",
        "meal_types": "Punjabi, South Indian, Andhra, North Indian",
        "beds": "350",
        "amenities": "WiFi, Laundry, Cleaning, Gym, Pool, CCTV",
        "rooms": "Multi Sharing, Double Sharing",
        "rules": "No Smoking, No Drinking, No Non-Veg, No Opposite Gender Guests",
        "nearby": None,
        "extra": None,
        "gender": "Both",
    },
    {
        "name": "M Living PG (Kabaria Group)",
        "area": "Ambawadi, Ahmedabad",
        "address": "Rudra Building, M002, near Kalyan Jewellers, Ambawadi Bazar, Ahmedabad",
        "rent": "Contact for pricing",
        "rating": 4,
        "meals": "Not Specified",
        "meal_types": "Not Specified",
        "beds": "Not Specified",
        "amenities": "Free WiFi, Basement Parking, Library, CCTV, 24x7 Security, Support",
        "rooms": "2, 3, 4, 5 Sharing",
        "rules": "Suitable for Students & Working Professionals",
        "nearby": "Parimal Garden (210m), CEPT (2km), HL College (2km), Gujarat University (2km), LD College (1.7km), GLS (850m), IIM (2.6km)",
        "extra": None,
        "gender": "Both",
    },
    {
        "name": "Nupur Paying Guest / Hostels",
        "area": "Motera, Ahmedabad",
        "address": "Motera, Ahmedabad (Near Metro, GTU & Vishwakarma College)",
        "rent": "Contact Owner",
        "rating": 3,
        "meals": "Food available nearby 24x7",
        "meal_types": "Not Included",
        "beds": "9",
        "amenities": "AC Rooms, Power Backup, Clean Rooms",
        "rooms": "Single, Double, Triple, Other",
        "rules": "Only Boys Allowed, Students & Working Professionals",
        "nearby": "Metro Station, GTU University, Vishwakarma Engineering College",
        "extra": "Deposit ₹4000, Notice Period 1 Month, Operating Since 2024",
        "gender": "Boys",
    },
    {
        "name": "Home Style Girls PG",
        "area": "Navrangpura, Ahmedabad",
        "address": "201, Kanz Iconic, Behind Navrangpura Police Station, Near Old High Court Metro Station",
        "rent": "Contact Owner",
        "rating": 4,
        "meals": "Not Specified",
        "meal_types": "Not Specified",
        "beds": "Not Specified",
        "amenities": "AC Rooms, High Security, Full Amenities",
        "rooms": "2, 3, 4 Sharing",
        "rules": "Only for Girls",
        "nearby": "Old High Court Metro Station",
        "extra": "High security PG, Prime location near metro",
        "gender": "Girls",
    },
]


def seed_db():
    if User.query.count() == 0:
        for uname, pwd, role in [
            ("admin",   "admin123",   "Admin"),
            ("owner",   "owner123",   "Owner"),
            ("student", "student123", "Student"),
        ]:
            u = User(username=uname, role=role)
            u.set_password(pwd)
            db.session.add(u)
        db.session.commit()


def init_db():
    global db_initialized
    db.create_all()
    # Seed only when the database is empty, so deploys don't duplicate rows.
    seed_db()
    db_initialized = True


@app.before_request
def ensure_db_ready():
    global db_initialized
    if not db_initialized:
        init_db()

    if PG.query.count() == 0:
        owner = User.query.filter_by(username="owner").first()
        for d in SEED_PGS:
            pg = PG(
                name=d["name"], area=d["area"], address=d["address"],
                rent=d["rent"], rating=d["rating"], meals=d["meals"],
                meal_types=d["meal_types"], beds=d["beds"],
                amenities=d["amenities"], rooms=d["rooms"],
                rules=d["rules"], nearby=d["nearby"], extra=d["extra"],
                gender=d["gender"], status="approved", owner_id=owner.id,
            )
            db.session.add(pg)
        db.session.commit()

# ════════════════════════════════════════
#  AUTH HELPERS
# ════════════════════════════════════════

def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                flash("Please login first.", "warning")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                flash("Access denied.", "danger")
                return redirect(url_for("listings"))
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ════════════════════════════════════════
#  ROUTES
# ════════════════════════════════════════

@app.route("/")
def index():
    return redirect(url_for("listings"))

# ── Auth ──────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = User.query.filter_by(username=request.form["username"].strip()).first()
        if u and u.check_password(request.form["password"].strip()):
            session["user_id"]  = u.id
            session["username"] = u.username
            session["role"]     = u.role
            flash(f"Welcome back, {u.username}!", "success")
            return redirect(url_for("admin_panel" if u.role == "Admin"
                                    else "owner_panel" if u.role == "Owner"
                                    else "listings"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        uname = request.form["username"].strip()
        if User.query.filter_by(username=uname).first():
            flash("Username already taken.", "danger")
        else:
            u = User(username=uname, role=request.form.get("role", "Student"))
            u.set_password(request.form["password"].strip())
            db.session.add(u); db.session.commit()
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

# ── Student: Listings ─────────────────

@app.route("/listings")
def listings():
    search = request.args.get("search", "").strip()
    gender = request.args.get("gender", "").strip()
    area   = request.args.get("area",   "").strip()

    q = PG.query.filter_by(status="approved")
    if search:
        q = q.filter(db.or_(
            PG.name.ilike(f"%{search}%"),
            PG.area.ilike(f"%{search}%"),
            PG.address.ilike(f"%{search}%"),
            PG.amenities.ilike(f"%{search}%"),
        ))
    if gender:
        q = q.filter(db.or_(PG.gender == gender, PG.gender == "Both"))
    if area:
        q = q.filter(PG.area.ilike(f"%{area}%"))

    pgs   = q.all()
    areas = [r[0] for r in db.session.query(PG.area)
                                     .filter_by(status="approved")
                                     .distinct().all() if r[0]]
    return render_template("listings.html", pgs=pgs,
                           search=search, gender=gender, area=area, areas=areas)


@app.route("/pg/<int:pg_id>")
def pg_detail(pg_id):
    pg = PG.query.get_or_404(pg_id)
    if pg.status != "approved" and session.get("role") != "Admin":
        flash("This listing is not publicly available.", "warning")
        return redirect(url_for("listings"))
    return render_template("pg_detail.html", pg=pg)


# ── Student: Applications ─────────────

@app.route("/apply/<int:pg_id>", methods=["POST"])
@login_required(role="Student")
def apply_pg(pg_id):
    pg = PG.query.get_or_404(pg_id)
    # Check if already applied
    existing = Application.query.filter_by(student_id=session["user_id"], pg_id=pg_id).first()
    if existing:
        flash(f"You have already applied for '{pg.name}'. Status: {existing.status.title()}", "info")
    else:
        app_new = Application(student_id=session["user_id"], pg_id=pg_id)
        db.session.add(app_new); db.session.commit()
        flash(f"Application sent for '{pg.name}'! Check status in 'My Applications'.", "success")
    return redirect(url_for("pg_detail", pg_id=pg_id))


@app.route("/my-applications")
@login_required(role="Student")
def my_applications():
    apps = Application.query.filter_by(student_id=session["user_id"]).order_by(Application.created_at.desc()).all()
    return render_template("my_applications.html", apps=apps)

# ── Owner ──────────────────────────────

@app.route("/owner")
@login_required(role="Owner")
def owner_panel():
    pgs = PG.query.filter_by(owner_id=session["user_id"]).all()
    return render_template("owner_panel.html", pgs=pgs)


@app.route("/owner/submit", methods=["GET", "POST"])
@login_required(role="Owner")
def submit_pg():
    if request.method == "POST":
        pg = PG(
            name       = request.form.get("name"),
            area       = request.form.get("area"),
            address    = request.form.get("address"),
            rent       = request.form.get("rent"),
            meals      = request.form.get("meals"),
            meal_types = request.form.get("meal_types"),
            beds       = request.form.get("beds"),
            amenities  = request.form.get("amenities"),
            rooms      = request.form.get("rooms"),
            rules      = request.form.get("rules"),
            nearby     = request.form.get("nearby"),
            extra      = request.form.get("extra"),
            gender     = request.form.get("gender", "Both"),
            status     = "pending",
            owner_id   = session["user_id"],
        )
        db.session.add(pg); db.session.commit()
        flash("PG submitted! Waiting for admin approval.", "success")
        return redirect(url_for("owner_panel"))
    return render_template("submit_pg.html", pg=None, edit=False)


@app.route("/owner/edit/<int:pg_id>", methods=["GET", "POST"])
@login_required(role="Owner")
def edit_pg(pg_id):
    pg = PG.query.get_or_404(pg_id)
    if pg.owner_id != session["user_id"]:
        flash("Access denied.", "danger")
        return redirect(url_for("owner_panel"))
    if request.method == "POST":
        pg.name       = request.form.get("name")
        pg.area       = request.form.get("area")
        pg.address    = request.form.get("address")
        pg.rent       = request.form.get("rent")
        pg.meals      = request.form.get("meals")
        pg.meal_types = request.form.get("meal_types")
        pg.beds       = request.form.get("beds")
        pg.amenities  = request.form.get("amenities")
        pg.rooms      = request.form.get("rooms")
        pg.rules      = request.form.get("rules")
        pg.nearby     = request.form.get("nearby")
        pg.extra      = request.form.get("extra")
        pg.gender     = request.form.get("gender", "Both")
        pg.status     = "pending"
        db.session.commit()
        flash("PG updated and re-submitted for approval.", "success")
        return redirect(url_for("owner_panel"))
    return render_template("submit_pg.html", pg=pg, edit=True)


@app.route("/owner/applications")
@login_required(role="Owner")
def view_pg_applications():
    # Only show applications for PGs that this owner owns
    apps = Application.query.join(PG).filter(PG.owner_id == session["user_id"]).order_by(Application.created_at.desc()).all()
    return render_template("owner_applications.html", apps=apps)


@app.route("/owner/application/status/<int:app_id>/<string:status>")
@login_required(role="Owner")
def update_application_status(app_id, status):
    if status not in ["approved", "rejected", "pending"]:
        flash("Invalid status.", "danger")
        return redirect(url_for("view_pg_applications"))

    app_req = Application.query.get_or_404(app_id)
    # Verify owner owns the PG
    if app_req.pg.owner_id != session["user_id"]:
        flash("Access denied.", "danger")
        return redirect(url_for("view_pg_applications"))

    app_req.status = status
    db.session.commit()
    flash(f"Application for '{app_req.pg.name}' has been {status}!", "success")
    return redirect(url_for("view_pg_applications"))

# ── Admin ──────────────────────────────

@app.route("/admin")
@login_required(role="Admin")
def admin_panel():
    return render_template("admin_panel.html",
        pending  = PG.query.filter_by(status="pending").all(),
        approved = PG.query.filter_by(status="approved").all(),
        rejected = PG.query.filter_by(status="rejected").all(),
        users    = User.query.all(),
    )


@app.route("/admin/approve/<int:pg_id>")
@login_required(role="Admin")
def approve_pg(pg_id):
    pg = PG.query.get_or_404(pg_id)
    pg.status = "approved"; db.session.commit()
    flash(f"✅ '{pg.name}' approved!", "success")
    return redirect(url_for("admin_panel"))


@app.route("/admin/reject/<int:pg_id>")
@login_required(role="Admin")
def reject_pg(pg_id):
    pg = PG.query.get_or_404(pg_id)
    pg.status = "rejected"; db.session.commit()
    flash(f"❌ '{pg.name}' rejected.", "warning")
    return redirect(url_for("admin_panel"))


@app.route("/admin/delete/<int:pg_id>")
@login_required(role="Admin")
def delete_pg(pg_id):
    pg = PG.query.get_or_404(pg_id)
    db.session.delete(pg); db.session.commit()
    flash("PG listing deleted.", "info")
    return redirect(url_for("admin_panel"))


# ════════════════════════════════════════
if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
else:
    # Gunicorn/Railway imports app:app, so initialize the schema on import
    # after all models are declared.
    with app.app_context():
        init_db()
