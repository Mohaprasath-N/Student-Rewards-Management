(function (global) {
  const SRM = (global.SRM = global.SRM || {});

  SRM.GovExamsData = [
    {
      id: "upsc-cse",
      name: "UPSC Civil Services Examination (IAS / IPS / IFS)",
      authority: "Union Public Service Commission (UPSC)",
      category: "All India Civil Services",
      minEdu: "Undergraduate",
      minEduText: "Bachelor's Degree in any discipline",
      minAge: 21,
      maxAge: 32,
      ageNote: "21–32 years (relaxation for OBC/SC/ST/PwBD)",
      examPattern: "Prelims (Objective) → Mains (Written) → Personality Test (Interview)",
      syllabus: "General Studies, CSAT, Essay, Optional Subject, Current Affairs",
      selectionProcess: "3-Stage Merit Selection",
      prepResources: ["NCERT Textbooks", "UPSC Previous Papers", "PIB & Economic Survey"],
      applicationStatus: "Annual Cycle (Demo)",
      deadlineNote: "Typically Feb–Mar each year",
      officialUrl: "https://upsc.gov.in/"
    },
    {
      id: "ssc-cgl",
      name: "SSC Combined Graduate Level (CGL)",
      authority: "Staff Selection Commission (SSC)",
      category: "Central Government Group B & C",
      minEdu: "Undergraduate",
      minEduText: "Bachelor's Degree from a recognized University",
      minAge: 18,
      maxAge: 32,
      ageNote: "18–32 years depending on post",
      examPattern: "Tier-I (CBT) → Tier-II (CBT + Skill/Typing Test)",
      syllabus: "Quantitative Aptitude, Reasoning, English, General Awareness",
      selectionProcess: "Tier-I + Tier-II Merit + Document Verification",
      prepResources: ["SSC Official Mock Tests", "Previous Year Tier-I/II Papers"],
      applicationStatus: "Open Window (Demo)",
      deadlineNote: "Check SSC Annual Calendar",
      officialUrl: "https://ssc.gov.in/"
    },
    {
      id: "ibps-po",
      name: "IBPS Probationary Officer (PO)",
      authority: "Institute of Banking Personnel Selection",
      category: "Public Sector Banking",
      minEdu: "Undergraduate",
      minEduText: "Graduate in any discipline",
      minAge: 20,
      maxAge: 30,
      ageNote: "20–30 years",
      examPattern: "Prelims → Mains (Objective + Descriptive) → Interview",
      syllabus: "Reasoning, Quantitative Aptitude, English, Banking & Economy",
      selectionProcess: "Mains + Interview Combined Score",
      prepResources: ["IBPS Sample Papers", "RBI Monthly Bulletins"],
      applicationStatus: "Annual Cycle (Demo)",
      deadlineNote: "Typically Aug–Sep",
      officialUrl: "https://www.ibps.in/"
    },
    {
      id: "rrb-ntpc",
      name: "RRB NTPC (Non-Technical Popular Categories)",
      authority: "Railway Recruitment Board (RRB)",
      category: "Indian Railways",
      minEdu: "School",
      minEduText: "12th Pass (Undergraduate posts) / Graduate (Graduate posts)",
      minAge: 18,
      maxAge: 33,
      ageNote: "18–33 years",
      examPattern: "CBT-1 → CBT-2 → Typing/Aptitude Test → DV",
      syllabus: "Mathematics, General Intelligence, General Awareness",
      selectionProcess: "CBT Stages + Document Verification",
      prepResources: ["RRB Official Portal Notices", "NCERT Science & GK"],
      applicationStatus: "Open Window (Demo)",
      deadlineNote: "Refer regional RRB portal",
      officialUrl: "https://www.rrbcdg.gov.in/"
    },
    {
      id: "tnpsc-grp2",
      name: "TNPSC Group II & IIA Services",
      authority: "Tamil Nadu Public Service Commission",
      category: "State Government Services",
      minEdu: "Undergraduate",
      minEduText: "Any Bachelor's Degree",
      minAge: 18,
      maxAge: 32,
      ageNote: "18–32 years (no upper limit for reserved categories in many posts)",
      examPattern: "Prelims → Mains → Interview (for Group II)",
      syllabus: "General Tamil/English, Aptitude, Indian Polity, TN History & Admin",
      selectionProcess: "Prelims + Mains + Counselling",
      prepResources: ["TN State Board Samacheer Books", "TNPSC Previous Papers"],
      applicationStatus: "Annual Cycle (Demo)",
      deadlineNote: "Check TNPSC Annual Planner",
      officialUrl: "https://www.tnpsc.gov.in/"
    },
    {
      id: "gate",
      name: "GATE (Graduate Aptitude Test in Engineering)",
      authority: "IIT / IISc (GATE Committee)",
      category: "PSU Recruitment & Higher Studies",
      minEdu: "Undergraduate",
      minEduText: "3rd Year or Completed B.E./B.Tech/B.Sc.",
      minAge: 18,
      maxAge: 99,
      ageNote: "No upper age limit for GATE exam",
      examPattern: "Single 3-Hour Computer Based Test (65 Questions, 100 Marks)",
      syllabus: "Engineering Mathematics, General Aptitude, Core Subject",
      selectionProcess: "GATE Score valid for 3 years for PSUs & M.Tech",
      prepResources: ["NPTEL Lectures", "GATE Official Mock Tests"],
      applicationStatus: "Annual Cycle (Demo)",
      deadlineNote: "Exam in Feb; Registration Aug–Oct",
      officialUrl: "https://gate2025.iitr.ac.in/"
    }
  ];

  const eduRank = { School: 1, Diploma: 2, Undergraduate: 3, Postgraduate: 4 };

  SRM.evaluateGovExam = function (exam, age, eduLevel) {
    const reasons = [];
    let eligible = true;

    if (age < exam.minAge) {
      eligible = false;
      reasons.push(`Minimum age is ${exam.minAge} (checking age ${age})`);
    } else if (age > exam.maxAge) {
      eligible = false;
      reasons.push(`General upper age limit is ${exam.maxAge} (checking age ${age})`);
    } else {
      reasons.push(`Age ${age} is within ${exam.minAge}–${exam.maxAge} window`);
    }

    const userRank = eduRank[eduLevel] || 3;
    const reqRank = eduRank[exam.minEdu] || 3;
    if (userRank < reqRank) {
      eligible = false;
      reasons.push(`Requires ${exam.minEduText}`);
    } else {
      reasons.push(`Qualification (${eduLevel}) meets requirement`);
    }

    return {
      status: eligible ? "eligible" : "not_eligible",
      label: eligible ? "Eligible" : "Not Eligible",
      color: eligible ? "green" : "red",
      reasons
    };
  };

  let customAge = 21;
  let customEdu = "Undergraduate";

  SRM.renderGovExamsPage = function (containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    container.innerHTML = `
      <div style="margin-bottom:1.5rem;">
        <h1 style="color:var(--navy);font-size:1.75rem;margin-bottom:0.35rem;">Government Jobs &amp; Competitive Exams</h1>
        <p style="color:var(--text-muted);font-size:0.93rem;">Explore UPSC, SSC, Banking, Railways, TNPSC &amp; GATE with personalized age and qualification checks.</p>
      </div>

      <div class="card" style="margin-bottom:1.5rem;background:var(--soft-blue-bg);border-color:#bfdbfe;">
        <div class="grid-3" style="align-items:end;">
          <div>
            <label class="form-label">Check Age (Years)</label>
            <input type="number" id="gov-age" class="form-control" min="15" max="45" value="${customAge}" onchange="SRM.updateGovFilter()" />
          </div>
          <div>
            <label class="form-label">Qualification Level</label>
            <select id="gov-edu" class="form-control" onchange="SRM.updateGovFilter()">
              ${["School", "Diploma", "Undergraduate", "Postgraduate"].map(e => `<option value="${e}" ${customEdu === e ? "selected" : ""}>${e}</option>`).join("")}
            </select>
          </div>
          <div>
            <span class="badge badge-blue">Checking: Age ${customAge} • ${customEdu}</span>
          </div>
        </div>
      </div>

      <div class="grid-2">
        ${SRM.GovExamsData.map(exam => {
          const ev = SRM.evaluateGovExam(exam, customAge, customEdu);
          return `
            <div class="card" style="display:flex;flex-direction:column;justify-content:space-between;">
              <div>
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;gap:0.5rem;">
                  <span class="badge badge-blue">${exam.category}</span>
                  <span class="badge badge-${ev.color}">${ev.label}</span>
                </div>
                <h3 style="color:var(--navy);font-size:1.1rem;margin-bottom:0.2rem;">${exam.name}</h3>
                <div style="font-size:0.84rem;color:var(--text-muted);margin-bottom:0.75rem;">${exam.authority}</div>

                <div style="padding:0.6rem 0.85rem;background:var(--bg-page);border-radius:8px;font-size:0.83rem;margin-bottom:0.75rem;border-left:3px solid var(--${ev.color});">
                  <strong>Check:</strong> ${ev.reasons.join(" • ")}
                </div>

                <div style="font-size:0.85rem;display:flex;flex-direction:column;gap:0.3rem;margin-bottom:0.85rem;">
                  <div><strong>Min Qualification:</strong> ${exam.minEduText}</div>
                  <div><strong>Age Window:</strong> ${exam.ageNote}</div>
                  <div><strong>Exam Pattern:</strong> ${exam.examPattern}</div>
                  <div><strong>Syllabus:</strong> ${exam.syllabus}</div>
                  <div><strong>Selection:</strong> ${exam.selectionProcess}</div>
                  <div><strong>Prep Resources:</strong> ${exam.prepResources.join(", ")}</div>
                  <div><strong>Cycle:</strong> ${exam.deadlineNote}</div>
                </div>
              </div>

              <div style="display:flex;justify-content:space-between;align-items:center;padding-top:0.75rem;border-top:1px solid var(--border);">
                <span class="badge badge-blue">${exam.applicationStatus}</span>
                <a href="${exam.officialUrl}" target="_blank" rel="noopener" class="btn btn-primary btn-sm">Official Portal ↗</a>
              </div>
            </div>`;
        }).join("")}
      </div>
    `;
  };

  SRM.updateGovFilter = function () {
    customAge = Number(document.getElementById("gov-age").value) || 21;
    customEdu = document.getElementById("gov-edu").value || "Undergraduate";
    SRM.renderGovExamsPage("view-gov-exams");
  };
})(window);
