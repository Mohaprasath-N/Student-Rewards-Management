# 🎓 Student Rewards Management

**Find it. Check it. Apply in time.**

> *No student should miss a scholarship opportunity because of a missed deadline, missing document, or confusing eligibility requirement.*

**Student Rewards Management** is a modern, responsive EdTech web platform designed to help college students discover scholarships, verify their exact eligibility, prepare required documents with official guidance, track application verification, and explore government exams & internships—all in one place.

---

## 💡 What Makes This Project Unique?

1. **⏱️ "Can I Still Make It?" Smart Timeline Analyzer**
   - Compares the **estimated government processing time** of a student's missing document (e.g., *Income Certificate: 15 days*) against the **remaining days before the scholarship deadline** (e.g., *10 days left*).
   - Automatically alerts students with **Green / Orange / Red** warnings and recommended next actions.

2. **🔍 Transparent Eligibility Checker (No Black-Box Rejections)**
   - Never just says *"Not Eligible"*.
   - Explains the **exact failed condition** (e.g., *"Family annual income exceeds the ₹2,50,000 limit by ₹50,000"*) or marks *"Unable to Determine"* if profile data is missing.
   - Clearly distinguishes **Eligibility** from **Document Readiness** (*Potentially Eligible – Documents Missing*).

3. **📄 Missing Document Assistance Directory**
   - Interactive per-scholarship document checklists.
   - For any missing certificate (Income, Community, Aadhaar, Bonafide, Bank Passbook, Sports, Disability), provides **official government portal links** (including TN e-Sevai, UIDAI, DigiLocker, Swavlamban) and **step-by-step video guides**.

4. **🔔 Automated Deadline & Admin Change Alerts**
   - Built-in **14-day, 7-day, 2-day, and Deadline-Day** reminder badges.
   - When an administrator updates a scholarship deadline, affected students who saved that scholarship automatically receive an **in-app deadline change alert**.

5. **📊 3-Stage Application Verification Tracker**
   - Horizontal progress tracker for **Student Application → College Verification → District Verification** with statuses, dates, and remarks.

6. **🏛️ Integrated Gov Exams & Internships Hub**
   - **Gov Exams**: UPSC, SSC CGL, IBPS PO, RRB NTPC, TNPSC Group II/IIA, and GATE with an interactive Age & Qualification eligibility checker.
   - **Internships**: Searchable & filterable internship opportunities with skill matching and official AICTE/Gov portal links.

---

## 🚀 Quick Start

### Option 1: Open Directly (Static / Instant Deploy)
1. Double-click `index.html` (or deploy the folder to **GitHub Pages**, **Netlify**, or **Vercel**).
2. All menus, filters, checklists, and demo accounts work immediately in the browser using `localStorage`.

### Option 2: Run with Python Flask + SQLite Backend
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in your browser.

---

## 🧪 Hackathon Demo Accounts

Use the **Quick-Fill Demo Buttons** on the Login page to test every scenario:

| Role | Email | Password | What It Demonstrates |
| :--- | :--- | :--- | :--- |
| **Student (Anu)** | `anu@student.edu` | `student123` | Eligible for multiple scholarships, all documents ready → **Ready to Apply** |
| **Student (Karthik)** | `karthik@student.edu` | `student123` | Eligible, Income Certificate missing (15d > 10d left) → **Urgent Document Warning** |
| **Student (Meena)** | `meena@student.edu` | `student123` | Income exceeds limit → **Not Eligible** with exact reason |
| **Admin** | `admin@studentrewards.edu` | `admin123` | Manage scholarships, update deadlines & notify students |

---

## 🛠️ Tech Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Responsive UI)
- **Backend**: Python Flask (`app.py`, `eligibility.py`)
- **Database**: SQLite (`database.py`) & Browser `localStorage` (for static deployment)
