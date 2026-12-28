/* ============================================================
   LEAFLINE — front-end behaviour
   Sections: upload/dropzone, camera capture, submit-scan animation,
   result gauge draw, chat widget
   ============================================================ */

(function () {
  "use strict";

  /* ---------------- Upload dropzone ---------------- */
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const previewWrap = document.getElementById("previewWrap");
  const previewImg = document.getElementById("previewImg");
  const clearBtn = document.getElementById("clearBtn");
  const uploadForm = document.getElementById("uploadForm");
  const submitBtn = document.getElementById("submitBtn");
  const imageDataField = document.getElementById("imageDataField");
  const errorNote = document.getElementById("errorNote");
  const fileMeta = document.getElementById("fileMeta");

  function bytesToSize(bytes) {
    if (!bytes) return "";
    const kb = bytes / 1024;
    if (kb < 1024) return kb.toFixed(0) + " KB";
    return (kb / 1024).toFixed(1) + " MB";
  }

  function showPreview(src, meta) {
    previewImg.src = src;
    previewWrap.classList.add("active");
    dropzone.style.display = "none";
    if (submitBtn) submitBtn.disabled = false;
    if (fileMeta) fileMeta.textContent = meta || "";
    if (errorNote) errorNote.style.display = "none";
  }

  function resetUpload() {
    previewWrap.classList.remove("active", "scanning");
    dropzone.style.display = "flex";
    previewImg.src = "";
    if (fileInput) fileInput.value = "";
    if (imageDataField) imageDataField.value = "";
    if (submitBtn) submitBtn.disabled = true;
  }

  function handleFiles(files) {
    if (!files || !files.length) return;
    const file = files[0];
    if (!file.type.startsWith("image/")) {
      if (errorNote) {
        errorNote.textContent = "That file isn't an image. Choose a JPG or PNG of a leaf.";
        errorNote.style.display = "block";
      }
      return;
    }
    if (imageDataField) imageDataField.value = "";
    const reader = new FileReader();
    reader.onload = (e) => showPreview(e.target.result, `${file.name} · ${bytesToSize(file.size)}`);
    reader.readAsDataURL(file);
  }

  if (dropzone && fileInput) {
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); }
    });
    fileInput.addEventListener("change", (e) => handleFiles(e.target.files));

    ["dragenter", "dragover"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.add("drag"); })
    );
    ["dragleave", "drop"].forEach((evt) =>
      dropzone.addEventListener(evt, (e) => { e.preventDefault(); dropzone.classList.remove("drag"); })
    );
    dropzone.addEventListener("drop", (e) => {
      const dt = e.dataTransfer;
      if (dt && dt.files && dt.files.length) {
        fileInput.files = dt.files;
        handleFiles(dt.files);
      }
    });
  }

  if (clearBtn) clearBtn.addEventListener("click", (e) => { e.stopPropagation(); resetUpload(); });

  if (uploadForm) {
    uploadForm.addEventListener("submit", () => {
      previewWrap.classList.add("scanning");
      if (submitBtn) { submitBtn.disabled = true; submitBtn.textContent = "Reading leaf…"; }
    });
  }

  /* ---------------- Camera capture ---------------- */
  const cameraOpenBtn = document.getElementById("cameraOpenBtn");
  const cameraModal = document.getElementById("cameraModal");
  const cameraVideo = document.getElementById("cameraVideo");
  const cameraCanvas = document.getElementById("cameraCanvas");
  const cameraShotBtn = document.getElementById("cameraShotBtn");
  const cameraCancelBtn = document.getElementById("cameraCancelBtn");
  let cameraStream = null;

  async function openCamera() {
    if (!cameraModal) return;
    cameraModal.classList.add("open");
    try {
      cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
      cameraVideo.srcObject = cameraStream;
      cameraVideo.style.display = "block";
      cameraCanvas.style.display = "none";
    } catch (err) {
      if (errorNote) {
        errorNote.textContent = "Camera unavailable — check browser permissions, or upload a photo instead.";
        errorNote.style.display = "block";
      }
      closeCamera();
    }
  }

  function closeCamera() {
    if (cameraStream) {
      cameraStream.getTracks().forEach((t) => t.stop());
      cameraStream = null;
    }
    if (cameraModal) cameraModal.classList.remove("open");
  }

  function captureShot() {
    const w = cameraVideo.videoWidth, h = cameraVideo.videoHeight;
    cameraCanvas.width = w; cameraCanvas.height = h;
    const ctx = cameraCanvas.getContext("2d");
    ctx.drawImage(cameraVideo, 0, 0, w, h);
    const dataUrl = cameraCanvas.toDataURL("image/jpeg", 0.92);
    if (imageDataField) imageDataField.value = dataUrl;
    if (fileInput) fileInput.value = "";
    showPreview(dataUrl, "Captured just now");
    closeCamera();
  }

  if (cameraOpenBtn) cameraOpenBtn.addEventListener("click", openCamera);
  if (cameraCancelBtn) cameraCancelBtn.addEventListener("click", closeCamera);
  if (cameraShotBtn) cameraShotBtn.addEventListener("click", captureShot);

  /* ---------------- Result gauge (SVG arc) ---------------- */
  const gaugeEl = document.getElementById("confGauge");
  if (gaugeEl) {
    const pct = parseFloat(gaugeEl.dataset.pct || "0");
    const r = 42, cx = 50, cy = 50;
    const circumference = 2 * Math.PI * r * 0.75; // 3/4 circle
    const offset = circumference * (1 - pct / 100);
    const arc = gaugeEl.querySelector(".gauge-fg");
    if (arc) {
      arc.style.strokeDasharray = `${circumference} ${2 * Math.PI * r}`;
      arc.style.strokeDashoffset = circumference;
      requestAnimationFrame(() => {
        arc.style.transition = "stroke-dashoffset 1.1s cubic-bezier(.22,.7,.2,1)";
        arc.style.strokeDashoffset = offset;
      });
    }
  }

  /* ---------------- Chat widget ---------------- */
  const chatLauncher = document.getElementById("chatLauncher");
  const chatPanel = document.getElementById("chatPanel");
  const chatClose = document.getElementById("chatClose");
  const chatBody = document.getElementById("chatBody");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const chatSuggests = document.getElementById("chatSuggests");

  function addMsg(text, who, tag) {
    const div = document.createElement("div");
    div.className = "chat-msg " + who;
    if (tag) {
      const t = document.createElement("span");
      t.className = "tag";
      t.textContent = tag;
      div.appendChild(t);
    }
    const body = document.createElement("div");
    body.textContent = text;
    div.appendChild(body);
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
    return div;
  }

  function addTyping() {
    const div = document.createElement("div");
    div.className = "chat-msg bot";
    div.id = "typingBubble";
    div.innerHTML = '<span class="typing"><span></span><span></span><span></span></span>';
    chatBody.appendChild(div);
    chatBody.scrollTop = chatBody.scrollHeight;
  }
  function removeTyping() {
    const el = document.getElementById("typingBubble");
    if (el) el.remove();
  }

  async function askQuestion(question) {
    if (!question.trim()) return;
    addMsg(question, "user");
    chatInput.value = "";
    addTyping();
    try {
      const fd = new FormData();
      fd.append("question", question);
      const res = await fetch("/chat", { method: "POST", body: fd });
      const data = await res.json();
      removeTyping();
      addMsg(data.answer || "I couldn't find an answer for that.", "bot", "Field Guide");
    } catch (err) {
      removeTyping();
      addMsg("Couldn't reach the field guide right now — try again in a moment.", "bot", "Field Guide");
    }
  }

  if (chatLauncher && chatPanel) {
    chatLauncher.addEventListener("click", () => {
      chatPanel.classList.toggle("open");
      if (chatPanel.classList.contains("open")) chatInput.focus();
    });
  }
  if (chatClose) chatClose.addEventListener("click", () => chatPanel.classList.remove("open"));
  if (chatForm) {
    chatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      askQuestion(chatInput.value);
    });
  }
  if (chatSuggests) {
    chatSuggests.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => askQuestion(chip.dataset.q || chip.textContent));
    });
  }
})();
