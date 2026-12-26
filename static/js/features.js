(function (global) {
  const SRM = (global.SRM = global.SRM || {});

  // 1. DARK / LIGHT THEME (Light by default)
  const THEME_KEY = "srm_theme";
  SRM.initTheme = function () {
    const saved = localStorage.getItem(THEME_KEY) || "light";
    document.documentElement.setAttribute("data-theme", saved);
    const btn = document.getElementById("theme-toggle-btn");
    if (btn) btn.textContent = saved === "dark" ? "☀️ Light" : "🌙 Dark";
  };

  SRM.toggleTheme = function () {
    const cur = document.documentElement.getAttribute("data-theme") || "light";
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem(THEME_KEY, next);
    const btn = document.getElementById("theme-toggle-btn");
    if (btn) btn.textContent = next === "dark" ? "☀️ Light" : "🌙 Dark";
  };

  // 2. MULTI-LANGUAGE SUPPORT (EN, TA, HI)
  const LANG_KEY = "srm_lang";
  const I18N = {
    en: {
      heroTitle: "Never Miss a Scholarship Due to Deadlines or Missing Documents",
      heroSub: "Discover verified scholarships, check your exact eligibility, prepare required documents with official guidance, and track your application verification.",
      exploreBtn: "Explore Scholarships",
      getStartedBtn: "Get Started"
    },
    ta: {
      heroTitle: "காலக்கெடு அல்லது ஆவணங்கள் இல்லாததால் கல்வி உதவித்தொகையை தவறவிடாதீர்கள்",
      heroSub: "சரிபார்க்கப்பட்ட உதவித்தொகைகளை கண்டறியவும், தகுதியை சரிபார்க்கவும், தேவையான ஆவணங்களை தயார் செய்யவும்.",
      exploreBtn: "உதவித்தொகைகளை பார்க்க",
      getStartedBtn: "தொடங்கவும்"
    },
    hi: {
      heroTitle: "अंतिम तिथि या दस्तावेज़ों की कमी के कारण कोई छात्रवृत्ति न चूकें",
      heroSub: "सत्यापित छात्रवृत्तियां खोजें, अपनी पात्रता जांचें, आवश्यक दस्तावेज़ तैयार करें और आवेदन की स्थिति ट्रैक करें।",
      exploreBtn: "छात्रवृत्तियां देखें",
      getStartedBtn: "शुरू करें"
    }
  };

  SRM.applyLanguage = function (lang) {
    localStorage.setItem(LANG_KEY, lang);
    const t = I18N[lang] || I18N.en;
    const h1 = document.querySelector("#view-home .hero h1");
    const p = document.querySelector("#view-home .hero p");
    const b1 = document.querySelector("#view-home .hero .btn-primary");
    const b2 = document.querySelector("#view-home .hero .btn-secondary");
    if (h1) h1.textContent = t.heroTitle;
    if (p) p.textContent = t.heroSub;
    if (b1) b1.textContent = t.exploreBtn;
    if (b2) b2.textContent = t.getStartedBtn;
  };

  SRM.initLanguage = function () {
    const lang = localStorage.getItem(LANG_KEY) || "en";
    const sel = document.getElementById("lang-select");
    if (sel) sel.value = lang;
    SRM.applyLanguage(lang);
  };

  // 3. DOCUMENT VAULT
  const VAULT_KEY = "srm_doc_vault";
  function loadVault() {
    return JSON.parse(localStorage.getItem(VAULT_KEY) || "[]");
  }
  function saveVault(items) {
    localStorage.setItem(VAULT_KEY, JSON.stringify(items));
  }

  SRM.renderVaultPage = function (containerId) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const docs = loadVault();
    el.innerHTML = `
      <div style="margin-bottom:1.5rem;">
        <h1 style="color:var(--navy);font-size:1.65rem;margin-bottom:0.35rem;">🔐 Personal Document Vault</h1>
        <p style="color:var(--text-muted);font-size:0.92rem;">Store your certificates locally in your browser with expiry tracking so you are always ready to apply.</p>
      </div>
      <form onsubmit="SRM.addVaultDoc(event)" class="card" style="margin-bottom:1.5rem;">
        <h3 style="color:var(--navy);margin-bottom:0.85rem;">Add Document to Vault</h3>
        <div class="grid-3">
          <div class="form-group"><label class="form-label">Document Name *</label><input id="v-name" class="form-control" placeholder="e.g. Income Certificate" required /></div>
          <div class="form-group"><label class="form-label">Expiry Date (Optional)</label><input id="v-exp" type="date" class="form-control" /></div>
          <div class="form-group"><label class="form-label">Select File (PDF / Image)</label><input id="v-file" type="file" class="form-control" accept=".pdf,image/*" /></div>
        </div>
        <button type="submit" class="btn btn-primary btn-sm">Save to Vault</button>
      </form>
      <div class="grid-2">
        ${docs.map((d, idx) => `
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.4rem;">
              <strong style="color:var(--navy);">${d.name}</strong>
              <span class="badge ${d.expiry ? 'badge-orange' : 'badge-green'}">${d.expiry ? 'Exp: ' + d.expiry : 'Valid'}</span>
            </div>
            <div style="font-size:0.84rem;color:var(--text-muted);margin-bottom:0.75rem;">File: ${d.fileName || 'Reference Entry'} • Added: ${d.addedAt}</div>
            <div style="display:flex;gap:0.5rem;">
              ${d.dataUrl ? `<a href="${d.dataUrl}" download="${d.fileName}" class="btn btn-secondary btn-sm">Download</a>` : ""}
              <button class="btn btn-danger btn-sm" onclick="SRM.deleteVaultDoc(${idx})">Remove</button>
            </div>
          </div>`).join("") || `<div class="card" style="grid-column:1/-1;text-align:center;"><p style="color:var(--text-muted);">Your Document Vault is empty. Add your certificates above.</p></div>`}
      </div>`;
  };

  SRM.addVaultDoc = function (e) {
    e.preventDefault();
    const name = document.getElementById("v-name").value.trim();
    const expiry = document.getElementById("v-exp").value;
    const fileInput = document.getElementById("v-file");
    const file = fileInput.files[0];
    const docs = loadVault();
    const addedAt = new Date().toISOString().split("T")[0];

    if (file && file.size < 1500000) {
      const reader = new FileReader();
      reader.onload = function () {
        docs.unshift({ name, expiry, fileName: file.name, dataUrl: reader.result, addedAt });
        saveVault(docs);
        SRM.renderVaultPage("view-vault");
      };
      reader.readAsDataURL(file);
    } else {
      docs.unshift({ name, expiry, fileName: file ? file.name : "Stored Entry", dataUrl: "", addedAt });
      saveVault(docs);
      SRM.renderVaultPage("view-vault");
    }
  };

  SRM.deleteVaultDoc = function (idx) {
    const docs = loadVault();
    docs.splice(idx, 1);
    saveVault(docs);
    SRM.renderVaultPage("view-vault");
  };

  // 4. AI ASSISTANT CHATBOT
  SRM.toggleChat = function () {
    const box = document.getElementById("ai-chat-box");
    if (box) box.classList.toggle("hidden");
  };

  SRM.sendChatMessage = function (e) {
    e.preventDefault();
    const input = document.getElementById("ai-chat-input");
    const msg = input.value.trim();
    if (!msg) return;
    const msgs = document.getElementById("ai-chat-messages");
    msgs.innerHTML += `<div class="ai-msg user">${msg}</div>`;
    input.value = "";

    const q = msg.toLowerCase();
    let reply = "I can help you check scholarship eligibility, find missing document portals (like TN e-Sevai), or explore Gov Exams & Internships!";
    if (q.includes("income") || q.includes("community") || q.includes("document")) {
      reply = "For Income or Community Certificates, apply via TN e-Sevai (https://www.tnesevai.tn.gov.in/citizen/portallogin.aspx). Processing takes ~14–15 days. Check 'Can I Still Make It?' on any scholarship!";
    } else if (q.includes("eligible") || q.includes("anu") || q.includes("karthik") || q.includes("meena")) {
      reply = "Open 'Eligibility Checker' in the sidebar to see exact pass/fail reasons for every scholarship based on your income, marks, state, and category.";
    } else if (q.includes("exam") || q.includes("upsc") || q.includes("ssc") || q.includes("gate")) {
      reply = "Check the 'Gov Exams' menu! You can test your age and qualification against UPSC, SSC CGL, IBPS PO, RRB NTPC, TNPSC, and GATE.";
    } else if (q.includes("intern")) {
      reply = "Open the 'Internships' menu to filter Paid/Unpaid internships and check if your academic percentage meets the requirement.";
    } else if (q.includes("sop") || q.includes("letter")) {
      reply = "Tip for your Scholarship Need Letter: Mention your current degree, family annual income, academic percentage, and how the scholarship will support your tuition.";
    }

    setTimeout(() => {
      msgs.innerHTML += `<div class="ai-msg bot">${reply}</div>`;
      msgs.scrollTop = msgs.scrollHeight;
    }, 250);
  };

  // 5. DOWNLOAD OFFICIAL SCHOLARSHIP PDF
  SRM.downloadScholarshipPDF = function (schId) {
    const db = typeof loadDB === "function" ? loadDB() : null;
    if (!db) return;
    const sch = db.scholarships.find(s => s.id === schId);
    if (!sch) return;

    const win = window.open("", "_blank", "width=850,height=900");
    if (!win) return alert("Please allow pop-ups to download the PDF.");

    win.document.write(`
      <!DOCTYPE html>
      <html>
      <head>
        <title>${sch.name} - Official Details</title>
        <style>
          body { font-family: Arial, sans-serif; color: #1e293b; padding: 32px; line-height: 1.5; }
          h1 { color: #0f172a; font-size: 22px; margin-bottom: 4px; }
          .sub { color: #475569; font-size: 14px; margin-bottom: 20px; }
          h2 { color: #1e3a8a; font-size: 16px; border-bottom: 2px solid #e2e8f0; padding-bottom: 4px; margin-top: 22px; }
          table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 13px; }
          td { padding: 8px; border: 1px solid #cbd5e1; }
          td.lbl { font-weight: bold; width: 32%; background: #f8fafc; }
          ul { margin: 8px 0 0 20px; font-size: 13px; }
          pre { white-space: pre-wrap; font-family: inherit; font-size: 13px; background: #f8fafc; padding: 12px; border: 1px solid #e2e8f0; border-radius: 6px; }
        </style>
      </head>
      <body>
        <h1>${sch.name}</h1>
        <div class="sub">${sch.organization} • ${sch.category}</div>

        <h2>1. Official Scholarship Details</h2>
        <table>
          <tr><td class="lbl">Financial Assistance</td><td>${sch.amount_display}</td></tr>
          <tr><td class="lbl">Opening Date</td><td>${sch.opening_date}</td></tr>
          <tr><td class="lbl">Student Deadline</td><td>${sch.deadline}</td></tr>
          <tr><td class="lbl">College Verification Deadline</td><td>${sch.college_verification_deadline || "N/A"}</td></tr>
          <tr><td class="lbl">Official Website</td><td>${sch.official_website}</td></tr>
          <tr><td class="lbl">Last Verified Date</td><td>${sch.last_verified_date}</td></tr>
        </table>

        <h2>2. Eligibility Rules &amp; Regulations</h2>
        <table>
          <tr><td class="lbl">State Eligibility</td><td>${sch.state_eligibility}</td></tr>
          <tr><td class="lbl">Education Level</td><td>${sch.education_level}</td></tr>
          <tr><td class="lbl">Course Eligibility</td><td>${sch.course_eligibility}</td></tr>
          <tr><td class="lbl">Minimum Academic %</td><td>${sch.min_percentage > 0 ? sch.min_percentage + "%" : "No minimum"}</td></tr>
          <tr><td class="lbl">Family Income Limit</td><td>${sch.income_limit > 0 ? "₹" + sch.income_limit.toLocaleString() : "No limit"}</td></tr>
          <tr><td class="lbl">Category Eligibility</td><td>${sch.category_eligibility}</td></tr>
          <tr><td class="lbl">Summary</td><td>${sch.eligibility_summary}</td></tr>
        </table>

        <h2>3. Required Documents</h2>
        <ul>${sch.required_documents.map(d => `<li>${d}</li>`).join("")}</ul>

        <h2>4. Application Instructions</h2>
        <pre>${sch.application_instructions}</pre>

        <script>window.onload = function() { window.print(); };</script>
      </body>
      </html>
    `);
    win.document.close();
  };
})(window);
