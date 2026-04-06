// ── API Status Check ────────────────────────────────────────
async function checkApiStatus() {
  const dot  = document.getElementById("status-dot");
  const text = document.getElementById("status-text");
  if (!dot) return;
  try {
    const r = await fetch("/api/health", { signal: AbortSignal.timeout(6000) });
    const d = await r.json();
    if (d.status === "ok") {
      dot.className  = "status-dot ok";
      text.textContent = `API Live · ${d.device?.toUpperCase() || "CPU"}`;
    } else if (d.status === "no_url") {
      dot.className  = "status-dot err";
      text.textContent = "Colab URL not set";
    } else {
      dot.className  = "status-dot err";
      text.textContent = "Colab offline";
    }
  } catch {
    dot.className  = "status-dot err";
    text.textContent = "API unreachable";
  }
}
checkApiStatus();
setInterval(checkApiStatus, 30000);

// ── Drag & Drop + Preview ───────────────────────────────────
const dropZone   = document.getElementById("drop-zone");
const fileInput  = document.getElementById("file-input");
const dzContent  = document.getElementById("dz-content");
const dzPreview  = document.getElementById("dz-preview");
const previewImg = document.getElementById("preview-img");
const previewName= document.getElementById("preview-name");
const clearBtn   = document.getElementById("clear-btn");

if (dropZone) {
  ["dragenter", "dragover"].forEach(e =>
    dropZone.addEventListener(e, ev => {
      ev.preventDefault();
      dropZone.classList.add("dragover");
    })
  );
  ["dragleave", "drop"].forEach(e =>
    dropZone.addEventListener(e, ev => {
      ev.preventDefault();
      dropZone.classList.remove("dragover");
    })
  );
  dropZone.addEventListener("drop", ev => {
    const file = ev.dataTransfer.files[0];
    if (file) {
      // Assign to input
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;
      showPreview(file);
    }
  });
  fileInput.addEventListener("change", () => {
    if (fileInput.files[0]) showPreview(fileInput.files[0]);
  });
}

function showPreview(file) {
  const reader = new FileReader();
  reader.onload = e => {
    previewImg.src = e.target.result;
    previewName.textContent = file.name;
    dzContent.style.display = "none";
    dzPreview.style.display = "block";
  };
  reader.readAsDataURL(file);
}

if (clearBtn) {
  clearBtn.addEventListener("click", e => {
    e.stopPropagation();
    fileInput.value = "";
    dzPreview.style.display = "none";
    dzContent.style.display = "block";
  });
}

// ── Loading State on Submit ─────────────────────────────────
const form      = document.getElementById("upload-form");
const btnText   = document.getElementById("btn-text");
const btnLoader = document.getElementById("btn-loader");
const submitBtn = document.getElementById("submit-btn");

if (form) {
  form.addEventListener("submit", e => {
    if (!fileInput?.files?.length) {
      e.preventDefault();
      alert("Please select an ultrasound image.");
      return;
    }
    if (btnText)   btnText.style.display   = "none";
    if (btnLoader) btnLoader.style.display = "inline";
    if (submitBtn) submitBtn.disabled      = true;
  });
}

// ── Animate metric bars on result page ─────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Trigger bar animations by resetting and reapplying width
  document.querySelectorAll(".metric-bar-fill").forEach(bar => {
    const target = bar.style.width;
    bar.style.width = "0";
    setTimeout(() => { bar.style.width = target; }, 200);
  });

  // Animate risk bar fill on result page
  const riskFill = document.querySelector(".risk-bar-fill");
  if (riskFill) {
    const target = riskFill.style.width;
    riskFill.style.width = "0";
    setTimeout(() => { riskFill.style.width = target; }, 300);
  }
});
