document.addEventListener("DOMContentLoaded", () => {
  const Zodiak = window.Zodiak;
  const escapeHtml = (value) =>
    String(value ?? "").replace(
      /[&<>"']/g,
      (ch) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[ch],
    );
  const ROMAN_STEPS = [
    [10, "X"],
    [9, "IX"],
    [5, "V"],
    [4, "IV"],
    [1, "I"],
  ];
  const toRoman = (number) => {
    let rest = number;
    return ROMAN_STEPS.reduce((text, [value, symbol]) => {
      while (rest >= value) {
        text += symbol;
        rest -= value;
      }
      return text;
    }, "");
  };
  const btnCalc = document.getElementById("btn-calculate-compatibility-large");
  const quickViz = document.getElementById("quick-viz");
  const resultCircle = document.getElementById("result-svg-circle-large");
  const resultStatus = document.getElementById("result-status-large");
  const instructionPanel = document.getElementById("comp-details-instruction");
  const contentPanel = document.getElementById("comp-details-content");
  const badgeOne = document.getElementById("comp-badge-one");
  const badgeTwo = document.getElementById("comp-badge-two");
  const narrativeText = document.getElementById("comp-narrative");
  const loveBar = document.getElementById("param-love-bar");
  const commBar = document.getElementById("param-comm-bar");
  const trustBar = document.getElementById("param-trust-bar");
  const futureBar = document.getElementById("param-future-bar");
  const lovePercent = document.getElementById("param-love-percent");
  const commPercent = document.getElementById("param-comm-percent");
  const trustPercent = document.getElementById("param-trust-percent");
  const futurePercent = document.getElementById("param-future-percent");
  const strengthsList = document.getElementById("comp-strengths-list");
  const challengesList = document.getElementById("comp-challenges-list");
  const synastryList = document.getElementById("comp-synastry-list");
  const synastryValue = (key, field) => {
    const input = document.getElementById(`syn-${key}-${field}`);
    return input ? input.value : "";
  };
  const synastryEntry = (key) => ({
    date: synastryValue(key, "date"),
    time: synastryValue(key, "time"),
    city: synastryValue(key, "city"),
  });
  const modePills = document.querySelectorAll(".relation-pill");
  let currentMode = "romance";
  let lastFetchedData = null;
  modePills.forEach((pill) => {
    pill.addEventListener("click", () => {
      modePills.forEach((p) => p.classList.remove("active"));
      pill.classList.add("active");
      currentMode = pill.getAttribute("data-mode") || "romance";
      if (lastFetchedData) {
        renderSelectedMode(lastFetchedData, currentMode);
      }
    });
  });
  if (btnCalc) {
    btnCalc.addEventListener("click", async () => {
      const signOne = document.getElementById("sign-one-select-large").value;
      const signTwo = document.getElementById("sign-two-select-large").value;
      const dateOne = synastryValue("a", "date");
      const dateTwo = synastryValue("b", "date");
      if (dateTwo && !dateOne) {
        window.showErrorToast("Isi tanggal lahir kedua orang untuk menghitung sinastri.");
        return;
      }
      const useSynastry = Boolean(dateOne && dateTwo);
      if (!useSynastry && (!signOne || !signTwo)) {
        window.showErrorToast("Harap pilih kedua zodiak terlebih dahulu.");
        return;
      }
      const loaderPanel = document.getElementById("comp-details-loader");
      if (quickViz) quickViz.classList.add("hidden");
      if (Zodiak && Zodiak.showLoading) {
        Zodiak.showLoading({ instruction: instructionPanel, content: contentPanel, loader: loaderPanel });
      } else {
        if (instructionPanel) instructionPanel.classList.add("hidden");
        if (contentPanel) contentPanel.classList.add("hidden");
        if (loaderPanel) loaderPanel.classList.remove("hidden");
      }
      window.setButtonLoading(btnCalc, true, "Menghitung");
      try {
        const data = useSynastry
          ? await window.fetchJson("/api/zodiak/synastry", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ a: synastryEntry("a"), b: synastryEntry("b") }),
            })
          : await window.fetchJson(`/api/zodiak/compatibility/${signOne}/${signTwo}`);
        lastFetchedData = data;
        setTimeout(() => {
          if (loaderPanel) loaderPanel.classList.add("hidden");
          displayCompatibilityDetails(data);
          if (data.modes && Zodiak && Zodiak.notifyQuota) Zodiak.notifyQuota(data.modes.ai_notice);
          window.setButtonLoading(btnCalc, false);
        }, 300);
      } catch (err) {
        if (loaderPanel) loaderPanel.classList.add("hidden");
        if (instructionPanel) instructionPanel.classList.remove("hidden");
        window.setButtonLoading(btnCalc, false);
        window.showErrorToast(useSynastry ? err.message : "Gagal memuat analisis kecocokan. Silakan coba lagi.");
      }
    });
  }
  function displayCompatibilityDetails(data) {
    if (quickViz) quickViz.classList.remove("hidden");
    if (instructionPanel) instructionPanel.classList.add("hidden");
    if (contentPanel) contentPanel.classList.remove("hidden");
    if (Zodiak && Zodiak.setElementBadge) {
      Zodiak.setElementBadge(badgeOne, data.element_one, "element-badge", "fire");
      Zodiak.setElementBadge(badgeTwo, data.element_two, "element-badge", "water");
    }
    if (synastryList) {
      const aspects = data.synastry || [];
      Zodiak.fillList(synastryList, aspects);
      synastryList.classList.toggle("hidden", !aspects.length);
    }
    renderSelectedMode(data, currentMode);
  }
  function renderSelectedMode(data, mode) {
    const modeInfo =
      data.modes && data.modes[mode]
        ? data.modes[mode]
        : {
            score: data.score || 75,
            status: data.status || "Harmonis",
            summary: data.narrative || "",
            strengths: data.strengths || [],
            challenges: data.challenges || [],
            metrics: {
              love: data.love || 80,
              comm: data.communication || 80,
              trust: data.trust || 80,
              future: data.future || 80,
            },
          };
    const score = modeInfo.score;
    if (resultCircle) {
      const circumference = 251.2;
      resultCircle.style.strokeDasharray = circumference;
      resultCircle.style.strokeDashoffset = circumference;
      setTimeout(() => {
        const offsetValue = circumference - (circumference * score) / 100;
        resultCircle.style.strokeDashoffset = offsetValue;
        if (score >= 85) {
          resultCircle.style.stroke = "#c5a059";
        } else if (score >= 70) {
          resultCircle.style.stroke = "#e6ca65";
        } else if (score >= 55) {
          resultCircle.style.stroke = "#b45309";
        } else {
          resultCircle.style.stroke = "#881337";
        }
      }, 50);
    }
    if (Zodiak && Zodiak.animateCount) {
      Zodiak.animateCount("result-percentage-large", score);
    } else {
      const pct = document.getElementById("result-percentage-large");
      if (pct) pct.innerText = `${score}%`;
    }
    if (resultStatus) resultStatus.innerText = modeInfo.status;
    if (narrativeText) narrativeText.innerText = modeInfo.summary;
    const metrics = modeInfo.metrics || {
      love: 80,
      comm: 80,
      trust: 80,
      future: 80,
    };
    if (lovePercent) lovePercent.innerText = `${metrics.love}%`;
    if (commPercent) commPercent.innerText = `${metrics.comm}%`;
    if (trustPercent) trustPercent.innerText = `${metrics.trust}%`;
    if (futurePercent) futurePercent.innerText = `${metrics.future}%`;
    setTimeout(() => {
      if (loveBar) loveBar.style.width = `${metrics.love}%`;
      if (commBar) commBar.style.width = `${metrics.comm}%`;
      if (trustBar) trustBar.style.width = `${metrics.trust}%`;
      if (futureBar) futureBar.style.width = `${metrics.future}%`;
    }, 150);
    if (Zodiak && Zodiak.fillList) {
      Zodiak.fillList(strengthsList, modeInfo.strengths);
      Zodiak.fillList(challengesList, modeInfo.challenges);
    }
  }
  const tabBtnStandard = document.getElementById("tab-btn-standard");
  const tabBtnQuiz = document.getElementById("tab-btn-quiz");
  const standardSection = document.getElementById(
    "standard-compatibility-section",
  );
  const quizSection = document.getElementById("quiz-room-section");
  if (tabBtnStandard && tabBtnQuiz) {
    tabBtnStandard.addEventListener("click", () => {
      tabBtnStandard.classList.add("active");
      tabBtnQuiz.classList.remove("active");
      if (standardSection) standardSection.classList.remove("hidden");
      if (quizSection) quizSection.classList.add("hidden");
    });
    tabBtnQuiz.addEventListener("click", () => {
      tabBtnQuiz.classList.add("active");
      tabBtnStandard.classList.remove("active");
      if (quizSection) quizSection.classList.remove("hidden");
      if (standardSection) standardSection.classList.add("hidden");
    });
  }
  let quizQuestions = [];
  let currentQuizIndex = 0;
  let quizUserAnswers = [];
  let isJoinMode = false;
  let currentRole = "host";
  let currentRoomCode = "";
  let currentShareUrl = "";
  let pollingInterval = null;
  const btnModeCreate = document.getElementById("btn-mode-create");
  const btnModeJoin = document.getElementById("btn-mode-join");
  const fieldRoomCode = document.getElementById("field-room-code");
  const inputRoomCode = document.getElementById("quiz-input-room-code");
  const inputName = document.getElementById("quiz-input-name");
  const selectSign = document.getElementById("quiz-select-sign");
  const btnStartQuiz = document.getElementById("btn-start-quiz");
  const stepInit = document.getElementById("quiz-step-init");
  const stepQuestions = document.getElementById("quiz-step-questions");
  const stepLoader = document.getElementById("quiz-step-loader");
  const stepWaiting = document.getElementById("quiz-step-waiting");
  const stepResult = document.getElementById("quiz-step-result");
  function showQuizLoader(message) {
    showQuizStep(stepLoader);
    const loaderDesc = document.getElementById("quiz-loader-desc");
    if (loaderDesc) loaderDesc.innerText = message;
  }
  function showQuizStep(targetStep) {
    [stepInit, stepQuestions, stepLoader, stepWaiting, stepResult].forEach(
      (s) => {
        if (s) s.classList.add("hidden");
      },
    );
    if (targetStep) targetStep.classList.remove("hidden");
  }
  if (btnModeCreate && btnModeJoin) {
    btnModeCreate.addEventListener("click", () => {
      isJoinMode = false;
      btnModeCreate.classList.add("active");
      btnModeJoin.classList.remove("active");
      if (fieldRoomCode) fieldRoomCode.classList.add("hidden");
    });
    btnModeJoin.addEventListener("click", () => {
      isJoinMode = true;
      btnModeJoin.classList.add("active");
      btnModeCreate.classList.remove("active");
      if (fieldRoomCode) fieldRoomCode.classList.remove("hidden");
    });
  }
  async function loadQuizQuestions() {
    try {
      const res = await fetch("/api/zodiak/quiz/questions");
      if (res.ok) {
        const data = await res.json();
        quizQuestions = data.questions || [];
      }
    } catch (e) {
      console.error("Gagal mengambil pertanyaan quiz:", e);
    }
  }
  loadQuizQuestions();
  if (btnStartQuiz) {
    btnStartQuiz.addEventListener("click", async () => {
      const name = inputName ? inputName.value.trim() : "";
      const sign = selectSign ? selectSign.value : "";
      if (!name || !sign) {
        window.showErrorToast("Harap isi Nama dan Zodiak Anda terlebih dahulu.");
        return;
      }
      window.setButtonLoading(btnStartQuiz, true, "Memproses...");
      if (!isJoinMode) {
        try {
          const data = await window.fetchJson("/api/zodiak/quiz/create_room", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ host_name: name, host_sign: sign }),
          });
          currentRoomCode = data.room_code;
          currentShareUrl = data.share_url;
          currentRole = "host";
          setupShareButtons(currentShareUrl, name, sign);
          const displayCode = document.getElementById("display-room-code");
          if (displayCode) displayCode.innerText = currentRoomCode;
        } catch (err) {
          window.showErrorToast("Gagal membuat room. Silakan coba lagi.");
          window.setButtonLoading(btnStartQuiz, false);
          return;
        }
      } else {
        const code = inputRoomCode
          ? inputRoomCode.value.trim().toUpperCase()
          : "";
        if (!code || code.length < 5) {
          window.showErrorToast("Harap masukkan Kode Room pasangan yang valid (Contoh: ZD-8X92KM).");
          window.setButtonLoading(btnStartQuiz, false);
          return;
        }
        currentRoomCode = code;
        currentRole = "partner";
        try {
          const resData = await window.fetchJson("/api/zodiak/quiz/join_room", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              room_code: currentRoomCode,
              partner_name: name,
              partner_sign: sign,
            }),
          });
          if (resData.status === "completed") {
            showQuizLoader("✨ Kode Room ini telah selesai! Memuat hasil analisis kecocokan kalian...");
            setTimeout(() => {
              renderQuizResult(resData);
              window.setButtonLoading(btnStartQuiz, false);
            }, 600);
            return;
          }
        } catch (err) {
          window.showErrorToast("Kode Room tidak ditemukan. Pastikan kode room pasangan benar.");
          window.setButtonLoading(btnStartQuiz, false);
          return;
        }
      }
      window.setButtonLoading(btnStartQuiz, false);
      currentQuizIndex = 0;
      quizUserAnswers = new Array(quizQuestions.length).fill(null);
      showQuizStep(stepQuestions);
      renderQuestion(currentQuizIndex);
    });
  }
  function renderQuestion(index) {
    if (!quizQuestions || quizQuestions.length === 0) return;
    const q = quizQuestions[index];
    const catBadge = document.getElementById("quiz-cat-badge");
    const qNum = document.getElementById("quiz-q-num");
    const qFill = document.getElementById("quiz-progress-fill");
    const qText = document.getElementById("quiz-q-text");
    const optionsContainer = document.getElementById("quiz-options-container");
    const btnPrev = document.getElementById("btn-quiz-prev");
    const btnNext = document.getElementById("btn-quiz-next");
    if (catBadge) catBadge.innerText = q.category;
    if (qNum) qNum.innerText = index + 1;
    if (qFill)
      qFill.style.width = `${((index + 1) / quizQuestions.length) * 100}%`;
    if (qText) qText.innerText = q.question;
    if (optionsContainer) {
      optionsContainer.innerHTML = "";
      q.options.forEach((optText, optIdx) => {
        const btnOpt = document.createElement("button");
        btnOpt.type = "button";
        btnOpt.className = "quiz-option-btn";
        if (quizUserAnswers[index] === optIdx) {
          btnOpt.classList.add("selected");
        }
        btnOpt.innerHTML = `
                    <span class="quiz-option-letter">${String.fromCharCode(65 + optIdx)}</span>
                    <span class="quiz-option-text">${optText}</span>
                `;
        btnOpt.addEventListener("click", () => {
          document
            .querySelectorAll(".quiz-option-btn")
            .forEach((b) => b.classList.remove("selected"));
          btnOpt.classList.add("selected");
          quizUserAnswers[index] = optIdx;
          if (btnNext) btnNext.disabled = false;
        });
        optionsContainer.appendChild(btnOpt);
      });
    }
    if (btnPrev) {
      if (index > 0) btnPrev.classList.remove("hidden");
      else btnPrev.classList.add("hidden");
    }
    if (btnNext) {
      btnNext.disabled = quizUserAnswers[index] === null;
      if (index === quizQuestions.length - 1) {
        btnNext.innerHTML = 'Simpan <i class="fa-solid fa-check-circle"></i>';
      } else {
        btnNext.innerHTML = 'Lanjut <i class="fa-solid fa-arrow-right"></i>';
      }
    }
  }
  const btnNext = document.getElementById("btn-quiz-next");
  const btnPrev = document.getElementById("btn-quiz-prev");
  if (btnNext) {
    btnNext.addEventListener("click", async () => {
      if (currentQuizIndex < quizQuestions.length - 1) {
        currentQuizIndex++;
        renderQuestion(currentQuizIndex);
      } else {
        await submitQuizForm();
      }
    });
  }
  if (btnPrev) {
    btnPrev.addEventListener("click", () => {
      if (currentQuizIndex > 0) {
        currentQuizIndex--;
        renderQuestion(currentQuizIndex);
      }
    });
  }
  async function submitQuizForm() {
    showQuizLoader("Mohon tunggu sebentar, 10 jawabanmu sedang disimpan & disinkronkan ke room pasangan... ✨");
    try {
      const data = await window.fetchJson("/api/zodiak/quiz/submit_answers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          room_code: currentRoomCode,
          role: currentRole,
          answers: quizUserAnswers,
        }),
      });
      if (data.status === "completed") {
        showQuizLoader("✨ Kedua pasangan telah selesai! AI sedang menyusun analisis chemistry kecocokan kalian...");
        setTimeout(() => {
          renderQuizResult(data);
        }, 800);
      } else {
        setTimeout(() => {
          showQuizStep(stepWaiting);
          const displayCode = document.getElementById("display-room-code");
          if (displayCode) displayCode.innerText = currentRoomCode;
          const pollingText = document.getElementById("polling-text");
          if (pollingText)
            pollingText.innerText =
              "Jawaban 10 pertanyaanmu telah tersimpan! Menunggu pasanganmu selesai...";
          startPollingForPartner();
        }, 600);
      }
    } catch (err) {
      showQuizStep(stepQuestions);
      window.showErrorToast("Gagal menyimpan jawaban. Silakan coba lagi.");
    }
  }
  function startPollingForPartner() {
    if (pollingInterval) clearInterval(pollingInterval);
    pollingInterval = setInterval(async () => {
      try {
        const res = await fetch(`/api/zodiak/quiz/room/${currentRoomCode}`);
        if (res.ok) {
          const data = await res.json();
          if (data.status === "completed") {
            clearInterval(pollingInterval);
            showQuizLoader("✨ Pasanganmu baru saja selesai menjawab! Memuat hasil kecocokan kalian...");
            setTimeout(() => {
              renderQuizResult(data);
            }, 700);
          }
        }
      } catch (e) {}
    }, 2000);
  }
  function setupShareButtons(shareUrl, hostName, hostSign) {
    const btnWa = document.getElementById("btn-copy-wa-link");
    const btnCopy = document.getElementById("btn-copy-link-only");
    const waText = encodeURIComponent(
      `✨ *Tantangan Quiz Kecocokan Partner Zodiak* ✨\n\nHalo! ${hostName} (${hostSign.toUpperCase()}) mengundangmu main 10 Pertanyaan Partner nih!\n\nYuk ikutan jawab 10 pertanyaan kecocokan hubungan kalian & liat hasil analisisnya di sini:\n${shareUrl}`,
    );
    if (btnWa) {
      btnWa.onclick = () => {
        window.open(`https://api.whatsapp.com/send?text=${waText}`, "_blank");
      };
    }
    if (btnCopy) {
      btnCopy.onclick = () => {
        navigator.clipboard.writeText(shareUrl);
        window.showToast("Link Room berhasil disalin! Silakan bagikan ke pasangan Anda.", "info");
      };
    }
  }
  function renderQuizResult(data) {
    showQuizStep(stepResult);
    const coupleNames = document.getElementById("res-couple-names");
    const headline = document.getElementById("res-ai-headline");
    const verdict = document.getElementById("res-ai-verdict");
    const strengths = document.getElementById("res-ai-strengths");
    const challenge = document.getElementById("res-ai-challenge");
    const tip = document.getElementById("res-ai-tip");
    const quizScoreCircle = document.getElementById("circle-quiz-score");
    const zodiacScoreCircle = document.getElementById("circle-zodiac-score");
    const breakdownList = document.getElementById("res-breakdown-list");
    const hSignName = (data.host_sign || "Aries").toUpperCase();
    const pSignName = (data.partner_sign || "Taurus").toUpperCase();
    if (coupleNames)
      coupleNames.innerText = `${data.host_name} (${hSignName}) & ${data.partner_name} (${pSignName})`;
    const ai = data.ai_result || {};
    if (headline)
      headline.innerText =
        ai.vibe_headline || "Dinamika Pasangan Kosmik Yang Seru!";
    if (verdict)
      verdict.innerText =
        ai.verdict || "Kalian punya keselarasan karakter yang unik.";
    if (strengths)
      strengths.innerText =
        ai.strengths || "Kalian saling melengkapi satu sama lain.";
    if (challenge)
      challenge.innerText =
        ai.challenge || "Perbedaan sudut pandang bisa jadi bumbu hubungan.";
    if (tip)
      tip.innerText =
        ai.couple_tip || "Terus pertahankan komunikasi yang hangat!";
    const maxDash = 251.2;
    const qScore = data.match_score || 75;
    const zScore = data.zodiac_score || 80;
    if (quizScoreCircle)
      quizScoreCircle.style.strokeDashoffset =
        maxDash - (maxDash * qScore) / 100;
    if (zodiacScoreCircle)
      zodiacScoreCircle.style.strokeDashoffset =
        maxDash - (maxDash * zScore) / 100;
    if (Zodiak && Zodiak.animateCount) {
      Zodiak.animateCount("res-quiz-percent", qScore);
      Zodiak.animateCount("res-zodiac-percent", zScore);
    } else {
      const qEl = document.getElementById("res-quiz-percent");
      if (qEl) qEl.innerText = `${qScore}%`;
      const zEl = document.getElementById("res-zodiac-percent");
      if (zEl) zEl.innerText = `${zScore}%`;
    }
    if (breakdownList && data.breakdown) {
      breakdownList.innerHTML = "";
      const items = data.breakdown;
      const matched = items.filter((item) => item.is_match).length;
      const tally = document.createElement("div");
      tally.className = "breakdown-tally";
      tally.innerHTML = `
                    <span class="breakdown-pips" aria-hidden="true">${items
                      .map((item) => `<i class="${item.is_match ? "on" : ""}"></i>`)
                      .join("")}</span>
                    <span class="breakdown-tally-text">${matched} dari ${items.length} jawaban sehati</span>
                `;
      breakdownList.appendChild(tally);
      items.forEach((item, idx) => {
        const row = document.createElement("article");
        row.className = `breakdown-item ${item.is_match ? "match" : "unique"}`;
        row.style.setProperty("--i", idx);
        const answers = item.is_match
          ? `
                        <div class="ans-box ans-shared">
                            <span class="ans-user">${escapeHtml(data.host_name)} &amp; ${escapeHtml(data.partner_name)}</span>
                            <span class="ans-text">${escapeHtml(item.host_answer)}</span>
                        </div>`
          : `
                        <div class="ans-box host">
                            <span class="ans-user">${escapeHtml(data.host_name)}</span>
                            <span class="ans-text">${escapeHtml(item.host_answer)}</span>
                        </div>
                        <span class="ans-divider" aria-hidden="true"></span>
                        <div class="ans-box partner">
                            <span class="ans-user">${escapeHtml(data.partner_name)}</span>
                            <span class="ans-text">${escapeHtml(item.partner_answer)}</span>
                        </div>`;
        row.innerHTML = `
                    <header class="breakdown-item-header">
                        <span class="breakdown-q-num" aria-label="Pertanyaan ${idx + 1}">${toRoman(idx + 1)}</span>
                        <span class="breakdown-q-cat">${escapeHtml(item.category)}</span>
                        <span class="breakdown-status-badge ${item.is_match ? "match" : "unique"}">
                            ${item.is_match ? "✦ Sehati" : "☾ Beda Pilihan"}
                        </span>
                    </header>
                    <p class="breakdown-q-title">${escapeHtml(item.question)}</p>
                    <div class="breakdown-answers-grid${item.is_match ? " shared" : ""}">${answers}
                    </div>
                `;
        breakdownList.appendChild(row);
      });
    }
    const btnShareWa = document.getElementById("btn-share-result-wa");
    const btnReset = document.getElementById("btn-reset-quiz");
    if (btnShareWa) {
      const currentUrl = `${window.location.origin}/zodiak/kecocokan?room=${data.room_code}`;
      const resWaText = encodeURIComponent(
        `💖 *Hasil Quiz Kecocokan Partner Zodiak* 💖\n\n*${data.host_name}* (${hSignName}) & *${data.partner_name}* (${pSignName})\n\n🎯 Skor Kembaran Quiz: *${qScore}%*\n✨ Skor Zodiak: *${zScore}%*\n\n"${ai.vibe_headline || "Chemistry Kosmik Yang Manis!"}"\n\nLihat detail analisis kecocokan lengkap kami di sini:\n${currentUrl}`,
      );
      btnShareWa.onclick = () => {
        window.open(
          `https://api.whatsapp.com/send?text=${resWaText}`,
          "_blank",
        );
      };
    }
    if (btnReset) {
      btnReset.onclick = () => {
        if (pollingInterval) clearInterval(pollingInterval);
        window.location.href = "/zodiak/kecocokan";
      };
    }
  }
  const urlParams = new URLSearchParams(window.location.search);
  const roomParam = urlParams.get("room");
  if (roomParam) {
    if (tabBtnQuiz) tabBtnQuiz.click();
    if (btnModeJoin) btnModeJoin.click();
    if (inputRoomCode) inputRoomCode.value = roomParam.trim().toUpperCase();
    showQuizLoader("✨ Memeriksa status room & memuat hasil kecocokan partner...");
    fetch(`/api/zodiak/quiz/room/${roomParam.trim().toUpperCase()}`)
      .then((res) => res.json())
      .then((data) => {
        if (data.status === "completed") {
          setTimeout(() => {
            renderQuizResult(data);
          }, 500);
        } else {
          showQuizStep(stepInit);
        }
      })
      .catch(() => {
        showQuizStep(stepInit);
      });
  }
});
