const $ = (id) => document.getElementById(id);
let currentArt = "";
let animationTimer = null;
let animationFrames = [];
let frameIndex = 0;

function setStatus(message) { $("connection").textContent = message; }
function setError(message = "") { $("error").textContent = message; }
function displayArt(art, type, details = "") {
  currentArt = art || "";
  $("placeholder").classList.toggle("hidden", Boolean(currentArt));
  $("output").classList.toggle("hidden", !currentArt);
  $("output").textContent = currentArt;
  $("outputType").textContent = type;
  $("dimensions").textContent = details || (currentArt ? currentArt.split("\n").length + " ROWS" : "NO OUTPUT DATA");
  $("copyOutput").disabled = !currentArt;
  $("saveOutput").disabled = !currentArt;
}
async function requestJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}
function setBusy(button, busy, label) {
  button.disabled = busy;
  if (busy) {
    button.dataset.original = button.textContent;
    button.textContent = label || "Processing...";
  } else {
    button.textContent = button.dataset.original || button.textContent;
  }
}

document.querySelectorAll(".tab").forEach((button) => {
  button.addEventListener("click", () => {
    stopAnimation();
    document.querySelectorAll(".tab").forEach((tab) => {
      const active = tab === button;
      tab.classList.toggle("active", active);
      tab.setAttribute("aria-selected", String(active));
    });
    ["image", "banner", "animation"].forEach((name) => {
      $(name + "Panel").classList.toggle("hidden", name !== button.dataset.tab);
    });
    setError("");
  });
});

$("width").addEventListener("input", () => $("widthValue").textContent = $("width").value + " columns");
$("fps").addEventListener("input", () => $("fpsValue").textContent = $("fps").value + " FPS");
$("imageFile").addEventListener("change", () => {
  const file = $("imageFile").files[0];
  $("fileName").textContent = file ? file.name : "No image selected";
  setError("");
});

const dropZone = $("dropZone");
["dragenter", "dragover"].forEach((eventName) => dropZone.addEventListener(eventName, (event) => {
  event.preventDefault();
  dropZone.classList.add("drag");
}));
["dragleave", "drop"].forEach((eventName) => dropZone.addEventListener(eventName, (event) => {
  event.preventDefault();
  dropZone.classList.remove("drag");
}));
dropZone.addEventListener("drop", (event) => {
  const file = event.dataTransfer.files[0];
  if (file) {
    const transfer = new DataTransfer();
    transfer.items.add(file);
    $("imageFile").files = transfer.files;
    $("imageFile").dispatchEvent(new Event("change"));
  }
});

$("convertImage").addEventListener("click", async () => {
  const button = $("convertImage");
  const file = $("imageFile").files[0];
  setError("");
  if (!file) { setError("Select an image file first."); return; }
  if (!file.type.startsWith("image/")) { setError("The selected file is not an image."); return; }
  if (file.size > 9 * 1024 * 1024) { setError("Image is too large. Maximum size is 9 MB."); return; }
  setBusy(button, true, "Converting...");
  try {
    const dataUrl = await new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(new Error("Could not read image file."));
      reader.readAsDataURL(file);
    });
    const result = await requestJson("/api/image", {
      dataUrl, width: Number($("width").value), invert: $("invert").checked
    });
    displayArt(result.art, "IMAGE → ASCII",
      result.source.width + " × " + result.source.height + " PX · " +
      result.art.split("\n")[0].length + " COLUMNS · " + result.art.split("\n").length + " ROWS");
  } catch (error) {
    setError(error.message);
  } finally {
    setBusy(button, false);
  }
});

$("generateBanner").addEventListener("click", async () => {
  const button = $("generateBanner");
  setError("");
  setBusy(button, true, "Generating...");
  try {
    const result = await requestJson("/api/banner", {
      text: $("bannerText").value, font: $("bannerFont").value
    });
    displayArt(result.art, "TEXT → BANNER");
  } catch (error) {
    setError(error.message);
  } finally {
    setBusy(button, false);
  }
});

function stopAnimation() {
  if (animationTimer) clearInterval(animationTimer);
  animationTimer = null;
}
function drawAnimationFrame() {
  if (!animationFrames.length) return;
  const frame = animationFrames[frameIndex];
  displayArt(frame.art, "FRAME ANIMATION", frame.name + " · " + (frameIndex + 1) + " / " + animationFrames.length);
  frameIndex += 1;
  if (frameIndex >= animationFrames.length) {
    if ($("loop").checked) frameIndex = 0;
    else stopAnimation();
  }
}
$("playAnimation").addEventListener("click", async () => {
  setError("");
  stopAnimation();
  try {
    if (!animationFrames.length) {
      const response = await fetch("/api/frames");
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not load animation frames.");
      animationFrames = data.frames || [];
    }
    if (!animationFrames.length) throw new Error("No animation frames found.");
    frameIndex = 0;
    drawAnimationFrame();
    animationTimer = setInterval(drawAnimationFrame, 1000 / Number($("fps").value));
  } catch (error) {
    setError(error.message);
  }
});
$("stopAnimation").addEventListener("click", stopAnimation);

$("copyOutput").addEventListener("click", async () => {
  if (!currentArt) return;
  try {
    await navigator.clipboard.writeText(currentArt);
    setStatus("COPIED TO CLIPBOARD");
  } catch {
    setError("Clipboard access is unavailable in this browser context.");
  }
});
$("saveOutput").addEventListener("click", () => {
  if (!currentArt) return;
  const blob = new Blob([currentArt + "\n"], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "velox-ascii-output.txt";
  anchor.click();
  URL.revokeObjectURL(url);
});

fetch("/api/health").then((response) => {
  if (!response.ok) throw new Error("Backend unavailable");
  return response.json();
}).then(() => setStatus("PYTHON BACKEND CONNECTED"))
  .catch(() => setStatus("BACKEND CONNECTION ERROR"));
