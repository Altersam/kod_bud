import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.mjs";

const ready = loadPyodide();
ready.then(() => postMessage({ ready: true }), () => {
  postMessage({ error: "Не удалось загрузить Python." });
});

self.onmessage = async ({ data: { code, examples } }) => {
  const python = await ready;
  const results = [];
  for (const input of examples) {
    const lines = input.replace(/\r\n/g, "\n").split("\n");
    if (lines.at(-1) === "") lines.pop();
    const output = [];
    const errors = [];
    let remaining = 12000;
    const collect = (target, line) => {
      remaining -= line.length + 1;
      if (remaining < 0) throw new Error("Слишком большой вывод.");
      target.push(line);
    };
    python.setStdin({ stdin: () => lines.length ? lines.shift() : undefined });
    python.setStdout({ batched: line => collect(output, line) });
    python.setStderr({ batched: line => collect(errors, line) });
    const globals = python.toPy({ __name__: "__main__" });
    try {
      const value = await python.runPythonAsync(code, { globals });
      value?.destroy?.();
    } catch (error) {
      errors.push(String(error).slice(-2000));
    } finally {
      globals.destroy();
    }
    results.push({ output: output.join("\n"), error: errors.join("\n") });
  }
  postMessage({ results });
};
