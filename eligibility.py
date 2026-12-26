from datetime import datetime


def parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def days_until(date_str):
    today = datetime.now().date()
    target = parse_date(date_str)
    return (target - today).days


def get_deadline_badge(days_left):
    if days_left < 0:
        return {"label": "Expired", "class": "badge-red", "urgent": True}
    elif days_left == 0:
        return {"label": "Deadline Today!", "class": "badge-red", "urgent": True}
    elif days_left <= 2:
        return {"label": f"{days_left}d left (Critical)", "class": "badge-red", "urgent": True}
    elif days_left <= 7:
        return {"label": f"{days_left}d left (Approaching)", "class": "badge-orange", "urgent": True}
    elif days_left <= 14:
        return {"label": f"{days_left}d left (Reminder)", "class": "badge-orange", "urgent": False}
    else:
        return {"label": f"{days_left} days left", "class": "badge-blue", "urgent": False}


def check_eligibility(user, scholarship, missing_docs=None):
    """
    Compares student profile with scholarship rules.
    Returns:
      status: 'eligible' | 'potential' | 'not_eligible' | 'unable'
      label: Human-readable status
      color: 'green' | 'orange' | 'red'
      reasons: list of dicts {condition, passed, detail}
    """
    reasons = []
    failed = False
    missing_info = False

    # 1. State Residency
    sch_state = (scholarship["state_eligibility"] or "All India").strip()
    if sch_state.lower() != "all india":
        user_state = (user["state"] or "").strip()
        if not user_state:
            missing_info = True
            reasons.append({
                "condition": "State Residency",
                "passed": None,
                "detail": f"Unable to determine: Your state is not set in profile (Required: {sch_state})."
            })
        elif user_state.lower() != sch_state.lower():
            failed = True
            reasons.append({
                "condition": "State Residency",
                "passed": False,
                "detail": f"Required state: {sch_state}. Your profile state: {user_state}."
            })
        else:
            reasons.append({
                "condition": "State Residency",
                "passed": True,
                "detail": f"Matches required state ({sch_state})."
            })

    # 2. Family Annual Income
    income_limit = scholarship["income_limit"] or 0
    if income_limit > 0:
        user_income = user["family_income"]
        if user_income is None or user_income == "":
            missing_info = True
            reasons.append({
                "condition": "Family Annual Income",
                "passed": None,
                "detail": f"Unable to determine: Family income is missing from your profile (Limit: ₹{income_limit:,})."
            })
        elif int(user_income) > income_limit:
            failed = True
            excess = int(user_income) - income_limit
            reasons.append({
                "condition": "Family Annual Income",
                "passed": False,
                "detail": f"Scholarship Income Limit: ₹{income_limit:,}. Your Family Annual Income: ₹{int(user_income):,}. Exceeds limit by ₹{excess:,}."
            })
        else:
            reasons.append({
                "condition": "Family Annual Income",
                "passed": True,
                "detail": f"Your income (₹{int(user_income):,}) is within the ₹{income_limit:,} limit."
            })

    # 3. Academic Percentage / CGPA
    min_pct = scholarship["min_percentage"] or 0
    if min_pct > 0:
        user_pct = user["academic_percentage"]
        if user_pct is None or user_pct == "":
            missing_info = True
            reasons.append({
                "condition": "Academic Marks",
                "passed": None,
                "detail": f"Unable to determine: Academic percentage/CGPA not provided (Minimum: {min_pct}%)."
            })
        elif float(user_pct) < min_pct:
            failed = True
            reasons.append({
                "condition": "Academic Marks",
                "passed": False,
                "detail": f"Minimum required: {min_pct}%. Your academic score: {user_pct}%."
            })
        else:
            reasons.append({
                "condition": "Academic Marks",
                "passed": True,
                "detail": f"Your score ({user_pct}%) meets the minimum {min_pct}% requirement."
            })

    # 4. Category Eligibility
    sch_cat = (scholarship["category_eligibility"] or "All").strip()
    if sch_cat.lower() != "all":
        allowed_cats = [c.strip().lower() for c in sch_cat.split(",") if c.strip()]
        user_cat = (user["category"] or "").strip()
        if not user_cat:
            missing_info = True
            reasons.append({
                "condition": "Category",
                "passed": None,
                "detail": f"Unable to determine: Category not set in profile (Eligible: {sch_cat})."
            })
        elif user_cat.lower() not in allowed_cats:
            failed = True
            reasons.append({
                "condition": "Category",
                "passed": False,
                "detail": f"Eligible categories: {sch_cat}. Your category: {user_cat}."
            })
        else:
            reasons.append({
                "condition": "Category",
                "passed": True,
                "detail": f"Your category ({user_cat}) is eligible."
            })

    # 5. Course Eligibility
    sch_course = (scholarship["course_eligibility"] or "All").strip()
    if sch_course.lower() != "all":
        allowed_courses = [c.strip().lower() for c in sch_course.split(",") if c.strip()]
        user_course = (user["course_degree"] or "").strip()
        if not user_course:
            missing_info = True
            reasons.append({
                "condition": "Course / Degree",
                "passed": None,
                "detail": f"Unable to determine: Course not set in profile (Eligible: {sch_course})."
            })
        elif not any(ac in user_course.lower() for ac in allowed_courses):
            failed = True
            reasons.append({
                "condition": "Course / Degree",
                "passed": False,
                "detail": f"Covered courses: {sch_course}. Your course: {user_course}."
            })
        else:
            reasons.append({
                "condition": "Course / Degree",
                "passed": True,
                "detail": f"Your course ({user_course}) is covered."
            })

    # 6. Sports Requirement
    if scholarship["sports_required"]:
        sports = (user["sports_achievements"] or "").strip()
        if not sports:
            failed = True
            reasons.append({
                "condition": "Sports Achievement",
                "passed": False,
                "detail": "Requires recognized District/State/National sports achievement. None listed in your profile."
            })
        else:
            reasons.append({
                "condition": "Sports Achievement",
                "passed": True,
                "detail": f"Verified achievement listed: {sports}."
            })

    if failed:
        return {
            "status": "not_eligible",
            "label": "Not Eligible",
            "color": "red",
            "reasons": reasons,
        }
    if missing_info:
        return {
            "status": "unable",
            "label": "Unable to Determine",
            "color": "orange",
            "reasons": reasons,
        }
    if missing_docs and len(missing_docs) > 0:
        return {
            "status": "potential",
            "label": "Potentially Eligible – Documents Missing",
            "color": "orange",
            "reasons": reasons,
        }
    return {
        "status": "eligible",
        "label": "Eligible",
        "color": "green",
        "reasons": reasons,
    }


def can_still_make_it(deadline_str, missing_docs_with_days):
    """
    Compares estimated processing time of missing documents with remaining days.
    """
    days_left = days_until(deadline_str)
    results = []
    overall_status = "green"

    for doc_name, est_days in missing_docs_with_days:
        diff = days_left - est_days
        if days_left < 0:
            status = "red"
            msg = "Scholarship deadline has already passed."
            action = "Look for upcoming scholarships with open deadlines."
        elif diff < 0:
            status = "red"
            msg = f"Warning! You may not receive your {doc_name} before the scholarship deadline."
            action = f"Apply immediately at your local e-District/CSC office and request expedited processing, or check if provisional receipt is accepted."
        elif diff <= 3:
            status = "orange"
            msg = f"Tight timeline! Only {diff} buffer day(s) between estimated processing and deadline."
            action = f"Apply for {doc_name} today without delay."
        else:
            status = "green"
            msg = f"You still have enough time. Apply for your {doc_name} now."
            action = f"Start your {doc_name} application this week to stay comfortably ahead."

        if status == "red":
            overall_status = "red"
        elif status == "orange" and overall_status != "red":
            overall_status = "orange"

        results.append({
            "doc_name": doc_name,
            "estimated_days": est_days,
            "days_remaining": days_left,
            "difference": diff,
            "status": status,
            "message": msg,
            "action": action,
        })

    return {
        "days_remaining": days_left,
        "overall_status": overall_status,
        "items": results,
    }
