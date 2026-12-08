(() => {
  "use strict";

  const key = number => `kod_bud_module_2_done_${number}`;
  const announcement = document.querySelector("#announcement");
  const temporary = new Map();
  const isDone = number => {
    try {
      return localStorage.getItem(key(number)) === "1";
    } catch {
      return temporary.get(number) === true;
    }
  };

  for (const form of document.querySelectorAll(".quiz")) {
    const feedback = form.querySelector(".feedback");
    const submit = form.querySelector("button");
    submit.hidden = false;
    form.addEventListener("submit", event => {
      event.preventDefault();
      const selected = new FormData(form).get("answer");
      const correct = selected === form.dataset.correct;
      feedback.className = correct ? "feedback right" : "feedback wrong";
      if (selected === null) {
        feedback.textContent = "Выберите вариант ответа.";
      } else if (correct) {
        feedback.textContent = "Верно.";
        form.querySelector("details").open = true;
      } else {
        feedback.textContent = "Попробуйте ещё раз или откройте разбор.";
      }
    });
    form.addEventListener("change", () => { feedback.textContent = ""; });
  }

  for (const button of document.querySelectorAll(".copy")) {
    button.hidden = false;
    button.addEventListener("click", async () => {
      const code = button.closest(".code").querySelector("code");
      try {
        await navigator.clipboard.writeText(code.textContent);
        announcement.textContent = "Код скопирован.";
        button.textContent = "Скопировано";
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        announcement.textContent = "Код выделен. Скопируйте его с клавиатуры.";
        button.textContent = "Код выделен";
      }
    });
  }

  const completion = document.querySelector(".completion");
  if (completion) {
    const number = completion.dataset.lesson;
    const button = completion.querySelector("button");
    const note = completion.querySelector(".completion-note");
    const updateButton = () => {
      const done = isDone(number);
      button.setAttribute("aria-pressed", String(done));
      button.textContent = done ? "Снять отметку о прохождении" : "Отметить занятие пройденным";
    };
    button.hidden = false;
    button.addEventListener("click", () => {
      const done = !isDone(number);
      try {
        localStorage.setItem(key(number), done ? "1" : "0");
        note.textContent = done ? "Отметка сохранена в этом браузере." : "Отметка снята.";
      } catch {
        temporary.set(number, done);
        note.textContent = "Хранилище браузера недоступно. Отметка действует до закрытия страницы.";
      }
      updateButton();
    });
    window.addEventListener("storage", updateButton);
    window.addEventListener("pageshow", updateButton);
    updateButton();
  }

  const chapterLinks = document.querySelectorAll('.chapter-nav a[href^="#"]');
  if (chapterLinks.length) {
    const updateChapter = () => {
      const current = window.location.hash || "#theory";
      for (const link of chapterLinks) {
        if (link.hash === current) {
          link.setAttribute("aria-current", "location");
        } else {
          link.removeAttribute("aria-current");
        }
      }
    };
    window.addEventListener("hashchange", updateChapter);
    updateChapter();
  }

  const filters = document.querySelector(".filters");
  if (!filters) return;

  const search = document.querySelector("#search");
  const unfinished = document.querySelector("#unfinished");
  const groups = [...document.querySelectorAll(".lesson-group")];
  const cards = [...document.querySelectorAll(".card")];
  const filterButtons = [...filters.querySelectorAll("[data-filter]")];
  const progress = document.querySelector("#progress-ring");
  const percent = document.querySelector("#progress-percent");
  const progressHeading = document.querySelector("#progress-heading");
  const progressText = document.querySelector("#progress-text");
  const resume = document.querySelector("#resume");
  const noResults = document.querySelector("#no-results");
  const normalize = value => value.toLocaleLowerCase("ru").replace(/ё/g, "е");
  let topic = "all";

  function filterCards() {
    const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    let visible = false;
    for (const group of groups) {
      for (const card of group.querySelectorAll(".card")) {
        const content = normalize(`занятие ${card.dataset.lesson} ${card.querySelector("h4").textContent} ${card.querySelector("p").textContent} ${group.querySelector("h3").textContent}`);
        card.hidden = !terms.every(term => content.includes(term)) ||
          (unfinished.checked && isDone(card.dataset.lesson));
      }
      const feature = group.querySelector(".feature");
      if (feature) {
        feature.hidden = unfinished.checked ||
          !terms.every(term => normalize(feature.textContent).includes(term));
      }
      group.hidden = (topic !== "all" && topic !== group.dataset.topic) ||
        !group.querySelector(".card:not([hidden]), .feature:not([hidden])");
      visible ||= !group.hidden;
    }
    noResults.hidden = visible;
  }

  function refresh() {
    let count = 0;
    for (const card of cards) {
      const done = isDone(card.dataset.lesson);
      card.classList.toggle("completed", done);
      card.querySelector(".done-pill").textContent = done ? "✓ Пройдено" : "○ Не пройдено";
      count += Number(done);
    }
    const percentDone = Math.round(count / cards.length * 100) + "%";
    progress.style.setProperty("--pct", percentDone);
    percent.textContent = percentDone;
    progressHeading.textContent = count === cards.length ? "Маршрут пройден!" : count ? "Продолжайте обучение" : "Всё готово к старту";
    progressText.textContent = `${count} из ${cards.length} занятий отмечено пройденными. Прогресс сохраняется в этом браузере.`;
    const next = cards.find(card => !isDone(card.dataset.lesson));
    resume.href = next?.getAttribute("href") ?? "case-28.html";
    resume.textContent = next ? `К занятию ${next.dataset.lesson} →` : "Открыть итоговый кейс →";
    filterCards();
  }

  filters.hidden = false;
  filters.addEventListener("click", event => {
    const button = event.target.closest("[data-filter]");
    if (!button) return;
    topic = button.dataset.filter;
    for (const filter of filterButtons) {
      filter.setAttribute("aria-pressed", String(filter === button));
      filter.classList.toggle("active", filter === button);
    }
    filterCards();
  });
  document.querySelector("#roadmap").addEventListener("click", event => {
    if (!event.target.closest(".road")) return;
    search.value = "";
    unfinished.checked = false;
    filterButtons[0].click();
  });
  search.addEventListener("input", filterCards);
  unfinished.addEventListener("change", filterCards);
  window.addEventListener("storage", refresh);
  window.addEventListener("pageshow", refresh);
  refresh();
})();
