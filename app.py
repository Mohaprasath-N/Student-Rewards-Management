import os
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db
from eligibility import (
    check_eligibility, days_until, get_deadline_badge, can_still_make_it
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "student-rewards-hackathon-secret-2026")

# Initialize DB on startup
init_db()


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "admin":
            flash("Administrator access required.", "danger")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def get_current_user():
    if "user_id" not in session:
        return None
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()
    conn.close()
    return user


def get_unread_notif_count(user_id):
    conn = get_db()
    cnt = conn.execute(
        "SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0",
        (user_id,),
    ).fetchone()[0]
    conn.close()
    return cnt


@app.context_processor
def inject_globals():
    user = get_current_user()
    unread_count = get_unread_notif_count(user["id"]) if user else 0
    return dict(current_user=user, unread_count=unread_count)


def get_scholarship_doc_status(conn, user_id, scholarship):
    req_docs = [d.strip() for d in scholarship["required_documents"].split(",") if d.strip()]
    rows = conn.execute(
        "SELECT doc_name, is_available FROM user_documents WHERE user_id = ? AND scholarship_id = ?",
        (user_id, scholarship["id"]),
    ).fetchall()
    avail_map = {r["doc_name"]: bool(r["is_available"]) for r in rows}
    available = [d for d in req_docs if avail_map.get(d, False)]
    missing = [d for d in req_docs if not avail_map.get(d, False)]
    pct = int((len(available) / len(req_docs)) * 100) if req_docs else 100
    return {
        "required": req_docs,
        "avail_map": avail_map,
        "available": available,
        "missing": missing,
        "pct": pct,
    }


# ---------------- LANDING & AUTH ----------------

@app.route("/")
def index():
    conn = get_db()
    total_scholarships = conn.execute("SELECT COUNT(*) FROM scholarships").fetchone()[0]
    categories_count = conn.execute("SELECT COUNT(DISTINCT category) FROM scholarships").fetchone()[0]
    conn.close()
    return render_template(
        "index.html",
        total_scholarships=total_scholarships,
        categories_count=categories_count,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE LOWER(email) = ?", (email,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["user_name"] = user["full_name"]
            flash(f"Welcome back, {user['full_name']}!", "success")
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        state = request.form.get("state", "").strip()
        district = request.form.get("district", "").strip()
        college_name = request.form.get("college_name", "").strip()
        course_degree = request.form.get("course_degree", "").strip()
        year_of_study = request.form.get("year_of_study", "").strip()
        family_income = request.form.get("family_income", "").strip()
        academic_percentage = request.form.get("academic_percentage", "").strip()
        category = request.form.get("category", "").strip()
        sports_achievements = request.form.get("sports_achievements", "").strip()

        if not full_name or not email or not password:
            flash("Full name, email, and password are required.", "danger")
            return render_template("register.html")

        conn = get_db()
        existing = conn.execute("SELECT id FROM users WHERE LOWER(email) = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("An account with this email already exists.", "danger")
            return render_template("register.html")

        now_str = datetime.now().strftime("%Y-%m-%d")
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO users (full_name, email, password_hash, role, state, district, college_name,
            course_degree, year_of_study, family_income, academic_percentage, category, sports_achievements, created_at)
            VALUES (?, ?, ?, 'student', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                full_name,
                email,
                generate_password_hash(password),
                state,
                district,
                college_name,
                course_degree,
                year_of_study,
                int(family_income) if family_income else None,
                float(academic_percentage) if academic_percentage else None,
                category,
                sports_achievements,
                now_str,
            ),
        )
        new_id = cur.lastrowid
        conn.commit()
        conn.close()

        session["user_id"] = new_id
        session["role"] = "student"
        session["user_name"] = full_name
        flash("Registration successful! Welcome to your personalized dashboard.", "success")
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------- STUDENT DASHBOARD ----------------

@app.route("/dashboard")
@login_required
def dashboard():
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    user = get_current_user()
    conn = get_db()
    all_scholarships = conn.execute("SELECT * FROM scholarships ORDER BY deadline ASC").fetchall()
    saved_rows = conn.execute(
        "SELECT scholarship_id FROM saved_scholarships WHERE user_id = ?", (user["id"],)
    ).fetchall()
    saved_ids = {r["scholarship_id"] for r in saved_rows}

    apps_count = conn.execute(
        "SELECT COUNT(*) FROM applications WHERE user_id = ?", (user["id"],)
    ).fetchone()[0]

    eligible_count = 0
    matching_count = 0
    urgent_deadlines = []
    incomplete_prep = []
    total_missing_docs = 0
    total_pct_sum = 0

    for sch in all_scholarships:
        doc_info = get_scholarship_doc_status(conn, user["id"], sch)
        elig = check_eligibility(user, sch, doc_info["missing"])
        if elig["status"] in ("eligible", "potential"):
            matching_count += 1
        if elig["status"] == "eligible":
            eligible_count += 1

        days_left = days_until(sch["deadline"])
        badge = get_deadline_badge(days_left)

        if sch["id"] in saved_ids:
            total_missing_docs += len(doc_info["missing"])
            total_pct_sum += doc_info["pct"]
            if doc_info["missing"]:
                incomplete_prep.append({
                    "scholarship": sch,
                    "doc_info": doc_info,
                    "days_left": days_left,
                    "badge": badge,
                })

        if days_left >= 0 and days_left <= 14:
            urgent_deadlines.append({
                "scholarship": sch,
                "days_left": days_left,
                "badge": badge,
                "is_saved": sch["id"] in saved_ids,
            })

    avg_prep_pct = int(total_pct_sum / len(saved_ids)) if saved_ids else 0
    recent_notifs = conn.execute(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 4",
        (user["id"],),
    ).fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        matching_count=matching_count,
        eligible_count=eligible_count,
        saved_count=len(saved_ids),
        apps_count=apps_count,
        total_missing_docs=total_missing_docs,
        upcoming_count=len(urgent_deadlines),
        urgent_deadlines=urgent_deadlines[:5],
        incomplete_prep=incomplete_prep,
        avg_prep_pct=avg_prep_pct,
        recent_notifs=recent_notifs,
    )


# ---------------- EXPLORE SCHOLARSHIPS ----------------

@app.route("/scholarships")
def scholarships():
    user = get_current_user()
    q = request.args.get("q", "").strip().lower()
    state_f = request.args.get("state", "").strip()
    level_f = request.args.get("level", "").strip()
    cat_f = request.args.get("category", "").strip()
    income_f = request.args.get("income", "").strip()
    deadline_f = request.args.get("deadline", "").strip()
    elig_f = request.args.get("eligibility", "").strip()
    sort_by = request.args.get("sort", "deadline").strip()

    conn = get_db()
    rows = conn.execute("SELECT * FROM scholarships").fetchall()
    saved_ids = set()
    if user:
        saved_rows = conn.execute(
            "SELECT scholarship_id FROM saved_scholarships WHERE user_id = ?", (user["id"],)
        ).fetchall()
        saved_ids = {r["scholarship_id"] for r in saved_rows}

    items = []
    for sch in rows:
        if q and q not in sch["name"].lower() and q not in sch["organization"].lower():
            continue
        if state_f and sch["state_eligibility"].lower() != "all india" and state_f.lower() != sch["state_eligibility"].lower():
            continue
        if level_f and level_f.lower() != sch["education_level"].lower():
            continue
        if cat_f and cat_f.lower() != sch["category"].lower():
            continue
        if income_f:
            max_inc = int(income_f)
            if sch["income_limit"] > 0 and sch["income_limit"] < max_inc:
                pass
            elif sch["income_limit"] > max_inc:
                continue

        days_left = days_until(sch["deadline"])
        if deadline_f == "7" and (days_left < 0 or days_left > 7):
            continue
        elif deadline_f == "14" and (days_left < 0 or days_left > 14):
            continue
        elif deadline_f == "30" and (days_left < 0 or days_left > 30):
            continue

        elig = None
        if user and user["role"] == "student":
            doc_info = get_scholarship_doc_status(conn, user["id"], sch)
            elig = check_eligibility(user, sch, doc_info["missing"])
            if elig_f and elig["status"] != elig_f:
                continue

        items.append({
            "sch": sch,
            "days_left": days_left,
            "badge": get_deadline_badge(days_left),
            "is_saved": sch["id"] in saved_ids,
            "elig": elig,
        })

    if sort_by == "amount":
        items.sort(key=lambda x: x["sch"]["amount"], reverse=True)
    elif sort_by == "recent":
        items.sort(key=lambda x: x["sch"]["id"], reverse=True)
    else:
        items.sort(key=lambda x: x["days_left"])

    categories = [r[0] for r in conn.execute("SELECT DISTINCT category FROM scholarships").fetchall()]
    states = [r[0] for r in conn.execute("SELECT DISTINCT state_eligibility FROM scholarships").fetchall()]
    conn.close()

    return render_template(
        "scholarships.html",
        items=items,
        categories=categories,
        states=states,
        filters={
            "q": q, "state": state_f, "level": level_f, "category": cat_f,
            "income": income_f, "deadline": deadline_f, "eligibility": elig_f, "sort": sort_by
        },
    )


@app.route("/scholarships/<int:sch_id>")
def scholarship_detail(sch_id):
    conn = get_db()
    sch = conn.execute("SELECT * FROM scholarships WHERE id = ?", (sch_id,)).fetchone()
    if not sch:
        conn.close()
        flash("Scholarship not found.", "danger")
        return redirect(url_for("scholarships"))

    user = get_current_user()
    days_left = days_until(sch["deadline"])
    badge = get_deadline_badge(days_left)
    is_saved = False
    doc_info = None
    elig = None
    missing_guides = []
    make_it = None
    history = conn.execute(
        "SELECT * FROM deadline_history WHERE scholarship_id = ? ORDER BY id DESC", (sch_id,)
    ).fetchall()

    guides_rows = conn.execute("SELECT * FROM document_guides").fetchall()
    guides_map = {g["doc_name"]: g for g in guides_rows}

    if user and user["role"] == "student":
        saved = conn.execute(
            "SELECT id FROM saved_scholarships WHERE user_id = ? AND scholarship_id = ?",
            (user["id"], sch_id),
        ).fetchone()
        is_saved = bool(saved)
        doc_info = get_scholarship_doc_status(conn, user["id"], sch)
        elig = check_eligibility(user, sch, doc_info["missing"])

        missing_with_days = []
        for m_doc in doc_info["missing"]:
            g = guides_map.get(m_doc)
            if g:
                missing_guides.append(g)
                missing_with_days.append((m_doc, g["estimated_days"]))
            else:
                missing_with_days.append((m_doc, 10))
        if missing_with_days:
            make_it = can_still_make_it(sch["deadline"], missing_with_days)

    conn.close()
    return render_template(
        "scholarship_detail.html",
        sch=sch,
        days_left=days_left,
        badge=badge,
        is_saved=is_saved,
        doc_info=doc_info,
        elig=elig,
        missing_guides=missing_guides,
        make_it=make_it,
        history=history,
    )


# ---------------- SAVE SCHOLARSHIP (CART) ----------------

@app.route("/api/save/<int:sch_id>", methods=["POST"])
@login_required
def toggle_save_scholarship(sch_id):
    user = get_current_user()
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM saved_scholarships WHERE user_id = ? AND scholarship_id = ?",
        (user["id"], sch_id),
    ).fetchone()
    if existing:
        conn.execute("DELETE FROM saved_scholarships WHERE id = ?", (existing["id"],))
        conn.commit()
        conn.close()
        return jsonify({"saved": False, "message": "Removed from Saved Scholarships."})
    else:
        now_str = datetime.now().strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO saved_scholarships (user_id, scholarship_id, saved_at) VALUES (?, ?, ?)",
            (user["id"], sch_id, now_str),
        )
        conn.commit()
        conn.close()
        return jsonify({"saved": True, "message": "Saved to My Saved Scholarships!"})


@app.route("/saved")
@login_required
def saved_scholarships():
    user = get_current_user()
    conn = get_db()
    rows = conn.execute(
        """SELECT s.*, ss.saved_at FROM scholarships s
        JOIN saved_scholarships ss ON s.id = ss.scholarship_id
        WHERE ss.user_id = ? ORDER BY s.deadline ASC""",
        (user["id"],),
    ).fetchall()

    items = []
    for sch in rows:
        doc_info = get_scholarship_doc_status(conn, user["id"], sch)
        elig = check_eligibility(user, sch, doc_info["missing"])
        days_left = days_until(sch["deadline"])
        badge = get_deadline_badge(days_left)
        latest_change = conn.execute(
            "SELECT * FROM deadline_history WHERE scholarship_id = ? ORDER BY id DESC LIMIT 1",
            (sch["id"],),
        ).fetchone()
        items.append({
            "sch": sch,
            "doc_info": doc_info,
            "elig": elig,
            "days_left": days_left,
            "badge": badge,
            "latest_change": latest_change,
        })
    conn.close()
    return render_template("saved.html", items=items)


# ---------------- DOCUMENT CHECKLIST & ASSISTANCE ----------------

@app.route("/api/checklist/toggle", methods=["POST"])
@login_required
def toggle_document():
    data = request.get_json()
    sch_id = data.get("scholarship_id")
    doc_name = data.get("doc_name")
    is_available = 1 if data.get("is_available") else 0
    user = get_current_user()
    now_str = datetime.now().strftime("%Y-%m-%d")

    conn = get_db()
    conn.execute(
        """INSERT INTO user_documents (user_id, scholarship_id, doc_name, is_available, updated_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id, scholarship_id, doc_name)
        DO UPDATE SET is_available = excluded.is_available, updated_at = excluded.updated_at""",
        (user["id"], sch_id, doc_name, is_available, now_str),
    )
    conn.commit()
    sch = conn.execute("SELECT * FROM scholarships WHERE id = ?", (sch_id,)).fetchone()
    doc_info = get_scholarship_doc_status(conn, user["id"], sch)
    conn.close()
    return jsonify({
        "ok": True,
        "pct": doc_info["pct"],
        "available_count": len(doc_info["available"]),
        "missing_count": len(doc_info["missing"]),
    })


@app.route("/checklist")
@login_required
def checklist():
    user = get_current_user()
    conn = get_db()
    saved = conn.execute(
        """SELECT s.* FROM scholarships s
        JOIN saved_scholarships ss ON s.id = ss.scholarship_id
        WHERE ss.user_id = ? ORDER BY s.deadline ASC""",
        (user["id"],),
    ).fetchall()
    guides = conn.execute("SELECT * FROM document_guides").fetchall()
    guides_map = {g["doc_name"]: g for g in guides}

    items = []
    for sch in saved:
        doc_info = get_scholarship_doc_status(conn, user["id"], sch)
        missing_with_days = [
            (d, guides_map[d]["estimated_days"] if d in guides_map else 10)
            for d in doc_info["missing"]
        ]
        make_it = can_still_make_it(sch["deadline"], missing_with_days) if missing_with_days else None
        items.append({
            "sch": sch,
            "doc_info": doc_info,
            "make_it": make_it,
        })
    conn.close()
    return render_template("checklist.html", items=items, guides=guides)


# ---------------- ELIGIBILITY CHECKER ----------------

@app.route("/eligibility")
@login_required
def eligibility_page():
    user = get_current_user()
    conn = get_db()
    all_sch = conn.execute("SELECT * FROM scholarships ORDER BY deadline ASC").fetchall()
    results = []
    for sch in all_sch:
        doc_info = get_scholarship_doc_status(conn, user["id"], sch)
        elig = check_eligibility(user, sch, doc_info["missing"])
        results.append({"sch": sch, "elig": elig, "doc_info": doc_info})
    conn.close()
    return render_template("eligibility.html", results=results)


# ---------------- APPLICATION TRACKER ----------------

@app.route("/tracker", methods=["GET", "POST"])
@login_required
def tracker():
    user = get_current_user()
    conn = get_db()
    if request.method == "POST":
        sch_id = request.form.get("scholarship_id")
        now_str = datetime.now().strftime("%Y-%m-%d")
        conn.execute(
            """INSERT INTO applications (user_id, scholarship_id, student_status, student_date,
            student_remarks, college_status, district_status, updated_at)
            VALUES (?, ?, 'Submitted', ?, 'Application submitted by student', 'Pending', 'Not Started', ?)
            ON CONFLICT(user_id, scholarship_id) DO NOTHING""",
            (user["id"], sch_id, now_str, now_str),
        )
        conn.commit()
        flash("Application added to Verification Tracker!", "success")
        return redirect(url_for("tracker"))

    apps = conn.execute(
        """SELECT a.*, s.name as scholarship_name, s.organization, s.deadline
        FROM applications a
        JOIN scholarships s ON a.scholarship_id = s.id
        WHERE a.user_id = ? ORDER BY a.updated_at DESC""",
        (user["id"],),
    ).fetchall()
    all_sch = conn.execute("SELECT id, name FROM scholarships").fetchall()
    conn.close()
    return render_template("tracker.html", apps=apps, all_sch=all_sch)


# ---------------- NOTIFICATIONS ----------------

@app.route("/notifications")
@login_required
def notifications():
    user = get_current_user()
    conn = get_db()
    notifs = conn.execute(
        "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC", (user["id"],)
    ).fetchall()
    conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user["id"],))
    conn.commit()
    conn.close()
    return render_template("notifications.html", notifs=notifs)


# ---------------- PROFILE ----------------

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = get_current_user()
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        state = request.form.get("state", "").strip()
        district = request.form.get("district", "").strip()
        college_name = request.form.get("college_name", "").strip()
        course_degree = request.form.get("course_degree", "").strip()
        year_of_study = request.form.get("year_of_study", "").strip()
        family_income = request.form.get("family_income", "").strip()
        academic_percentage = request.form.get("academic_percentage", "").strip()
        category = request.form.get("category", "").strip()
        sports_achievements = request.form.get("sports_achievements", "").strip()

        conn = get_db()
        conn.execute(
            """UPDATE users SET full_name=?, state=?, district=?, college_name=?, course_degree=?,
            year_of_study=?, family_income=?, academic_percentage=?, category=?, sports_achievements=?
            WHERE id=?""",
            (
                full_name, state, district, college_name, course_degree, year_of_study,
                int(family_income) if family_income else None,
                float(academic_percentage) if academic_percentage else None,
                category, sports_achievements, user["id"]
            ),
        )
        conn.commit()
        conn.close()
        session["user_name"] = full_name
        flash("Profile updated! Eligibility calculations have been refreshed.", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html")


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = get_db()
    scholarships_list = conn.execute("SELECT * FROM scholarships ORDER BY id DESC").fetchall()
    doc_guides = conn.execute("SELECT * FROM document_guides").fetchall()
    history = conn.execute(
        """SELECT dh.*, s.name as scholarship_name FROM deadline_history dh
        JOIN scholarships s ON dh.scholarship_id = s.id ORDER BY dh.id DESC LIMIT 10"""
    ).fetchall()
    apps = conn.execute(
        """SELECT a.*, u.full_name as student_name, s.name as scholarship_name
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN scholarships s ON a.scholarship_id = s.id
        ORDER BY a.updated_at DESC"""
    ).fetchall()
    conn.close()
    return render_template(
        "admin.html",
        scholarships=scholarships_list,
        doc_guides=doc_guides,
        history=history,
        apps=apps,
    )


@app.route("/admin/scholarship/add", methods=["POST"])
@admin_required
def admin_add_scholarship():
    now_str = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    conn.execute(
        """INSERT INTO scholarships (name, organization, category, amount, amount_display, state_eligibility,
        education_level, course_eligibility, min_percentage, income_limit, category_eligibility, sports_required,
        eligibility_summary, required_documents, opening_date, deadline, college_verification_deadline,
        official_website, application_instructions, youtube_embed_url, last_verified_date, is_demo, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)""",
        (
            request.form.get("name"),
            request.form.get("organization"),
            request.form.get("category"),
            int(request.form.get("amount") or 0),
            request.form.get("amount_display"),
            request.form.get("state_eligibility") or "All India",
            request.form.get("education_level") or "Undergraduate",
            request.form.get("course_eligibility") or "All",
            float(request.form.get("min_percentage") or 0),
            int(request.form.get("income_limit") or 0),
            request.form.get("category_eligibility") or "All",
            1 if request.form.get("sports_required") else 0,
            request.form.get("eligibility_summary"),
            request.form.get("required_documents"),
            request.form.get("opening_date") or now_str,
            request.form.get("deadline"),
            request.form.get("college_verification_deadline") or "",
            request.form.get("official_website"),
            request.form.get("application_instructions"),
            request.form.get("youtube_embed_url") or "",
            now_str,
            now_str,
        ),
    )
    conn.commit()
    conn.close()
    flash("New scholarship added successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/scholarship/deadline/<int:sch_id>", methods=["POST"])
@admin_required
def admin_update_deadline(sch_id):
    new_deadline = request.form.get("new_deadline")
    conn = get_db()
    sch = conn.execute("SELECT * FROM scholarships WHERE id = ?", (sch_id,)).fetchone()
    if sch and new_deadline:
        old_deadline = sch["deadline"]
        old_dt = datetime.strptime(old_deadline, "%Y-%m-%d").date()
        new_dt = datetime.strptime(new_deadline, "%Y-%m-%d").date()
        extra_days = (new_dt - old_dt).days
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        conn.execute(
            "UPDATE scholarships SET deadline = ?, last_verified_date = ? WHERE id = ?",
            (new_deadline, datetime.now().strftime("%Y-%m-%d"), sch_id),
        )
        conn.execute(
            """INSERT INTO deadline_history (scholarship_id, old_deadline, new_deadline, extra_days, changed_by, changed_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (sch_id, old_deadline, new_deadline, extra_days, session.get("user_name", "Admin"), now_str),
        )

        # Notify all students who saved this scholarship
        saved_users = conn.execute(
            "SELECT user_id FROM saved_scholarships WHERE scholarship_id = ?", (sch_id,)
        ).fetchall()
        for su in saved_users:
            conn.execute(
                """INSERT INTO notifications (user_id, title, message, notif_type, is_read, related_scholarship_id, created_at)
                VALUES (?, ?, ?, 'warning', 0, ?, ?)""",
                (
                    su["user_id"],
                    "Application deadline updated!",
                    f"{sch['name']}: Old Deadline {old_deadline} → New Deadline {new_deadline} ({extra_days:+d} days). Check your updated preparation status.",
                    sch_id,
                    now_str,
                ),
            )
        conn.commit()
        flash(f"Deadline updated for {sch['name']} and {len(saved_users)} saved student(s) notified!", "success")
    conn.close()
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/scholarship/delete/<int:sch_id>", methods=["POST"])
@admin_required
def admin_delete_scholarship(sch_id):
    conn = get_db()
    conn.execute("DELETE FROM scholarships WHERE id = ?", (sch_id,))
    conn.commit()
    conn.close()
    flash("Scholarship deleted.", "info")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/document/update/<int:doc_id>", methods=["POST"])
@admin_required
def admin_update_doc_days(doc_id):
    est_days = int(request.form.get("estimated_days") or 15)
    conn = get_db()
    conn.execute("UPDATE document_guides SET estimated_days = ? WHERE id = ?", (est_days, doc_id))
    conn.commit()
    conn.close()
    flash("Document estimated processing time updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/application/update/<int:app_id>", methods=["POST"])
@admin_required
def admin_update_application(app_id):
    college_status = request.form.get("college_status")
    college_remarks = request.form.get("college_remarks", "")
    district_status = request.form.get("district_status")
    district_remarks = request.form.get("district_remarks", "")
    now_str = datetime.now().strftime("%Y-%m-%d")

    conn = get_db()
    conn.execute(
        """UPDATE applications SET college_status=?, college_date=?, college_remarks=?,
        district_status=?, district_date=?, district_remarks=?, updated_at=? WHERE id=?""",
        (college_status, now_str, college_remarks, district_status, now_str, district_remarks, now_str, app_id),
    )
    app_row = conn.execute("SELECT user_id, scholarship_id FROM applications WHERE id = ?", (app_id,)).fetchone()
    if app_row:
        conn.execute(
            """INSERT INTO notifications (user_id, title, message, notif_type, is_read, related_scholarship_id, created_at)
            VALUES (?, 'Verification Status Updated', ?, 'info', 0, ?, ?)""",
            (
                app_row["user_id"],
                f"College: {college_status} | District: {district_status}.",
                app_row["scholarship_id"],
                now_str,
            ),
        )
    conn.commit()
    conn.close()
    flash("Application verification status updated and student notified.", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
