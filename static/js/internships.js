(function (global) {
  const SRM = (global.SRM = global.SRM || {});

  SRM.InternshipsData = [
    {
      id: "int-1",
      position: "Software Engineering Intern (Demo)",
      company: "AICTE / National Internship Portal",
      domain: "Software & IT",
      location: "Remote / Bengaluru",
      paidType: "Paid",
      compensation: "₹15,000 / month",
      minEdu: "Undergraduate (B.E./B.Tech/BCA)",
      minPct: 65,
      deadline: "2027-01-25",
      requiredSkills: ["Python", "HTML/CSS", "JavaScript", "Git"],
      officialUrl: "https://internship.aicte-india.org/"
    },
    {
      id: "int-2",
      position: "Data Analytics & AI Intern (Demo)",
      company: "Ministry of Electronics & IT (MeitY)",
      domain: "Data Science",
      location: "Hybrid / Chennai",
      paidType: "Paid",
      compensation: "₹12,000 / month",
      minEdu: "Undergraduate (Any Engineering / Science)",
      minPct: 70,
      deadline: "2027-01-30",
      requiredSkills: ["Python", "SQL", "Excel", "Statistics"],
      officialUrl: "https://internship.aicte-india.org/"
    },
    {
      id: "int-3",
      position: "Digital India e-Governance Intern (Demo)",
      company: "National e-Governance Division (NeGD)",
      domain: "Public Policy & Tech",
      location: "New Delhi / Remote",
      paidType: "Paid",
      compensation: "₹10,000 / month",
      minEdu: "Undergraduate / Postgraduate",
      minPct: 60,
      deadline: "2027-02-10",
      requiredSkills: ["Research", "Documentation", "MS Office"],
      officialUrl: "https://www.mygov.in/"
    },
    {
      id: "int-4",
      position: "Campus Ambassador & EdTech Intern (Demo)",
      company: "National Skill Development Corp (NSDC)",
      domain: "Management & Outreach",
      location: "Remote",
      paidType: "Unpaid",
      compensation: "Certificate + LoR",
      minEdu: "Any College Student",
      minPct: 50,
      deadline: "2027-02-15",
      requiredSkills: ["Communication", "Leadership", "Social Media"],
      officialUrl: "https://www.skillindiadigital.gov.in/"
    }
  ];

  let intSearch = "";
  let intDomain = "All";
  let intPaid = "All";

  SRM.renderInternshipsPage = function (containerId, user) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const domains = ["All", ...new Set(SRM.InternshipsData.map(i => i.domain))];
    const filtered = SRM.InternshipsData.filter(item => {
      if (intDomain !== "All" && item.domain !== intDomain) return false;
      if (intPaid !== "All" && item.paidType !== intPaid) return false;
      if (intSearch) {
        const hay = `${item.position} ${item.company} ${item.domain} ${item.requiredSkills.join(" ")}`.toLowerCase();
        if (!hay.includes(intSearch.toLowerCase())) return false;
      }
      return true;
    });

    container.innerHTML = `
      <div style="margin-bottom:1.5rem;">
        <h1 style="color:var(--navy);font-size:1.75rem;margin-bottom:0.35rem;">Internships &amp; Skill Opportunities</h1>
        <p style="color:var(--text-muted);font-size:0.93rem;">Sample prototype internships with eligibility checks, required skills, and official government/AICTE portal links.</p>
      </div>

      <div class="card" style="margin-bottom:1.5rem;">
        <div class="grid-3">
          <div>
            <label class="form-label">Search Role / Skill</label>
            <input id="int-search" class="form-control" value="${intSearch}" placeholder="Search role, company, skill..." oninput="SRM.updateIntFilter()" />
          </div>
          <div>
            <label class="form-label">Domain</label>
            <select id="int-domain" class="form-control" onchange="SRM.updateIntFilter()">
              ${domains.map(d => `<option value="${d}" ${intDomain === d ? "selected" : ""}>${d}</option>`).join("")}
            </select>
          </div>
          <div>
            <label class="form-label">Compensation</label>
            <select id="int-paid" class="form-control" onchange="SRM.updateIntFilter()">
              ${["All", "Paid", "Unpaid"].map(p => `<option value="${p}" ${intPaid === p ? "selected" : ""}>${p}</option>`).join("")}
            </select>
          </div>
        </div>
      </div>

      <div class="grid-2">
        ${filtered.map(item => {
          const userPct = user && user.academic_percentage ? Number(user.academic_percentage) : null;
          const isEligible = userPct === null ? null : userPct >= item.minPct;
          const badgeHtml = isEligible === null
            ? `<span class="badge badge-blue">Login to Check %</span>`
            : isEligible
              ? `<span class="badge badge-green">Eligible (${userPct}% ≥ ${item.minPct}%)</span>`
              : `<span class="badge badge-red">Not Eligible (${userPct}% &lt; ${item.minPct}%)</span>`;

          return `
            <div class="card" style="display:flex;flex-direction:column;justify-content:space-between;">
              <div>
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;gap:0.5rem;">
                  <span class="badge ${item.paidType === 'Paid' ? 'badge-green' : 'badge-blue'}">${item.paidType} • ${item.compensation}</span>
                  ${badgeHtml}
                </div>
                <h3 style="color:var(--navy);font-size:1.1rem;margin-bottom:0.2rem;">${item.position}</h3>
                <div style="font-size:0.84rem;color:var(--text-muted);margin-bottom:0.75rem;">${item.company} • ${item.location}</div>

                <div style="font-size:0.85rem;margin-bottom:0.75rem;">
                  <div><strong>Qualification:</strong> ${item.minEdu} (${item.minPct}%+ min)</div>
                  <div><strong>Domain:</strong> ${item.domain} • <strong>Deadline:</strong> ${item.deadline}</div>
                </div>

                <div style="margin-bottom:0.85rem;">
                  <div style="font-size:0.8rem;font-weight:700;margin-bottom:0.35rem;">Required Skills</div>
                  <div style="display:flex;flex-wrap:wrap;gap:0.35rem;">
                    ${item.requiredSkills.map(s => `<span class="badge badge-blue">${s}</span>`).join("")}
                  </div>
                </div>
              </div>

              <div style="display:flex;justify-content:space-between;align-items:center;padding-top:0.75rem;border-top:1px solid var(--border);">
                <span style="font-size:0.8rem;color:var(--text-muted);">Official Portal</span>
                <a href="${item.officialUrl}" target="_blank" rel="noopener" class="btn btn-primary btn-sm">Apply Now ↗</a>
              </div>
            </div>`;
        }).join("")}
      </div>
    `;
  };

  SRM.updateIntFilter = function () {
    intSearch = document.getElementById("int-search").value;
    intDomain = document.getElementById("int-domain").value;
    intPaid = document.getElementById("int-paid").value;
    const db = typeof loadDB === "function" ? loadDB() : null;
    const user = db && typeof getCurrentUser === "function" ? getCurrentUser(db) : null;
    SRM.renderInternshipsPage("view-internships", user);
  };
})(window);
