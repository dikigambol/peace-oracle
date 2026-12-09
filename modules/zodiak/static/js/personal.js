document.addEventListener("DOMContentLoaded", () => {
  const Zodiak = window.Zodiak;
  const form = document.getElementById("personal-form");
  const submit = document.getElementById("personal-submit");
  const panels = {
    instruction: document.getElementById("personal-instruction"),
    loader: document.getElementById("personal-loader"),
    content: document.getElementById("personal-content"),
  };
  const byId = (id) => document.getElementById(id);
  const setText = (id, text) => {
    const node = byId(id);
    if (node) node.textContent = text || "";
  };

  function planetLine(planet) {
    const house = planet.house ? `, rumah ${planet.house}` : "";
    const retro = planet.retrograde ? " ℞" : "";
    return `${planet.name} ${planet.position}${house}${retro}`;
  }

  function render(data) {
    setText("personal-place", data.place.toUpperCase());
    setText("personal-sun", data.big_three.sun);
    setText("personal-moon", data.big_three.moon);
    setText("personal-asc", data.big_three.asc || "Butuh jam lahir");
    setText(
      "personal-note",
      data.angles
        ? `Ascendant ${data.angles.asc} · MC ${data.angles.mc} · rumah Placidus`
        : "Tanpa jam lahir, Ascendant dan rumah tidak dihitung."
    );
    setText("personal-summary", data.reading.summary);
    setText("personal-love", data.reading.love);
    setText("personal-career", data.reading.career);
    setText("personal-health", data.reading.health);
    Zodiak.fillList(byId("personal-transits"), data.transits.length ? data.transits : ["Tidak ada transit ketat ke chart-mu hari ini."]);
    Zodiak.fillList(byId("personal-planets"), data.planets.map(planetLine));
    Zodiak.fillList(byId("personal-sky"), data.sky);
    ["love", "career", "health"].forEach((key) => {
      const bar = byId(`personal-${key}-bar`);
      if (bar) bar.style.width = "0%";
      setTimeout(() => {
        if (bar) bar.style.width = `${data.ratings[key]}%`;
        Zodiak.animateCount(`personal-${key}-percent`, data.ratings[key]);
      }, 150);
    });
    panels.loader.classList.add("hidden");
    panels.content.classList.remove("hidden");
    Zodiak.notifyQuota(data.reading.ai_notice);
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const date = byId("personal-date").value;
    if (!date) {
      window.showErrorToast("Isi tanggal lahir dulu.");
      return;
    }
    Zodiak.showLoading(panels);
    window.setButtonLoading(submit, true, "Menghitung");
    try {
      const data = await window.fetchJson("/api/zodiak/personal", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ date, time: byId("personal-time").value, city: byId("personal-city").value }),
      });
      render(data);
    } catch (error) {
      panels.loader.classList.add("hidden");
      panels.instruction.classList.remove("hidden");
      window.showErrorToast(error.message);
    } finally {
      window.setButtonLoading(submit, false);
    }
  });
});
