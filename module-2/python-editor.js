(() => {
  const editors = document.querySelectorAll(".python-workspace");
  if (!editors.length) return;

  let worker = null;
  let pending = null;
  let timeout = null;

  function finish(message, results) {
    clearTimeout(timeout);
    const request = pending;
    pending = null;
    if (!request) return;
    const { editor, expected } = request;
    const status = editor.querySelector(".python-status");
    const output = editor.querySelector(".python-output");
    for (const button of editor.querySelectorAll(".python-run,.python-test")) button.disabled = false;
    editor.querySelector(".python-stop").hidden = true;
    status.textContent = message;
    if (!results) return;

    if (expected) {
      const correct = results.map((result, index) =>
        !result.error && result.output.trimEnd() === expected[index][1].trimEnd());
      status.textContent = `Совпало: ${correct.filter(Boolean).length} из ${results.length}.`;
      output.textContent = results.map(({ output, error }, index) =>
        `Пример ${index + 1} — ${correct[index] ? "верно" : "проверьте вывод"}\nВвод:\n${expected[index][0]}\nОжидалось:\n${expected[index][1]}\nПолучено:\n${[output, error].filter(Boolean).join("\n") || "(пусто)"}`
      ).join("\n\n");
    } else {
      const { output: text, error } = results[0];
      status.textContent = error ? "Python сообщил об ошибке." : "Выполнение завершено.";
      output.textContent = [text, error].filter(Boolean).join("\n") || "(нет вывода)";
    }
    output.hidden = false;
  }

  function stop(message) {
    worker?.terminate();
    worker = null;
    finish(message);
  }

  function execute() {
    clearTimeout(timeout);
    pending.editor.querySelector(".python-status").textContent = "Выполняется…";
    timeout = setTimeout(() => stop("Превышено время выполнения. Проверьте циклы и повторите запуск."), 5000);
    worker.postMessage({ code: pending.code, examples: pending.inputs });
  }

  function run(editor, checkExamples) {
    if (pending) stop("Выполнение остановлено при запуске другого задания.");
    const code = editor.querySelector(".python-source").value;
    const status = editor.querySelector(".python-status");
    editor.querySelector(".python-output").hidden = true;
    if (!code.trim()) {
      status.textContent = "Введите код Python.";
      return;
    }
    const expected = checkExamples ? JSON.parse(editor.dataset.examples) : null;
    const inputs = expected ? expected.map(example => example[0]) : [editor.querySelector(".python-input").value];
    pending = { editor, code, inputs, expected };
    for (const button of editor.querySelectorAll(".python-run,.python-test")) button.disabled = true;
    editor.querySelector(".python-stop").hidden = false;
    if (worker) {
      execute();
      return;
    }
    status.textContent = "Загружается Python…";
    try {
      worker = new Worker("python-worker.js", { type: "module" });
      worker.onmessage = ({ data }) => {
        if (data.ready) execute();
        else if (data.error) stop(data.error);
        else finish("", data.results);
      };
      worker.onerror = () => stop("Не удалось запустить Python. Проверьте подключение или скопируйте код в локальную среду.");
      timeout = setTimeout(() => stop("Загрузка Python заняла слишком много времени. Повторите запуск."), 45000);
    } catch {
      stop("Браузер не открыл редактор Python. Откройте страницу через сайт или локальный HTTP-сервер.");
    }
  }

  for (const editor of editors) {
    editor.querySelector(".python-copy").hidden = false;
    editor.querySelector(".workspace-actions").hidden = false;
    editor.addEventListener("click", async event => {
      const button = event.target.closest("button");
      if (!button) return;
      if (button.matches(".python-run,.python-test")) run(editor, button.matches(".python-test"));
      if (button.matches(".python-stop")) stop("Выполнение остановлено.");
      if (button.matches(".python-copy")) {
        const source = editor.querySelector(".python-source");
        const status = editor.querySelector(".python-status");
        try {
          await navigator.clipboard.writeText(source.value);
          status.textContent = "Код скопирован.";
        } catch {
          source.focus();
          source.select();
          status.textContent = "Код выделен. Скопируйте его с клавиатуры.";
        }
      }
    });
  }
})();
