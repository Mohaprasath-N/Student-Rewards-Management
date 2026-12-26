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
})(window);
