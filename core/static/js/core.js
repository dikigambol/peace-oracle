(function () {
  function getOrCreateDeviceId() {
    let deviceId = "";
    try {
      deviceId = localStorage.getItem("zodiak_device_id") || "";
    } catch (e) {}
    if (!deviceId || deviceId.length < 8) {
      if (window.crypto && window.crypto.randomUUID) {
        deviceId = window.crypto.randomUUID();
      } else {
        deviceId =
          Date.now().toString(36) +
          "_" +
          Math.random().toString(36).substring(2, 10);
      }
      try {
        localStorage.setItem("zodiak_device_id", deviceId);
      } catch (e) {}
    }
    try {
      document.cookie = `_z_device_id=${deviceId}; path=/; max-age=31536000; SameSite=Lax`;
    } catch (e) {}
    return deviceId;
  }
  const deviceId = getOrCreateDeviceId();
  const originalFetch = window.fetch;
  window.fetch = function (url, options) {
    options = options || {};
    options.headers = options.headers || {};
    if (options.headers instanceof Headers) {
      if (!options.headers.has("X-Device-Id")) {
        options.headers.append("X-Device-Id", deviceId);
      }
    } else if (typeof options.headers === "object") {
      if (!options.headers["X-Device-Id"]) {
        options.headers["X-Device-Id"] = deviceId;
      }
    }
    return originalFetch.call(this, url, options);
  };
})();
const TOAST_ICONS = {
  quota: "fa-solid fa-lock",
  error: "fa-solid fa-triangle-exclamation",
  info: "fa-solid fa-circle-info",
};

window.showToast = function (message, variant) {
  if (!message) return;
  let toast = document.getElementById("ai-quota-toast");
  if (toast) toast.remove();
  toast = document.createElement("div");
  toast.id = "ai-quota-toast";
  const card = document.createElement("div");
  card.className = "ai-quota-toast-card";
  if (variant && variant !== "quota") {
    card.classList.add("toast-" + variant);
  }
  const icon = document.createElement("div");
  icon.className = "ai-quota-toast-icon";
  const lock = document.createElement("i");
  lock.className = TOAST_ICONS[variant] || TOAST_ICONS.quota;
  icon.appendChild(lock);
  const msg = document.createElement("div");
  msg.className = "ai-quota-toast-msg";
  msg.textContent = message;
  const close = document.createElement("button");
  close.type = "button";
  close.className = "ai-quota-toast-close";
  close.setAttribute("aria-label", "Tutup");
  close.textContent = "\u00d7";
  close.addEventListener("click", () => toast.remove());
  card.appendChild(icon);
  card.appendChild(msg);
  card.appendChild(close);
  toast.appendChild(card);
  document.body.appendChild(toast);
  setTimeout(() => {
    if (toast && toast.parentElement) {
      toast.remove();
    }
  }, 7000);
};

window.showAiQuotaToast = function (message) {
  window.showToast(message, "quota");
};

window.prefersReducedMotion = function () {
  return Boolean(
    window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
};

window.showErrorToast = function (message) {
  window.showToast(message || "Energi kosmiknya lagi terganggu. Coba lagi ya.", "error");
};

window.initDatePicker = function (selector, options) {
  const input = document.querySelector(selector);
  if (!input) return;
  if (typeof window.flatpickr !== "function") {
    input.removeAttribute("readonly");
    input.type = "date";
    if (options && typeof options.onChange === "function") {
      input.addEventListener("change", () => {
        options.onChange([], input.value);
      });
    }
    return;
  }
  window.flatpickr(input, options || {});
};

window.fetchJson = async function (url, options) {
  const res = await fetch(url, options);
  let payload = null;
  try {
    payload = await res.json();
  } catch (e) {
    throw new Error("Jawaban server tidak terbaca (status " + res.status + ").");
  }
  if (!res.ok) {
    throw new Error(
      (payload && payload.error) || "Server menolak permintaan (status " + res.status + ")."
    );
  }
  return payload;
};

window.setButtonLoading = function (button, isLoading, labelWhenLoading, disabledAfter) {
  if (!button) return;
  if (isLoading) {
    if (!button.dataset.idleHtml) {
      button.dataset.idleHtml = button.innerHTML;
    }
    button.disabled = true;
    button.classList.add("loading");
    button.innerHTML =
      '<i class="fa-solid fa-circle-notch fa-spin"></i> ' +
      (labelWhenLoading || "Membaca energi...");
  } else {
    button.disabled = Boolean(disabledAfter);
    button.classList.remove("loading");
    if (button.dataset.idleHtml) {
      button.innerHTML = button.dataset.idleHtml;
    }
  }
};

function initPageLoader() {
  const loader = document.getElementById("global-loader");
  if (!loader) return;
  const fill = loader.querySelector(".pl-fill");
  const percent = loader.querySelector(".pl-percent");
  const reduceMotion = window.prefersReducedMotion();
  const startedAt = performance.now();
  const pendingImages = Array.from(document.images).filter((img) => !img.complete);
  const totalAssets = pendingImages.length + 1;
  let settledAssets = 0;
  let pageLoaded = document.readyState === "complete";
  let shown = 0;
  let finished = false;

  const settle = () => {
    settledAssets += 1;
  };
  pendingImages.forEach((img) => {
    img.addEventListener("load", settle, { once: true });
    img.addEventListener("error", settle, { once: true });
  });
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(settle, settle);
  } else {
    settle();
  }

  const render = (value) => {
    const rounded = Math.round(value);
    if (fill) fill.style.transform = `scaleX(${value / 100})`;
    if (percent) percent.textContent = `${rounded}%`;
    loader.setAttribute("aria-valuenow", String(rounded));
  };
  const finish = (delay) => {
    finished = true;
    render(100);
    setTimeout(() => loader.classList.add("hidden"), delay);
  };
  const tick = (now) => {
    if (finished) return;
    let target = 100;
    if (!pageLoaded) {
      const timeFloor = 90 * (1 - Math.exp(-(now - startedAt) / 900));
      const assetProgress = 15 + 75 * (settledAssets / totalAssets);
      target = Math.min(90, Math.max(assetProgress, timeFloor));
    }
    const easing = reduceMotion ? 1 : pageLoaded ? 0.2 : 0.12;
    shown = Math.max(shown, shown + (target - shown) * easing);
    if (target === 100 && shown > 99.5) {
      finish(200);
      return;
    }
    render(shown);
    requestAnimationFrame(tick);
  };

  window.addEventListener("load", () => {
    pageLoaded = true;
  }, { once: true });
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) finish(0);
  });
  setTimeout(() => {
    pageLoaded = true;
  }, 8000);
  requestAnimationFrame(tick);
}

document.addEventListener("DOMContentLoaded", () => {
  initPageLoader();
  const modeSwitcherToggle = document.getElementById("mode-switcher-toggle");
  const modeSwitcherContainer = document.querySelector(
    ".mode-switcher-container",
  );
  if (modeSwitcherToggle && modeSwitcherContainer) {
    const setOpen = (open) => {
      modeSwitcherContainer.classList.toggle("active", open);
      modeSwitcherToggle.setAttribute("aria-expanded", String(open));
    };
    modeSwitcherToggle.addEventListener("click", (e) => {
      e.stopPropagation();
      setOpen(!modeSwitcherContainer.classList.contains("active"));
    });
    document.addEventListener("click", (e) => {
      if (!modeSwitcherContainer.contains(e.target)) setOpen(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key !== "Escape" || !modeSwitcherContainer.classList.contains("active")) return;
      setOpen(false);
      modeSwitcherToggle.focus();
    });
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const sky = document.querySelector(".co-sky");
  const canvas = document.getElementById("co-stars");
  const context = canvas && canvas.getContext("2d");
  if (!sky || !context) return;
  const astrolabe = sky.querySelector(".co-astrolabe");
  const spin = (running) => {
    if (!astrolabe || !astrolabe.pauseAnimations) return;
    if (running) astrolabe.unpauseAnimations();
    else astrolabe.pauseAnimations();
  };
  const isMobile = window.matchMedia("(max-width: 768px)").matches;
  const reducedMotion = window.prefersReducedMotion();
  const ratio = Math.min(window.devicePixelRatio || 1, 1.5);
  const palette = ["241, 230, 207", "226, 197, 130", "214, 164, 70", "255, 255, 255"];
  const stars = Array.from({ length: isMobile ? 80 : 160 }, () => {
    const bright = Math.random() < 0.08;
    return {
      x: Math.random(),
      y: Math.random(),
      size: bright ? 1.4 + Math.random() * 0.8 : 0.5 + Math.random() * 0.8,
      bright,
      color: palette[Math.floor(Math.random() * palette.length)],
      speed: 0.3 + Math.random() * 1.2,
      phase: Math.random() * Math.PI * 2,
      depth: 0.3 + Math.random() * 0.7,
    };
  });
  const pointer = { x: 0, y: 0 };
  const offset = { x: 0, y: 0 };
  let width = 0;
  let height = 0;
  let frame = 0;
  const resize = () => {
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
  };
  const draw = (time) => {
    context.clearRect(0, 0, width, height);
    stars.forEach((star) => {
      const glow = reducedMotion ? 0.75 : 0.35 + 0.65 * Math.abs(Math.sin(time * 0.0006 * star.speed + star.phase));
      const x = star.x * width - offset.x * 6 * star.depth;
      const y = star.y * height - offset.y * 6 * star.depth;
      context.fillStyle = `rgba(${star.color}, ${(glow * 0.85).toFixed(3)})`;
      context.beginPath();
      context.arc(x, y, star.size, 0, Math.PI * 2);
      context.fill();
      if (!star.bright) return;
      const reach = star.size * 5 * glow;
      context.strokeStyle = `rgba(${star.color}, ${(glow * 0.4).toFixed(3)})`;
      context.lineWidth = 0.6;
      context.beginPath();
      context.moveTo(x - reach, y);
      context.lineTo(x + reach, y);
      context.moveTo(x, y - reach);
      context.lineTo(x, y + reach);
      context.stroke();
    });
  };
  const loop = (time) => {
    offset.x += (pointer.x - offset.x) * 0.04;
    offset.y += (pointer.y - offset.y) * 0.04;
    draw(time);
    frame = requestAnimationFrame(loop);
  };
  resize();
  if (reducedMotion) {
    spin(false);
    if (astrolabe && astrolabe.setCurrentTime) astrolabe.setCurrentTime(0);
    draw(0);
    window.addEventListener("resize", () => {
      resize();
      draw(0);
    });
    return;
  }
  if (!isMobile) {
    document.addEventListener("mousemove", (event) => {
      pointer.x = (event.clientX / width) * 2 - 1;
      pointer.y = (event.clientY / height) * 2 - 1;
    });
  }
  window.addEventListener("resize", resize);
  document.addEventListener("visibilitychange", () => {
    cancelAnimationFrame(frame);
    spin(!document.hidden);
    if (!document.hidden) frame = requestAnimationFrame(loop);
  });
  frame = requestAnimationFrame(loop);
});

const ME_KEY = "peace_me";
const ME_FIELDS = { "birth-date": "date", "birth-time": "time", "birth-city": "city" };
const ME_PATTERNS = { date: /^\d{4}-\d{2}-\d{2}$/, time: /^\d{2}:\d{2}$/ };
const ME_CITY_MAX = 60;

function cleanMeValue(key, value) {
  const text = String(value || "").trim();
  if (key === "city") return text.slice(0, ME_CITY_MAX);
  return ME_PATTERNS[key].test(text) ? text : "";
}

function readMe() {
  try {
    const data = JSON.parse(localStorage.getItem(ME_KEY) || "{}");
    return data && typeof data === "object" ? data : {};
  } catch (e) {
    return {};
  }
}

window.PeaceMe = {
  get() {
    const data = readMe();
    const result = {};
    Object.values(ME_FIELDS).forEach((key) => {
      const value = cleanMeValue(key, data[key]);
      if (value) result[key] = value;
    });
    return result;
  },
  set(key, value) {
    const clean = cleanMeValue(key, value);
    if (!clean) return;
    const data = window.PeaceMe.get();
    data[key] = clean;
    try {
      localStorage.setItem(ME_KEY, JSON.stringify(data));
    } catch (e) {}
  },
  forget() {
    try {
      localStorage.removeItem(ME_KEY);
    } catch (e) {}
  },
};

const prefilledFields = new Set();
const prefillNotes = new Set();
let prefilling = false;

function fieldBound(input, name) {
  const value = input.getAttribute(name) || input.dataset[name] || "";
  return ME_PATTERNS.date.test(value) ? value : "";
}

function setFieldValue(input, value) {
  const picker = input._flatpickr;
  if (picker) {
    if (value) picker.setDate(value, true);
    else picker.clear();
    return;
  }
  input.value = value;
  input.dispatchEvent(new Event("input", { bubbles: true }));
  input.dispatchEvent(new Event("change", { bubbles: true }));
}

function dropPrefillNote(input) {
  const note = input.parentElement && input.parentElement.querySelector(":scope > .co-me-note");
  if (note) {
    note.remove();
    prefillNotes.delete(note);
  }
}

function forgetMe() {
  window.PeaceMe.forget();
  prefilling = true;
  prefilledFields.forEach((input) => setFieldValue(input, ""));
  prefilling = false;
  prefilledFields.clear();
  prefillNotes.forEach((note) => note.remove());
  prefillNotes.clear();
  window.showToast("Data lahir dihapus dari perangkat ini.", "info");
}

function addPrefillNote(input) {
  const note = document.createElement("p");
  note.className = "co-me-note";
  const text = document.createElement("span");
  text.textContent = "Diisi dari kunjungan sebelumnya ·";
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Lupakan";
  button.addEventListener("click", (event) => {
    event.preventDefault();
    forgetMe();
  });
  note.append(text, button);
  input.parentElement.appendChild(note);
  prefillNotes.add(note);
}

function prefillMe() {
  const me = window.PeaceMe.get();
  if (!Object.keys(me).length) return;
  prefilling = true;
  document.querySelectorAll("input[data-me]").forEach((input) => {
    const key = ME_FIELDS[input.dataset.me];
    const value = key && me[key];
    if (!value || input.value) return;
    if (key === "date") {
      const min = fieldBound(input, "min");
      const max = fieldBound(input, "max");
      if ((min && value < min) || (max && value > max)) return;
    }
    setFieldValue(input, value);
    if (!input.value) return;
    prefilledFields.add(input);
    if (key === "date") addPrefillNote(input);
  });
  prefilling = false;
}

document.addEventListener(
  "change",
  (event) => {
    const input = event.target;
    if (prefilling || !(input instanceof HTMLInputElement) || !input.dataset.me) return;
    const key = ME_FIELDS[input.dataset.me];
    if (!key) return;
    window.PeaceMe.set(key, input.value);
    if (prefilledFields.delete(input)) dropPrefillNote(input);
  },
  true
);

document.addEventListener("DOMContentLoaded", () => {
  setTimeout(prefillMe, 0);
});

const REVIEW_TEXT_MIN = 5;

function reviewStars(value) {
  const wrap = document.createElement("span");
  wrap.className = "co-stars";
  wrap.setAttribute("aria-hidden", "true");
  for (let i = 1; i <= 5; i += 1) {
    const star = document.createElement("i");
    star.className = (i <= value ? "fa-solid" : "fa-regular") + " fa-star";
    wrap.appendChild(star);
  }
  return wrap;
}

function reviewItem(review) {
  const item = document.createElement("li");
  item.className = "co-review-item";
  const meta = document.createElement("div");
  meta.className = "co-review-meta";
  const name = document.createElement("strong");
  name.textContent = review.name || "Anonim";
  const label = document.createElement("span");
  label.className = "co-sr";
  label.textContent = review.rating + " dari 5 bintang";
  meta.append(name, reviewStars(review.rating), label);
  const text = document.createElement("p");
  text.textContent = review.text;
  const date = document.createElement("time");
  date.textContent = review.date;
  item.append(meta, text, date);
  return item;
}

function renderReviewSummary(average, count) {
  const summary = document.querySelector("[data-review-summary]");
  if (!summary) return;
  const stars = summary.querySelector("[data-review-avg-stars]");
  const text = summary.querySelector("[data-review-summary-text]");
  if (stars) {
    stars.replaceChildren(reviewStars(Math.round(average)));
    stars.hidden = !count;
  }
  if (text) {
    text.textContent = count
      ? average.toFixed(1).replace(".", ",") + " dari 5 · " + count + " ulasan"
      : "Belum ada ulasan. Jadilah yang pertama!";
  }
}

function bindReviewForm(form) {
  const text = form.querySelector('[name="text"]');
  const name = form.querySelector('[name="name"]');
  const counter = form.querySelector("[data-review-count]");
  const button = form.querySelector('[type="submit"]');
  const list = document.querySelector("[data-review-list]");
  const empty = document.querySelector("[data-review-empty]");
  const syncCount = () => {
    if (counter) counter.textContent = text.value.length + "/" + text.maxLength;
  };
  text.addEventListener("input", syncCount);
  syncCount();
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const rating = form.querySelector('[name="rating"]:checked');
    if (!rating) {
      window.showToast("Pilih bintang dulu ya.", "info");
      return;
    }
    if (text.value.trim().length < REVIEW_TEXT_MIN) {
      window.showToast("Ulasan minimal " + REVIEW_TEXT_MIN + " karakter.", "info");
      text.focus();
      return;
    }
    window.setButtonLoading(button, true, "Mengirim...");
    try {
      const data = await window.fetchJson("/api/reviews", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rating: Number(rating.value), name: name.value, text: text.value }),
      });
      if (list) list.prepend(reviewItem(data.review));
      if (empty) empty.hidden = true;
      renderReviewSummary(data.average, data.count);
      form.reset();
      syncCount();
      window.showToast("Terima kasih atas ulasanmu!", "info");
    } catch (error) {
      window.showToast(error.message, "error");
    } finally {
      window.setButtonLoading(button, false);
    }
  });
}

function bindReviewMore(button) {
  const list = document.querySelector("[data-review-list]");
  button.addEventListener("click", async () => {
    window.setButtonLoading(button, true, "Memuat...");
    try {
      const data = await window.fetchJson("/api/reviews?before=" + encodeURIComponent(button.dataset.cursor || ""));
      data.items.forEach((review) => list.appendChild(reviewItem(review)));
      button.dataset.cursor = data.cursor || "";
      button.hidden = !data.cursor;
    } catch (error) {
      window.showToast(error.message, "error");
    } finally {
      window.setButtonLoading(button, false);
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-review-form]").forEach(bindReviewForm);
  document.querySelectorAll("[data-review-more]").forEach(bindReviewMore);
});
