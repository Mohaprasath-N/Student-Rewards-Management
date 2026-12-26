import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

if os.environ.get("VERCEL"):
    DB_PATH="/tmp/student_rewards.db"
else:
    DB_PATH= os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_rewards.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        state TEXT DEFAULT '',
        district TEXT DEFAULT '',
        college_name TEXT DEFAULT '',
        course_degree TEXT DEFAULT '',
        year_of_study TEXT DEFAULT '',
        family_income INTEGER,
        academic_percentage REAL,
        category TEXT DEFAULT '',
        sports_achievements TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS scholarships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        organization TEXT NOT NULL,
        category TEXT NOT NULL,
        amount INTEGER NOT NULL,
        amount_display TEXT NOT NULL,
        state_eligibility TEXT DEFAULT 'All India',
        education_level TEXT DEFAULT 'Undergraduate',
        course_eligibility TEXT DEFAULT 'All',
        min_percentage REAL DEFAULT 0,
        income_limit INTEGER DEFAULT 0,
        category_eligibility TEXT DEFAULT 'All',
        sports_required INTEGER DEFAULT 0,
        eligibility_summary TEXT NOT NULL,
        required_documents TEXT NOT NULL,
        opening_date TEXT NOT NULL,
        deadline TEXT NOT NULL,
        college_verification_deadline TEXT DEFAULT '',
        official_website TEXT NOT NULL,
        application_instructions TEXT NOT NULL,
        youtube_embed_url TEXT DEFAULT '',
        last_verified_date TEXT NOT NULL,
        is_demo INTEGER DEFAULT 1,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS document_guides (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_name TEXT UNIQUE NOT NULL,
        why_required TEXT NOT NULL,
        where_to_apply TEXT NOT NULL,
        official_website TEXT NOT NULL,
        procedure_steps TEXT NOT NULL,
        youtube_url TEXT DEFAULT '',
        estimated_days INTEGER NOT NULL DEFAULT 15
    );

    CREATE TABLE IF NOT EXISTS saved_scholarships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        saved_at TEXT NOT NULL,
        UNIQUE(user_id, scholarship_id),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS user_documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        doc_name TEXT NOT NULL,
        is_available INTEGER NOT NULL DEFAULT 0,
        updated_at TEXT NOT NULL,
        UNIQUE(user_id, scholarship_id, doc_name),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        student_status TEXT NOT NULL DEFAULT 'Submitted',
        student_date TEXT DEFAULT '',
        student_remarks TEXT DEFAULT '',
        college_status TEXT NOT NULL DEFAULT 'Pending',
        college_date TEXT DEFAULT '',
        college_remarks TEXT DEFAULT '',
        district_status TEXT NOT NULL DEFAULT 'Not Started',
        district_date TEXT DEFAULT '',
        district_remarks TEXT DEFAULT '',
        updated_at TEXT NOT NULL,
        UNIQUE(user_id, scholarship_id),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS deadline_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scholarship_id INTEGER NOT NULL,
        old_deadline TEXT NOT NULL,
        new_deadline TEXT NOT NULL,
        extra_days INTEGER NOT NULL,
        changed_by TEXT NOT NULL,
        changed_at TEXT NOT NULL,
        FOREIGN KEY(scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        notif_type TEXT NOT NULL DEFAULT 'info',
        is_read INTEGER NOT NULL DEFAULT 0,
        related_scholarship_id INTEGER,
        created_at TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    seed_data(conn)
    conn.close()


def seed_data(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] > 0:
        return

    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")

    # 1. Seed Users (Admin + 3 Hackathon Demo Students: Anu, Karthik, Meena)
    users = [
        (
            "Admin Coordinator",
            "admin@studentrewards.edu",
            generate_password_hash("admin123"),
            "admin",
            "Tamil Nadu",
            "Chennai",
            "Student Rewards Portal",
            "Administration",
            "Staff",
            0,
            100.0,
            "General",
            "",
            today_str,
        ),
        # Student 1 - Anu: Eligible, all required documents available -> Ready to Apply
        (
            "Anu Priya",
            "anu@student.edu",
            generate_password_hash("student123"),
            "student",
            "Tamil Nadu",
            "Coimbatore",
            "PSG College of Technology",
            "B.E. Computer Science",
            "2nd Year",
            180000,
            88.5,
            "BC",
            "District Level Badminton Runner-up",
            today_str,
        ),
        # Student 2 - Karthik: Eligible, Income Certificate missing, processing time > remaining days -> Urgent Document Warning
        (
            "Karthik Rajan",
            "karthik@student.edu",
            generate_password_hash("student123"),
            "student",
            "Tamil Nadu",
            "Madurai",
            "Thiagarajar College of Engineering",
            "B.Tech Information Technology",
            "3rd Year",
            150000,
            82.0,
            "MBC",
            "",
            today_str,
        ),
        # Student 3 - Meena: Family income exceeds scholarship limit -> Not Eligible with exact reason
        (
            "Meena Kumari",
            "meena@student.edu",
            generate_password_hash("student123"),
            "student",
            "Karnataka",
            "Bengaluru",
            "RV College of Engineering",
            "B.E. Electronics",
            "1st Year",
            450000,
            91.0,
            "General",
            "",
            today_str,
        ),
    ]
    cur.executemany(
        """INSERT INTO users (full_name, email, password_hash, role, state, district, college_name,
        course_degree, year_of_study, family_income, academic_percentage, category, sports_achievements, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        users,
    )

    # 2. Seed Document Guides (Official Government Sources)
    doc_guides = [
        (
            "Income Certificate",
            "Verifies your family's annual income to determine eligibility for need-based and government scholarships.",
            "State e-District Portal / Taluk Office / Revenue Department",
            "https://services.india.gov.in/",
            "1. Visit your state e-District portal or nearest Common Service Centre (CSC).\n2. Fill out the Income Certificate application form.\n3. Upload Aadhaar Card, Ration Card/Address Proof, and Salary/Income declaration.\n4. Submit and track application via Village Administrative Officer (VAO) / Tahsildar verification.",
            "",
            15,
        ),
        (
            "Community Certificate",
            "Certifies your social category (SC/ST/OBC/BC/MBC) for category-specific reservations and scholarships.",
            "State Revenue Department / e-District Portal",
            "https://services.india.gov.in/",
            "1. Apply online through your state e-District portal or CSC.\n2. Attach parent's community certificate, birth certificate, and address proof.\n3. Undergo local revenue officer verification.\n4. Download digitally signed certificate once approved.",
            "",
            14,
        ),
        (
            "Aadhaar Card",
            "Serves as primary identity and biometric verification for Direct Benefit Transfer (DBT) of scholarship funds.",
            "UIDAI / Aadhaar Seva Kendra",
            "https://uidai.gov.in/",
            "1. Visit nearest Aadhaar Seva Kendra for enrollment or demographic update.\n2. Carry valid Proof of Identity and Proof of Address.\n3. Ensure your mobile number is linked for OTP-based e-KYC.",
            "",
            10,
        ),
        (
            "Bank Passbook",
            "Required to verify your active bank account seeded with Aadhaar for Direct Benefit Transfer (DBT).",
            "Your Bank Branch",
            "https://npci.org.in/",
            "1. Open a student savings account in any nationalized or scheduled bank.\n2. Request Aadhaar seeding (NPCI mapper) at the branch.\n3. Obtain a copy of the first page of the passbook showing account number and IFSC.",
            "",
            5,
        ),
        (
            "College Bonafide Certificate",
            "Confirms that you are currently enrolled as a regular student in the institution for the current academic year.",
            "Your College Administrative / Scholarship Office",
            "https://scholarships.gov.in/",
            "1. Submit a written request or online student portal request to your college office.\n2. Attach your college ID card and fee receipt.\n3. Collect the signed and stamped Bonafide Certificate from the Principal/Registrar.",
            "",
            3,
        ),
        (
            "Previous Year Marksheet",
            "Proves your academic merit and minimum percentage/CGPA required by the scholarship.",
            "Your University / College Examination Cell",
            "https://www.digilocker.gov.in/",
            "1. Download your official marksheet from DigiLocker or your university student portal.\n2. If unavailable online, request an attested copy from your college examination cell.",
            "",
            2,
        ),
        (
            "Sports Certificate",
            "Validates your participation or achievement at District, State, or National level for sports scholarships.",
            "District Sports Office / Recognized Sports Federation",
            "https://yas.nic.in/",
            "1. Collect your original merit/participation certificate from the organizing sports body.\n2. Get it countersigned by your college Physical Education Director if required.",
            "",
            7,
        ),
        (
            "Disability Certificate",
            "Certifies benchmark disability (UDID) for scholarships dedicated to students with disabilities.",
            "Swavlamban / UDID Portal & District Medical Board",
            "https://www.swavlambancard.gov.in/",
            "1. Register on the UDID (Unique Disability ID) portal.\n2. Schedule assessment at your District Government Hospital Medical Board.\n3. Download your UDID card once approved.",
            "",
            21,
        ),
    ]
    cur.executemany(
        """INSERT INTO document_guides (doc_name, why_required, where_to_apply, official_website,
        procedure_steps, youtube_url, estimated_days) VALUES (?, ?, ?, ?, ?, ?, ?)""",
        doc_guides,
    )

    # 3. Seed 10 Sample Scholarships (with dynamic dates relative to today for live demo)
    d_10 = (now + timedelta(days=10)).strftime("%Y-%m-%d")
    d_6 = (now + timedelta(days=6)).strftime("%Y-%m-%d")
    d_2 = (now + timedelta(days=2)).strftime("%Y-%m-%d")
    d_14 = (now + timedelta(days=14)).strftime("%Y-%m-%d")
    d_25 = (now + timedelta(days=25)).strftime("%Y-%m-%d")
    d_35 = (now + timedelta(days=35)).strftime("%Y-%m-%d")
    d_45 = (now + timedelta(days=45)).strftime("%Y-%m-%d")
    open_date = (now - timedelta(days=20)).strftime("%Y-%m-%d")

    scholarships = [
        (
            "Post Matric Scholarship for Minorities & BC/MBC (Demo)",
            "State Directorate of Collegiate Education",
            "State Government Scholarships",
            25000,
            "₹25,000 / year",
            "Tamil Nadu",
            "Undergraduate",
            "All",
            60.0,
            250000,
            "BC,MBC,SC,ST,OBC",
            0,
            "For students domiciled in Tamil Nadu pursuing Undergraduate courses with family income up to ₹2,50,000 and minimum 60% marks.",
            "Aadhaar Card,Income Certificate,Community Certificate,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_10,
            (now + timedelta(days=15)).strftime("%Y-%m-%d"),
            "https://scholarships.gov.in/",
            "1. Register on the National/State Scholarship Portal.\n2. Complete Aadhaar e-KYC.\n3. Upload all required documents in PDF format.\n4. Submit and forward printout to College Nodal Officer.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "Central Sector Scheme of Scholarships for College Students (Demo)",
            "Department of Higher Education, Ministry of Education",
            "Central Government Scholarships",
            20000,
            "₹20,000 / year",
            "All India",
            "Undergraduate",
            "All",
            80.0,
            450000,
            "All",
            0,
            "Merit-cum-means scholarship for top-performing students above 80% in Class 12 with family income below ₹4,50,000.",
            "Aadhaar Card,Income Certificate,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_6,
            (now + timedelta(days=12)).strftime("%Y-%m-%d"),
            "https://scholarships.gov.in/",
            "1. Visit National Scholarship Portal (NSP).\n2. Select 'Central Sector Scheme'.\n3. Fill academic and bank details.\n4. Submit before deadline for institute verification.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "AICTE Pragati / Technical Education Scholarship (Demo)",
            "All India Council for Technical Education (AICTE)",
            "Education Scholarships",
            50000,
            "₹50,000 / year",
            "All India",
            "Undergraduate",
            "B.E.,B.Tech,Engineering",
            65.0,
            800000,
            "All",
            0,
            "Financial assistance for students admitted to AICTE-approved technical degree/diploma courses with family income up to ₹8,00,000.",
            "Aadhaar Card,Income Certificate,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_2,
            (now + timedelta(days=7)).strftime("%Y-%m-%d"),
            "https://www.aicte-india.org/",
            "1. Apply via NSP under AICTE schemes.\n2. Upload admission letter and fee receipt.\n3. Ensure college verifies application.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "National Merit-Based Academic Excellence Award (Demo)",
            "National Higher Education Foundation",
            "Merit-Based Scholarships",
            35000,
            "₹35,000 / year",
            "All India",
            "Undergraduate",
            "All",
            85.0,
            0,
            "All",
            0,
            "Purely merit-based scholarship for college students scoring 85% or above in their previous academic year.",
            "Aadhaar Card,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_14,
            (now + timedelta(days=20)).strftime("%Y-%m-%d"),
            "https://scholarships.gov.in/",
            "1. Create profile on portal.\n2. Upload verified marksheet and bonafide certificate.\n3. Submit application.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "State Sports Talent Encouragement Scholarship (Demo)",
            "Department of Youth Affairs & Sports",
            "Sports Scholarships",
            30000,
            "₹30,000 / year",
            "All India",
            "Undergraduate",
            "All",
            50.0,
            0,
            "All",
            1,
            "For college students who have represented their District, State, or Nation in recognized sports tournaments.",
            "Aadhaar Card,College Bonafide Certificate,Sports Certificate,Bank Passbook",
            open_date,
            d_25,
            (now + timedelta(days=30)).strftime("%Y-%m-%d"),
            "https://yas.nic.in/",
            "1. Upload attested Sports Achievement Certificate.\n2. Get endorsement from College Physical Director.\n3. Submit online.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "Economically Weaker Section (EWS) Need-Based Grant (Demo)",
            "Ministry of Social Justice & Empowerment",
            "Need-Based Scholarships",
            40000,
            "₹40,000 / year",
            "All India",
            "Undergraduate",
            "All",
            55.0,
            200000,
            "All",
            0,
            "Supports students from low-income families (annual income ≤ ₹2,00,000) to cover tuition and hostel expenses.",
            "Aadhaar Card,Income Certificate,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_10,
            (now + timedelta(days=15)).strftime("%Y-%m-%d"),
            "https://scholarships.gov.in/",
            "1. Obtain valid Income Certificate.\n2. Fill online application with bank DBT details.\n3. Submit for verification.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "TechCorp India Future Engineers Scholarship (Demo)",
            "TechCorp CSR Foundation",
            "Private and Corporate Scholarships",
            75000,
            "₹75,000 / year",
            "All India",
            "Undergraduate",
            "B.E.,B.Tech,Computer Science,Information Technology",
            75.0,
            600000,
            "All",
            0,
            "Corporate CSR scholarship for Engineering & IT students with strong academics (≥75%) and family income ≤ ₹6,00,000.",
            "Aadhaar Card,Income Certificate,College Bonafide Certificate,Previous Year Marksheet,Bank Passbook",
            open_date,
            d_35,
            "",
            "https://www.aicte-india.org/",
            "1. Complete online CSR application form.\n2. Upload academic transcripts and income proof.\n3. Shortlisted candidates attend online interview.",
            "",
            today_str,
            1,
            today_str,
        ),
        (
            "Inclusive Higher Education Disability Support (Demo)",
            "Department of Empowerment of Persons with Disabilities",
            "Government Scholarships",
            45000,
            "₹45,000 / year",
            "All India",
            "Undergraduate",
            "All",
            50.0,
            250000,
            "All",
            0,
            "Supports students with benchmark disabilities pursuing higher education with tuition and assistive device allowance.",
            "Aadhaar Card,Income Certificate,Disability Certificate,College Bonafide Certificate,Bank Passbook",
            open_date,
            d_45,
            (now + timedelta(days=50)).strftime("%Y-%m-%d"),
            "https://www.swavlambancard.gov.in/",
            "1. Link UDID number.\n2. Upload Disability Certificate and Income Certificate.\n3. Submit for institute verification.",
            "",
            today_str,
            1,
            today_str,
        ),
    ]
    cur.executemany(
        """INSERT INTO scholarships (name, organization, category, amount, amount_display, state_eligibility,
        education_level, course_eligibility, min_percentage, income_limit, category_eligibility, sports_required,
        eligibility_summary, required_documents, opening_date, deadline, college_verification_deadline,
        official_website, application_instructions, youtube_embed_url, last_verified_date, is_demo, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        scholarships,
    )

    # 4. Seed Saved Scholarships & Documents for Demo Students
    # Anu (user_id=2) -> Saved Scholarship 1, all 6 docs available
    cur.execute(
        "INSERT INTO saved_scholarships (user_id, scholarship_id, saved_at) VALUES (2, 1, ?)",
        (today_str,),
    )
    anu_docs = [
        "Aadhaar Card",
        "Income Certificate",
        "Community Certificate",
        "College Bonafide Certificate",
        "Previous Year Marksheet",
        "Bank Passbook",
    ]
    for doc in anu_docs:
        cur.execute(
            "INSERT INTO user_documents (user_id, scholarship_id, doc_name, is_available, updated_at) VALUES (2, 1, ?, 1, ?)",
            (doc, today_str),
        )
    # Anu has an application in tracker for Scholarship 4
    cur.execute(
        """INSERT INTO applications (user_id, scholarship_id, student_status, student_date, student_remarks,
        college_status, college_date, college_remarks, district_status, district_date, district_remarks, updated_at)
        VALUES (2, 4, 'Submitted', ?, 'Submitted with all verified documents', 'Verified', ?, 'Verified by Nodal Officer', 'Pending', '', 'Awaiting District Officer review', ?)""",
        (today_str, today_str, today_str),
    )

    # Karthik (user_id=3) -> Saved Scholarship 1 (deadline 10 days, Income Certificate takes 15 days -> Urgent Warning!)
    cur.execute(
        "INSERT INTO saved_scholarships (user_id, scholarship_id, saved_at) VALUES (3, 1, ?)",
        (today_str,),
    )
    karthik_docs = {
        "Aadhaar Card": 1,
        "Income Certificate": 0,  # Missing! 15 days > 10 days remaining
        "Community Certificate": 1,
        "College Bonafide Certificate": 1,
        "Previous Year Marksheet": 1,
        "Bank Passbook": 1,
    }
    for doc, avail in karthik_docs.items():
        cur.execute(
            "INSERT INTO user_documents (user_id, scholarship_id, doc_name, is_available, updated_at) VALUES (3, 1, ?, ?, ?)",
            (doc, avail, today_str),
        )

    # Meena (user_id=4) -> Saved Scholarship 1 (Income 450,000 > 250,000 -> Not Eligible)
    cur.execute(
        "INSERT INTO saved_scholarships (user_id, scholarship_id, saved_at) VALUES (4, 1, ?)",
        (today_str,),
    )

    # Seed initial notifications
    cur.execute(
        """INSERT INTO notifications (user_id, title, message, notif_type, is_read, related_scholarship_id, created_at)
        VALUES (3, 'Urgent Document Warning', 'Income Certificate (est. 15 days) may take longer than the 10 days remaining for Post Matric Scholarship.', 'warning', 0, 1, ?)""",
        (today_str,),
    )
    cur.execute(
        """INSERT INTO notifications (user_id, title, message, notif_type, is_read, related_scholarship_id, created_at)
        VALUES (2, 'Ready to Apply!', 'All 6 required documents are ready for Post Matric Scholarship. Submit before the deadline.', 'success', 0, 1, ?)""",
        (today_str,),
    )

    conn.commit()
