async function toggleSaveScholarship(schId, btn) {
  try {
    const res = await fetch(`/api/save/${schId}`, { method: "POST" });
    if (res.status === 401 || res.redirected) {
      window.location.href = "/login";
      return;
    }
    const data = await res.json();
    if (data.saved) {
      btn.textContent = "Saved ✓";
      btn.classList.remove("btn-outline");
      btn.classList.add("btn-secondary");
    } else {
      btn.textContent = "Save Scholarship";
      btn.classList.remove("btn-secondary");
      btn.classList.add("btn-outline");
    }
  } catch (err) {
    console.error("Save failed", err);
  }
}

async function toggleChecklistDoc(schId, docName, checkbox) {
  try {
    const res = await fetch("/api/checklist/toggle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        scholarship_id: schId,
        doc_name: docName,
        is_available: checkbox.checked,
      }),
    });
    const data = await res.json();
    if (data.ok) {
      const pctEl = document.getElementById(`pct-${schId}`);
      const barEl = document.getElementById(`bar-${schId}`);
      const countEl = document.getElementById(`count-${schId}`);
      if (pctEl) pctEl.textContent = `${data.pct}%`;
      if (barEl) barEl.style.width = `${data.pct}%`;
      if (countEl) {
        countEl.textContent = `${data.available_count} available • ${data.missing_count} missing`;
      }
    }
  } catch (err) {
    console.error("Checklist update failed", err);
  }
}

function fillDemoLogin(email, password) {
  const emailInput = document.getElementById("login-email");
  const passInput = document.getElementById("login-password");
  if (emailInput && passInput) {
    emailInput.value = email;
    passInput.value = password;
  }
}
