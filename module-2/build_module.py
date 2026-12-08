"""Generate the static module with Python 3 and Python-Markdown (pip install Markdown)."""

from html import escape
import json
from pathlib import Path
import re
import markdown
from independent import WORKS


ROOT = Path(__file__).resolve().parent
TOPICS = {
    "math": ("Модульная арифметика", range(15, 19)),
    "rsa": ("Открытые ключи и RSA", range(19, 21)),
    "aes": ("Симметричное шифрование AES", range(21, 23)),
    "hmac": ("Целостность сообщений и HMAC", range(23, 25)),
    "passwords": ("Защита паролей", range(25, 27)),
    "pki": ("Сертификаты, подписи и аудит", range(27, 29)),
}
LESSONS = {
    15: ("Арифметика остатков", "Считаем по кругу, находим НОД и знакомимся с математикой обмена ключами."),
    16: ("Остатки и НОД на Python", "Вычисляем остаток произведения, проверяем взаимную простоту и условия теоремы Ферма."),
    17: ("Быстрая степень и обратный элемент", "Считаем степень по модулю и находим коэффициенты в равенстве Безу."),
    18: ("Простые числа и проверка условий", "Проверяем простоту, обратимость и граничные случаи."),
    19: ("Как устроены ключи RSA", "Строим учебную пару ключей и проводим число через шифрование и расшифрование."),
    20: ("Проверка ключей и вычислений RSA", "Проверяем допустимость показателя и тестируем полный цикл учебного RSA."),
    21: ("AES и режимы шифрования", "Сравниваем ECB, CBC и GCM, различаем размер блока, ключа и шифртекста."),
    22: ("Проверка конфигураций AES", "Проверяем режим, аутентификацию и предпосылки безопасной конфигурации."),
    23: ("HMAC и целостность сообщений", "Сравниваем контрольную сумму и HMAC, проверяем библиотечный тег."),
    24: ("Теги и защита запросов от повтора", "Проверяем целостность, время запроса и уникальный идентификатор."),
    25: ("Хранение паролей и случайная соль", "Разбираем соль, настраиваемую стоимость и устройство записи Argon2id."),
    26: ("Оценка защиты паролей", "Проверяем свойства учебных записей и планируем обновление параметров."),
    27: ("PKI, сертификаты и цифровые подписи", "Проверяем цепочку, имя узла и подпись документа."),
    28: ("Аудит архитектуры портала", "Разбираем проект портала на Python и обосновываем защиту регистрации, входа и обмена сообщениями."),
}
DIAGRAMS = {
    15: ("−3", "mod 10", "7"),
    16: ("14, 25", "НОД", "1"),
    17: ("6 × 2", "mod 11", "1"),
    18: ("√49", "=", "7"),
    19: ("m", "RSA", "c"),
    20: ("e × d", "mod φ", "1"),
    21: ("блок", "AES", "шифртекст"),
    22: ("nonce", "GCM", "тег"),
    23: ("байты", "HMAC", "тег"),
    24: ("ID", "проверка", "принять"),
    25: ("пароль", "+ соль", "Argon2id"),
    26: ("соль", "параметры", "оценка"),
    27: ("корень", "УЦ", "сертификат"),
    28: ("вход", "проверка", "хранилище"),
}
CHECKS = {
    15: ("Чему равен остаток от −3 по модулю 10?", ["−3", "7", "3"], 1, "−3 = (−1) × 10 + 7. Для положительного модуля остаток лежит от 0 до m − 1."),
    16: ("Какой ответ должна вывести программа для чисел 14 и 25?", ["YES", "NO", "Нужны два простых числа"], 0, "Оба числа составные, но их НОД равен 1."),
    17: ("Когда число 6 обратимо по модулю m?", ["При m = 9", "При m = 10", "При m = 11"], 2, "НОД(6, 11) = 1. Обратный элемент равен 2, ведь 6 × 2 ≡ 1 (mod 11)."),
    18: ("Какой делитель обязательно проверить, чтобы распознать составность числа 49?", ["2", "7", "8"], 1, "Число 7 равно √49. Верхнюю границу включают в проверку."),
    19: ("Какие два числа образуют открытый ключ учебного RSA?", ["n и d", "p и q", "n и e"], 2, "Открытый ключ состоит из модуля n и открытого показателя e."),
    20: ("Как выглядит верное сравнение для показателей e и d?", ["e + d ≡ 1 (mod n)", "e × d ≡ 1 (mod φ(n))", "e × d ≡ 0 (mod n)"], 1, "Закрытый показатель d является обратным к e по модулю φ(n)."),
    21: ("Сколько байтов занимает шифртекст CBC для сообщения длиной 16 байтов с PKCS#7, без IV?", ["16", "32", "48"], 1, "Добавляется целый блок дополнения. Получается два блока по 16 байтов."),
    22: ("Два процесса шифруют AES-GCM под одним ключом. Какое требование действует для их nonce?", ["Уникальность среди всех сообщений под этим ключом", "Уникальность внутри каждого процесса", "Достаточно скрывать nonce от получателя"], 0, "Требование действует на всю область использования ключа, даже между процессами."),
    23: ("Каким свойством обладает сообщение с корректным HMAC в открытом канале?", ["Текст становится нечитаемым", "Получатель может проверить целостность и знание общего секрета", "Устанавливается личность каждого владельца ключа"], 1, "HMAC аутентифицирует байты при помощи общего ключа. Содержимое открытого канала остаётся читаемым."),
    24: ("Запрос имеет правильный тег, но его идентификатор уже принят. Что делать?", ["Принять запрос ещё раз", "Принять запрос, если тело совпадает", "Отклонить повтор"], 2, "Тег подтверждает байты, а проверка уникального идентификатора предотвращает повтор."),
    25: ("Где можно хранить случайную соль записи пароля?", ["Рядом с верификатором и параметрами", "Только в оперативной памяти", "Только на устройстве пользователя"], 0, "При входе соль нужна для проверки. Её назначение — различать входы для разных записей."),
    26: ("В записи указано SHA-256 и есть соль. Что проверить в первую очередь?", ["Длину логина", "Цвет индикатора GOOD", "Используется ли специальная схема хранения паролей с настраиваемой стоимостью"], 2, "Обычный SHA-256 остаётся быстрым. Важно оценить конструкцию, соль и параметры."),
    27: ("Подпись документа верна. Сертификат подписанта просрочен. Что следует из этих данных?", ["Можно доверять документу без проверок", "Подпись соответствует ключу, а проверка срока сертификата не пройдена", "Подпись автоматически продлевает сертификат"], 1, "Криптографическая проверка подписи и проверка доверия к ключу решают разные задачи."),
    28: ("Что сохраняет две регистрации при одновременной записи?", ["Общая соль", "Транзакции и ограничения базы данных", "Подпись текста пароля"], 1, "Транзакции сохраняют целостность записи при конкуренции, а ограничение уникальности предотвращает дубли."),
}


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def sections(name):
    chunks = re.split(r"^## (.+)$", read(name), flags=re.M)
    return [
        (title, body.strip())
        for title, body in zip(chunks[1::2], chunks[2::2], strict=True)
    ]


def numbered(name):
    return {
        int(re.search(r"\d+", title).group()): body
        for title, body in sections(name)
    }


def md(source):
    html = markdown.markdown(source.strip(), extensions=["extra", "sane_lists"])
    return html.replace("<table>", '<div class="table-scroll" tabindex="0" role="region" aria-label="Таблица учебного материала"><table>').replace("</table>", "</table></div>")


def remove_platform_links(source):
    return re.sub(r"\s*\[[^\]\n]+\]\(https://platforma-fa\.ru/[^)]+\)", "", source)


def solution(body, label="Показать решение"):
    return f"<details class='solution'><summary>{label}</summary>{body}</details>"


def python_code(code):
    return f'''<div class="code"><div class="code-tools"><span>Python</span>
      <button class="copy" type="button" hidden>Копировать код</button></div>
      <pre><code>{escape(code.strip())}</code></pre></div>'''


def workspace(code, examples=()):
    data = escape(json.dumps(examples, ensure_ascii=False))
    return f'''<details class="python-workspace" data-examples="{data}" hidden>
      <summary>Открыть редактор Python</summary>
      <div class="workspace-inputs">
        <label>Код Python<textarea class="python-source" rows="8" spellcheck="false">{escape(code)}</textarea></label>
        <label>Входные данные<textarea class="python-input" rows="4" spellcheck="false">{escape(examples[0][0]) if examples else ""}</textarea></label>
      </div>
      <div class="workspace-actions">
        <button type="button" class="python-run">Запустить</button>
        {"<button type='button' class='python-test'>Проверить примеры</button>" if examples else ""}
        <button type="button" class="python-copy">Копировать код редактора</button>
        <button type="button" class="python-stop" hidden>Остановить</button>
      </div>
      <p class="python-status" role="status"></p><pre class="python-output" hidden></pre>
    </details>'''


def independent_task(number):
    title, prompt, explanation, setup, answer, examples = WORKS[number]
    code = setup + "\n" + answer
    examples_html = "".join(
        f"<tr><td><pre>{escape(input_text)}</pre></td><td><pre>{escape(expected)}</pre></td></tr>"
        for input_text, expected in examples
    )
    return f'''<article class="task"><h3>{escape(title)}</h3><p>{escape(prompt)}</p>
      <div class="table-scroll"><table><thead><tr><th>Ввод</th><th>Вывод</th></tr></thead><tbody>{examples_html}</tbody></table></div>
      <h4>Ответ на Python</h4>
      {python_code(code)}
      {workspace(code, examples)}
      <details class="solution"><summary>Подсказка и визуализатор</summary>
        <p>{escape(explanation)} <a href="#lab">К визуализатору ↑</a></p>
      </details>
    </article>'''


def task(title, body, source_title=None):
    source = re.search(r"\[([^\]\n]+)\]\((https://platforma-fa\.ru/[^)]+)\)", body)
    link = ""
    if source:
        label = source_title + " на платформе" if source_title else source[1]
        link = f'<p><a href="{escape(source[2])}">{escape(label)} ↗</a></p>'
    body = remove_platform_links(body)
    before, after = body.split("```python", 1)
    code, examples = after.split("```", 1)
    checks = [
        ("\n".join(re.findall(r"`([^`]+)`", inputs)), expected)
        for inputs, expected in re.findall(
            r"(?m)^\|\s*(`[^`\n]+`(?:\s*(?:→|и)\s*`[^`\n]+`)*)\s*\|\s*`([^`\n]+)`\s*\|$", examples
        )
    ]
    code = code.strip()
    return f"<article class='task'><h3>{escape(title)}</h3>{link}{md(before)}{md(examples)}<h4>Ответ на Python</h4>{python_code(code)}{workspace(code, checks)}</article>"


def split_lesson(body):
    chunks = re.split(r"^### (.+)$", body, flags=re.M)
    return chunks[0], list(zip(chunks[1::2], chunks[2::2], strict=True))


def exercise(title, prompt, answer):
    return f"<article class='task'><h3>{escape(title)}</h3>{md(prompt)}<h4>Ответ</h4>{md(answer)}</article>"


def quiz(question, options, correct, explanation):
    choices = "".join(
        f'<label><input type="radio" name="answer" value="{index}"><span>{escape(option)}</span></label>'
        for index, option in enumerate(options)
    )
    return f'''<form class="quiz" data-correct="{correct}">
      <fieldset><legend>{escape(question)}</legend>{choices}</fieldset>
      <button type="submit" hidden>Проверить</button>
      <p class="feedback" aria-live="polite"></p>
      <details class="answer"><summary>Разбор ответа</summary><p>{escape(explanation)}</p></details>
    </form>'''


PRACTICE = {
    15: ("Часы, НОД и обратный элемент",
         "Вычислите (10 + 5) mod 12. Найдите НОД(84, 30) алгоритмом Евклида и обратный элемент к 7 по модулю 10.",
         "(10 + 5) mod 12 = 3. Остатки для НОД — 24, 6 и 0, ответ 6. Обратный элемент равен 3, потому что 7 × 3 = 21."),
    16: ("Отрицательное основание",
         "Чему равны `(-3) % 10` и `pow(-3, 2, 10)`? Проверьте ответы в Python и объясните связь.",
         "Ответы 7 и 9. Числа −3 и 7 имеют один остаток по модулю 10, поэтому их квадраты тоже имеют один остаток: 49 mod 10 = 9."),
    17: ("Разложите показатель вручную",
         "Вычислите 3¹³ mod 17 через последовательное возведение в квадрат. Сверьте ответ с `pow`.",
         "Степени 1, 2, 4 и 8 дают 3, 9, 13 и 16. Поскольку 13 = 8 + 4 + 1, произведение 16 × 13 × 3 даёт остаток 12."),
    18: ("Простота и обратимость — разные свойства",
         "Определите, обратимы ли числа 9 и 10 по модулю 15. Объясните, почему проверка простоты числа здесь не нужна.",
         "НОД(9, 15) = 3, НОД(10, 15) = 5, поэтому оба числа необратимы. Составное 8 по тому же модулю обратимо: 8 × 2 ≡ 1."),
    19: ("Соберите учебную пару ключей",
         "Возьмите p = 11, q = 13, e = 7. Найдите n, φ(n), d, затем зашифруйте и расшифруйте целое сообщение 9.",
         "n = 143, φ(n) = 120, d = 103, поскольку 7 × 103 = 721. `pow(9, 7, 143)` даёт 48, а `pow(48, 103, 143)` возвращает 9."),
    20: ("Проверьте показатель и границы",
         "Для p = 5 и q = 11 сравните показатели 3 и 10. У допустимой пары проверьте сообщения 0, 9 и 54. Какие значения выходят за пределы модели?",
         "φ(n) = 40. НОД(3, 40) = 1 и d = 27. НОД(10, 40) = 10. Для e = 3 шифртексты равны 0, 14 и 54, обратное преобразование возвращает исходные числа. Сообщение 55 и отрицательные числа выходят за диапазон 0…54."),
    21: ("Сравните размеры",
         "Для 0, 16 и 17 байтов вычислите число блоков исходных данных и длину шифртекста CBC с PKCS#7 без IV.",
         "Блоков исходных данных 0, 1 и 2. После дополнения шифртекст занимает соответственно 16, 32 и 32 байта."),
    22: ("Что скрывает метка OK?",
         "В учебной задаче CBC, CTR и GCM получают OK. Предложите минимум две дополнительные проверки для каждой конфигурации.",
         "Для CBC проверьте свежий непредсказуемый IV и аутентификацию IV и шифртекста. Для CTR — отсутствие повторов значений счётчика под ключом и отдельную аутентификацию. Для GCM — уникальность nonce и отказ при ошибке проверки тега."),
    23: ("Проверьте тег библиотекой",
         "Вычислите тег для сообщения `b'event=login'` через `hmac.digest` и проверьте тег для исходного и изменённого тела через `hmac.compare_digest`.",
         ""),
    24: ("Проверьте три состояния",
         "В журнале есть уже принятый идентификатор 12. Объясните реакцию получателя на свежий запрос с ID 13 и верным тегом, повтор с ID 12 и верным тегом, изменённое тело с прежним тегом.",
         "Свежий запрос с новым ID проходит эти проверки. Запрос 12 отклоняется как повтор. Изменённое тело отклоняется при проверке тега. Учёт обработанных ID и операция должны быть согласованы, чтобы два одновременных запроса с одним ID не прошли оба."),
    25: ("Разберите запись Argon2id",
         "Какие части протокол проверки должен получить из записи вида `$argon2id$v=19$m=…,t=…,p=…$соль$верификатор`? Почему два одинаковых тестовых пароля должны давать разные записи?",
         "Алгоритм, версия, параметры памяти, проходов и параллелизма, соль и верификатор. Библиотека при регистрации создаёт отдельную случайную соль для каждой записи. При входе она использует соль и параметры сохранённой записи."),
    26: ("Запланируйте обновление параметров",
         "В существующей записи Argon2id параметры устарели. В какой момент можно пересоздать запись и какие тесты подтверждают правильность перехода?",
         "После успешной проверки введённого пароля библиотека может пересоздать запись с новой солью и параметрами. Проверьте, что верный пароль входит до и после обновления, неверный отклоняется, а неуспешная попытка не переписывает запись."),
    27: ("Проверьте доверие к документу",
         "Предложенный документ имеет верную подпись, но промежуточный сертификат просрочен. Какое решение должен принять проверяющий? Что изменится, если сертификат действителен, но подпись не совпадает?",
         "В первом случае отклоните документ из-за проверки цепочки. Во втором — из-за проверки подписи. Для принятия документа требуются обе проверки."),
}

MATERIALS = {
    15: [("Математика криптографии · PDF", "presentations/15-math.pdf")],
    16: [("Практика вычислений · PDF", "presentations/16-math-practice.pdf")],
    17: [("Быстрая степень в конспекте видео", "lesson_15.html#video"), ("Практика вычислений · PDF", "presentations/16-math-practice.pdf")],
    18: [("Простые числа и обратимость · PDF", "presentations/16-math-practice.pdf")],
    19: [("Лекция RSA · PDF", "presentations/19-rsa.pdf"), ("Практика RSA · PDF", "presentations/19-rsa-practice.pdf")],
    20: [("Практика RSA · PDF", "presentations/19-rsa-practice.pdf")],
    21: [("Лекция AES", "https://platforma-fa.ru/user/course/1460/20098/105927"), ("Практика AES", "https://platforma-fa.ru/user/course/1460/20098/105926")],
    22: [("Схемы AES и конспект слайдов", "lesson_21.html#theory")],
    23: [("Лекция HMAC", "https://platforma-fa.ru/user/course/1460/20102/105928"), ("Практика HMAC", "https://platforma-fa.ru/user/course/1460/20102/105929")],
    24: [("Конспект слайдов HMAC", "lesson_23.html#theory")],
    25: [("Лекция о защите паролей", "https://platforma-fa.ru/user/course/1460/20105/107147"), ("Практика по записям паролей", "https://platforma-fa.ru/user/course/1460/20105/105930")],
    26: [("Конспект слайдов о хранении паролей", "lesson_25.html#theory")],
    27: [("Лекция по PKI", "https://platforma-fa.ru/user/course/1460/20114/107165"), ("Практика по PKI", "https://platforma-fa.ru/user/course/1460/20114/105931")],
    28: [("Конспект о сертификатах и подписях", "lesson_27.html#theory")],
}

QUIZ_TITLES = {
    17: ["Повторим главное"],
    18: ["Самостоятельная работа"],
    20: ["Повторим RSA", "Параметры и операции RSA", "Практические свойства RSA"],
    22: ["Повторим AES"],
    24: ["Повторим HMAC", "Ключ и тег", "Ротация и проверка ключей"],
    26: ["Соль и стоимость проверки", "Защита записей паролей"],
    28: ["Повторим PKI"],
}

TITLE_OVERRIDES = {
    20: ["Учебное шифрование числа", "Пороговое правило для журнала", "Взаимная простота показателя", "Повторение формулы шифрования", "Порядок входных параметров", "Проверка цикла шифрования"],
    21: ["Классификация режима AES", "Сколько блоков покрывают данные?"],
    22: ["Классификация режима", "Подсчёт конфигураций ECB", "Условие учебного валидатора", "Регистр в имени режима"],
    23: ["Распознавание имени механизма", "Подсчёт статусов BAD"],
    24: ["Проверка двух признаков", "Учебная сумма по модулю 1000", "Сравнение учебной суммы", "Сравнение строк", "Сумма кодов без остатка", "Функция проверки учебной суммы"],
    25: ["Поиск записей без соли"],
    26: ["Проверка алгоритма и маркера соли"],
    27: ["Статус сертификата", "Точное совпадение строк", "Статусы цепочки", "Две проверки документа"],
}


def load_theory():
    theory = numbered("lessons-15-19.md")
    theory[19] = theory[19].split("Среды разработки")[0]
    all_parts = {}
    for number, body in numbered("lessons-20-28.md").items():
        theory[number], all_parts[number] = split_lesson(body)
    theory[26] = ("Оцените три свойства независимо: индивидуальность соли, назначение алгоритма и "
                  "стоимость проверки. Соль различает записи, а специализированная схема задаёт "
                  "затраты на вычисление и, для Argon2id, на память. Упражнение ниже проверяет "
                  "имя и наличие соли. Полный аудит также учитывает параметры и хранение базы.")
    for number, slides in numbered("slides-15-19.md").items():
        if number == 15:
            excerpt = slides.split("**Слайды 12 и 15.")[0]
        elif number == 16:
            excerpt = slides.split("**Слайды 8–11.")[0]
        else:
            excerpt = slides.split("**Практика, слайды 8–11.")[0]
        excerpt = re.sub(r" Пример Хастада в лекции иллюстрирует риск прямого RSA\.", "", excerpt)
        theory[number] = theory[number].replace("[занятии 20](lessons-20-28.md)", "[занятии 20](lesson_20.html)")
        theory[number] += "\n\n### По слайдам\n\n" + excerpt
    for number, slides in numbered("slides.md").items():
        excerpt = slides.split("**Практика, слайды")[0]
        if number == 25:
            excerpt = excerpt[excerpt.index("Индивидуальная"):]
        excerpt = excerpt.replace(" Лекция связывает это устройство с защитой от удлинения сообщения, возможного для ряда наивных схем.", "")
        theory[number] += "\n\n### По слайдам\n\n" + excerpt
    return theory, all_parts


def load_tasks(parts):
    exercises = {number: [] for number in LESSONS}
    individual = {number: [independent_task(number)] for number in LESSONS}
    for number, body in numbered("code-15-19.md").items():
        _, items = split_lesson(body)
        for title, body in items:
            target = individual if re.search(r"(?mi)^\[Задание для самостоятельной работы", body) else exercises
            target[number].append(task(title, body))
    for number, titles in TITLE_OVERRIDES.items():
        code_parts = [(source_title, body) for source_title, body in parts[number] if "```python" in body]
        for title, (source_title, body) in zip(titles, code_parts, strict=True):
            target = individual if "самостоятельной работы" in source_title else exercises
            target[number].append(task(title, re.split(r"\n\*\*Проверка пример", body)[0], source_title))
    for number, items in parts.items():
        for source_title, body in items:
            if "самостоятельной работы" in source_title and "```python" not in body:
                question, marker, answer = remove_platform_links(body).partition("**Ответ:**")
                if marker:
                    individual[number].append(exercise(source_title, question, answer.strip()))
    for heading, body in sections("slide-exercises.md"):
        number, title = heading.split(". ", 1)
        if "```python" in body and title != "Что показывает пример с несолёным MD5":
            body = re.split(r"\n(?=У слова |На слайде )", body)[0]
            exercises[int(number)].append(task(title, body))
    for number in (16, 19):
        body = numbered("slides-15-19.md")[number].split("```python", 1)[1]
        prompt = (
            "Реализуйте две функции. Первая возвращает остаток произведения и статус обратимости. Вторая при заданном простом p проверяет условие и результат теоремы Ферма. Для 5, 7, 11 ожидается `2 INVERTIBLE`, а для a = 14 и p = 7 — `DIVISIBLE`."
            if number == 16 else
            "Реализуйте функцию получения параметров для различных простых p, q и допустимого e и функцию для прямого и обратного преобразования. Для p = 11, q = 13, e = 7, m = 9 ожидаются числа 48 и 9."
        )
        exercises[number].append(task("Разбор с практических слайдов", prompt + "\n\n```python" + body.split("```", 1)[0] + "```"))
    for number, (title, prompt, answer) in PRACTICE.items():
        if number == 23:
            code = """import hmac
import secrets

key = secrets.token_bytes(32)
message = b"event=login"
tag = hmac.digest(key, message, "sha256")

for body in (message, b"event=logout"):
    expected = hmac.digest(key, body, "sha256")
    print(hmac.compare_digest(expected, tag))
"""
            exercises[number].append(task(title, prompt + "\n\nОжидаемый вывод — `True`, затем `False`.\n\n```python\n" + code + "```"))
        else:
            exercises[number].append(exercise(title, prompt, answer))
    exercises[15].append(task("Шаги по кругу", """На круге с позициями от 0 до 11 фишка стоит на позиции `a`. Затем она делает `b` шагов. Отрицательное число шагов означает движение назад. Прочитайте два целых числа, по одному на строке, и выведите конечную позицию.

Сначала предскажите результат для позиции 2 и шага −5. Затем проверьте расчёт на Python.

```python
position = int(input())
steps = int(input())
print((position + steps) % 12)
```

| Ввод (две строки) | Вывод |
| --- | --- |
| `2` и `-5` | `9` |
| `11` и `1` | `0` |
"""))
    exercises[28].append(task("Сводка по учебному журналу входа", """В первой строке задано число событий. Каждая следующая строка содержит учебный идентификатор пользователя и статус `OK` или `FAIL`, разделённые пробелом. Выведите в алфавитном порядке идентификаторы с тремя и более отказами, каждый на отдельной строке. Если таких записей нет, выведите `NONE`.

Предскажите результат для приведённого журнала. Успешный вход не удаляет отказы из сводки за весь период. Журнал содержит только учебные идентификаторы и статусы.

```python
failures = {}
for _ in range(int(input())):
    user, status = input().split()
    if status == "FAIL":
        failures[user] = failures.get(user, 0) + 1

flagged = sorted(user for user, count in failures.items() if count >= 3)
print("\\n".join(flagged) if flagged else "NONE")
```

**Пример ввода**

```text
6
user2 FAIL
user1 FAIL
user2 FAIL
user2 OK
user1 OK
user2 FAIL
```

**Пример вывода**

```text
user2
```
"""))
    individual[28].append('''<article class="task case"><h3>Кейс о школьном портале</h3>
      <p>Портал на Python рассчитан на 500 пользователей. В проекте предложены SHA-256 с логином, одна соль для всех записей, общий JSON-файл и обмен между модулями без проверки целостности.</p>
      <ol><li>Опишите минимум четыре слабых места и их последствия.</li>
      <li>Спроектируйте регистрацию, вход и хранение данных.</li>
      <li>Предложите способ аутентификации сообщений между модулями.</li>
      <li>Составьте план проверки улучшенной схемы.</li></ol>
      <a class="button" href="case-28.html">Открыть итоговый кейс</a></article>''')
    return exercises, individual


def questions(body, changes=None):
    changes = changes or {}
    items = []
    for line in body.splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        index, question, answer, *notes = [cell.strip() for cell in line.strip("|").split("|")]
        if int(index) in changes:
            question, answer, notes = changes[int(index)]
        if question:
            items.append(
                f"<li><div>{md(question)}</div>"
                f"{solution(md(' '.join([answer, *notes])), 'Показать ответ')}</li>"
            )
    return "<ol class='questions'>" + "".join(items) + "</ol>"


QUESTION_EDITS = {
    (18, 0): {
        4: ("Почему в арифметике остатков часто рассматривают простой модуль?", "Каждый ненулевой остаток имеет обратный. Модуль RSA строится как произведение двух различных простых.", []),
        5: ("Какие модули встречаются в криптографических конструкциях?", "Простой модуль используют, например, для поля остатков. Модуль RSA — произведение двух больших различных простых.", []),
        9: ("Сколько различных простых множителей у учебного модуля RSA, если p ≠ q?", "Два: p и q.", []),
    },
    (20, 2): {
        1: ("Зачем реальному RSA нужны большие случайные простые числа?", "Малые множители делают учебную пару непригодной для защиты реальных данных.", []),
        7: ("Какую библиотечную схему используют для шифрования RSA?", "RSA-OAEP добавляет случайность при кодировании сообщения.", []),
        8: ("Какие сведения раскрывает повторное использование прямой формулы RSA для одинакового сообщения?", "При одном ключе получаются равные шифртексты, наблюдатель видит повторение.", []),
    },
    (22, 0): {3: ("Каким должен быть IV в CBC и зачем он нужен?", "Свежий непредсказуемый IV смешивается с первым блоком перед шифрованием. Повтор одного сообщения под одним ключом обычно даёт разный шифртекст.", [])},
    (24, 0): {3: ("Зачем сравнивать теги через hmac.compare_digest?", "Функция сравнивает теги одинакового типа и длины без раннего выхода на первом различающемся байте.", [])},
    (24, 1): {
        4: ("Почему простой хеш не подтверждает знание секрета?", "Он вычисляется без секретного ключа и может сопровождать любое сообщение.", []),
        5: ("Какую гарантию добавляет секретный ключ?", "Получатель может проверить, что тег вычислен обладателем секрета для этих байтов.", []),
    },
    (24, 2): {4: ("Какую проверку HMAC добавляет к открытому каналу?", "Получатель проверяет целостность байтов и знание общего секрета. Срок и уникальность запроса проверяются отдельно.", [])},
    (26, 0): {
        1: ("Зачем верификатору настраиваемая стоимость?", "Чем дороже одна проверка, тем меньше попыток можно сделать за фиксированное время.", []),
        2: ("Зачем каждой записи своя соль?", "Одинаковый пароль даёт разные результаты, а вычисления для одной соли не применяются ко всем записям.", []),
        3: ("Хранят ли соль вместе с записью?", "Да. Соль и параметры нужны библиотеке для проверки пароля.", []),
        5: ("Чему равны 128 бит соли в байтах?", "16 байтам. Это размер соли из примера в лекции. При работе с библиотекой используйте её интерфейс генерации соли.", []),
    },
    (26, 1): {
        1: ("Какую функцию можно выбрать для нового хранилища паролей?", "Argon2id через проверенную библиотеку.", []),
        2: ("Когда обновлять обветшавшие параметры записи?", "После успешной проверки пароля.", []),
        3: ("Можно ли заменить соль логином?", "Логин предсказуем. Библиотека при регистрации создаёт индивидуальную случайную соль.", []),
        4: ("Почему несолёный MD5 слабо защищает записи?", "Проверка стоит мало, а одинаковый пароль даёт одинаковые записи.", []),
        5: ("Почему важно проверять длину принимаемого пароля в байтах?", "Многобайтовые символы UTF-8 занимают больше одного байта. У используемой библиотеки могут быть ограничения.", []),
        6: ("Какой подход используют для хранения паролей?", "Адаптивное хеширование с солью, например Argon2id, bcrypt или scrypt в подходящей библиотеке.", []),
        7: ("Какие характеристики Argon2id проверяют при выборе параметров?", "Память, число проходов и параллелизм с учётом времени одного входа и числа одновременных входов.", []),
        8: ("Что уменьшает последствия утечки помимо защиты записей?", "Ограничение прав к базе и резервным копиям, отказ от вывода секретов в журналы.", []),
        9: ("Что хранится в закодированной записи Argon2id?", "Идентификатор алгоритма, версия, параметры, соль и верификатор.", []),
        10: ("Как проверить, что библиотека выдаёт новую соль?", "Дважды создать запись из одного тестового пароля и сверить поля соли.", []),
    },
    (28, 0): {
        3: ("Как создают и проверяют цифровую подпись?", "Отправитель применяет операцию подписи с закрытым ключом по правилам выбранной схемы. Получатель проверяет подпись и данные открытым ключом.", []),
        5: ("Какие три уровня бывают в типовом примере цепочки PKI?", "Корневой центр, промежуточный центр и конечный сертификат. Фактическая длина цепочки зависит от инфраструктуры.", []),
    },
}


def load_questions():
    result = {}
    for name in ("tests-15-19.md", "tests-20-22.md", "tests-24-28.md"):
        for heading, body in sections(name):
            if heading.startswith("Текущий контроль"):
                continue
            number = int(re.search(r"\d+", heading).group())
            groups = result.setdefault(number, [])
            index = len(groups)
            groups.append(f"<h3>{QUIZ_TITLES[number][index]}</h3>" + questions(body, QUESTION_EDITS.get((number, index))))
    return result


CONTROL = [
    ("Для различных простых p и q чему равно φ(pq)?", ["p × q", "(p − 1)(q − 1)", "p + q − 1"], 1, "φ(pq) = pq − p − q + 1, то есть (p − 1)(q − 1)."),
    ("Какой открытый показатель часто используется в библиотечном RSA?", ["3", "2753", "65537"], 2, "65537 — распространённый открытый показатель. При генерации библиотека проверяет параметры ключа."),
    ("Что входит в открытый ключ RSA?", ["n и e", "n и d", "p и q"], 0, "Открытый ключ состоит из модуля n и открытого показателя e."),
    ("Какая функция secrets возвращает шестнадцатеричную строку?", ["token_bytes", "token_hex", "randbelow"], 1, "token_hex кодирует случайные байты двумя шестнадцатеричными символами на байт."),
    ("Какое простое число идёт первым после 10?", ["11", "12", "13"], 0, "Число 11 простое, и между ним и 10 целых чисел нет."),
    ("Что дополнительно проверяет получатель в режиме AES-GCM?", ["Число цифр в ключе", "Совпадение имени файла", "Тег аутентификации"], 2, "Проверка тега позволяет отклонить повреждённые или изменённые данные."),
]


def material_links(number):
    links = MATERIALS[number]
    return ("<ul>" + "".join(
        f'<li><a href="{escape(url)}">{escape(label)}</a>'
        f'{" · вход на учебную платформу" if url.startswith("https:") else ""}</li>'
        for label, url in links
    ) + "</ul>")


def video():
    source = read("video-15.md").split("\n\n", 1)[1]
    source = "\n".join(
        line for line in source.splitlines()
        if not any(marker in line for marker in ("00:46", "01:11", "01:36"))
    )
    source = source.replace(
        "Таймкоды приблизительные, по локально распознанной звуковой дорожке. Формулы и численные примеры ниже проверены отдельно.",
        "Таймкоды приблизительные. Для записи на учебной платформе потребуется вход.",
    )
    return "<section id='video'><h2>Видеозанятие и таймкоды</h2>" + md(
        source.replace("### Три примера из записи для будущего урока", "### Примеры из записи")
    ) + "</section>"


BRAND = '''<svg viewBox="0 0 28 28" aria-hidden="true"><path d="M14 2 24 6v7c0 7-4 10-10 13C8 23 4 20 4 13V6z"/><path d="m9 14 3.4 3.4L19 10"/></svg>
КОД БУДУЩЕГО <span class="brand-label">/ CYBER LAB</span>'''


def page(title, body, number=None):
    lab_assets = (
        '  <link rel="stylesheet" href="../assets/lesson-theme.css">\n'
        '  <link rel="stylesheet" href="lab.css">\n  <script defer src="lab.js"></script>\n'
        '  <script defer src="python-editor.js"></script>\n'
        if number is not None else ""
    )
    if number is None:
        header = f'''<div class="stripe"></div><header class="top"><div class="container topin">
          <a class="brand" href="../index.html">{BRAND}</a>
          <nav class="topnav" aria-label="Навигация курса"><a href="../index.html">Все модули</a><a href="#roadmap">Маршрут</a>
          <a href="#lessons">14 уроков</a><a href="#extras">Дополнительно</a></nav>
          <div class="status-chip">PYTHON × КРИПТОГРАФИЯ</div>
        </div></header>'''
    else:
        previous_url, previous_label, next_url, next_label = lesson_neighbors(number)
        previous_link = f'<a href="{previous_url}">{previous_label}</a>' if number > 15 else ""
        header = f'''<header class="kd-wrap kd-top"><nav class="kd-topin" aria-label="Навигация курса">
          <a href="../index.html" class="kd-logo">{BRAND}</a>
          <span class="kd-counter">ЗАНЯТИЕ {number} · МОДУЛЬ 2</span>
          <a href="index.html">▦ Оглавление</a>{previous_link}
          <a href="#lab" class="kd-current">⊕ Лаборатория</a><a href="{next_url}">{next_label}</a>
        </nav></header>'''
    return f'''<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · Код будущего</title>
  <meta name="theme-color" content="#071621">
  <link rel="stylesheet" href="../assets/catalog.css">
  <link rel="stylesheet" href="module.css">
  <script defer src="module.js"></script>
{lab_assets}</head>
<body class="{'lesson-page' if number is not None else 'catalog-page'}">
<a class="skip" href="#content">Перейти к содержанию</a>
{header}
{body}
<footer class="footer"><div class="container inner"><p>Код будущего · Модуль 2</p><a href="index.html">Оглавление</a><a href="https://github.com/Altersam/kod_bud">Исходный код на GitHub ↗</a></div></footer>
<p id="announcement" class="sr-only" aria-live="polite"></p>
</body>
</html>
'''


def diagram(number):
    source, operation, result = DIAGRAMS[number]
    return (f'<span class="diagram diagram-{number}" aria-hidden="true"><span>{source}</span>'
            f'<span>{operation}</span><span>{result}</span></span>')


def hero(kicker, title, lead, actions, art):
    return (
        f'<header class="hero"><div class="hero-copy"><p class="kicker">{escape(kicker)}</p>'
        f'<h1>{escape(title)}</h1><p class="lead">{escape(lead)}</p>{actions}</div>{art}</header>'
    )


def stage(number, heading):
    return f'<h2 class="stage"><span aria-hidden="true">{number:02}</span>{heading}</h2>'


ATTESTATION = '''<section class="external"><h2>Промежуточная аттестация</h2>
  <p>Официальная аттестация проходит в личном кабинете курса. Здесь сохраняются локальные отметки о занятиях.</p>
  <a href="https://platforma-fa.ru/user/course/1460/20117">Промежуточная аттестация на платформе</a> · требуется вход
</section>'''


def lesson_neighbors(number):
    previous_url = f"lesson_{number - 1}.html" if number > 15 else "index.html"
    previous_text = f"← Занятие {number - 1}" if number > 15 else "← Оглавление"
    next_url = f"lesson_{number + 1}.html"
    next_text = f"Занятие {number + 1} →"
    if number == 22:
        next_url, next_text = "#control", "Текущий контроль ↓"
    if number == 23:
        previous_url, previous_text = "lesson_22.html#control", "← Текущий контроль"
    if number == 28:
        next_url, next_text = "case-28.html", "Итоговый кейс →"
    return previous_url, previous_text, next_url, next_text


def previous_next(number):
    previous_url, previous_text, next_url, next_text = lesson_neighbors(number)
    return f'''<nav class="pager" aria-label="Другие занятия">
      <a class="btn ghost" href="{previous_url}">{previous_text}</a><a class="btn primary" href="{next_url}">{next_text}</a>
    </nav>'''


def lesson_page(number, theory, tasks, individual, question_sets):
    title, lead = LESSONS[number]
    control = ""
    if number == 22:
        control = '''<section id="control" class="control"><h2>Текущий контроль</h2>
        <p>Проверьте материал занятий 15–22. Для каждого ответа можно открыть разбор и попробовать ещё раз.</p>''' + "".join(quiz(*item) for item in CONTROL) + '''
        <a class="button" href="lesson_23.html">Перейти к занятию 23 →</a></section>'''
    chapter_links = [("theory", "Теория"), ("lab", "Лаборатория"), ("practice", "Тренажёры кода"),
                     ("independent", "Самостоятельная работа"), ("check", "Самопроверка")]
    if number == 22:
        chapter_links.append(("control", "Текущий контроль"))
    if number == 15:
        chapter_links.append(("video", "Видео"))
    chapter_links.append(("materials", "Материалы"))
    chapters = "".join(
        f'<a href="#{ref}"><span aria-hidden="true">{position:02}</span>{label}</a>'
        for position, (ref, label) in enumerate(chapter_links, 1)
    )
    if number == 28:
        chapters += '<a class="highlight" href="case-28.html">Итоговый кейс →</a>'
    topic_title = next(title for title, numbers in TOPICS.values() if number in numbers)
    art = f'<div class="lesson-art">{diagram(number)}</div>'
    return page(title, f'''
<main class="container lesson" id="content">
  <div class="lesson-layout">
    <aside><nav class="chapter-nav" aria-label="Разделы занятия"><a class="back-link" href="index.html">← Все занятия</a>{chapters}</nav></aside>
    <div class="lesson-body">
      {hero(f"Занятие {number} · {topic_title}", title, lead,
            '<div class="actions"><a class="btn primary" href="#theory">К теории ↓</a><a class="btn ghost" href="#lab">Открыть визуализатор ↓</a></div>', art)}
      <section id="theory">{stage(1, "Теория")}{md(theory)}</section>
      <section id="lab" class="lab-section" data-lab="{number}">{stage(2, "Интерактивная лаборатория")}<div class="lab-content"></div>
        <noscript><p>Для интерактивного опыта включите JavaScript.</p></noscript>
      </section>
      <section id="practice">{stage(3, "Тренажёры кода")}
      <p>Под каждым условием приведён полный ответ. Скопируйте код или откройте редактор, чтобы запустить его с данными из условия.</p>
      {"".join(tasks)}</section>
      <section id="independent">{stage(4, "Самостоятельная работа")}
        <p>Решения приведены целиком. В редакторе можно проверить вывод на примерах, а пояснения связывают код с визуализатором.</p>
        {"".join(individual)}</section>
      <section id="check">{stage(5, "Самопроверка")}{quiz(*CHECKS[number])}{"".join(question_sets)}</section>
      {control}
      {video() if number == 15 else ""}
      <section id="materials"><h2>Материалы</h2>{material_links(number)}</section>
      <div class="completion" data-lesson="{number}">
        <button class="kd-complete" type="button" hidden aria-pressed="false">Отметить занятие пройденным</button>
        <p class="completion-note" aria-live="polite"></p>
        <noscript><p>Для сохранения прогресса включите JavaScript.</p></noscript>
      </div>
      {previous_next(number)}
      {ATTESTATION if number == 28 else ""}
    </div>
  </div>
</main>''', number=number)


def index_page():
    groups = []
    roads = []
    filters = ['<button class="filter active" type="button" data-filter="all" aria-pressed="true">Все</button>']
    labels = ("Арифметика", "RSA", "AES", "HMAC", "Пароли", "PKI и аудит")
    tones = ("#9ccce5", "#92d8ca", "#eec28c", "#c7b6f0", "#efa8b4", "#92d8ca")
    numerals = ("I", "II", "III", "IV", "V", "VI")
    for (key, (topic, span)), label, tone, numeral in zip(TOPICS.items(), labels, tones, numerals, strict=True):
        cards = []
        filters.append(f'<button class="filter" type="button" data-filter="{key}" aria-pressed="false">{label}</button>')
        roads.append(f'''<a class="road" href="#group-{key}" style="--tone:{tone}">
          <span class="num">ЭТАП {numeral}</span><h3>{label}</h3><p>{topic}</p>
          <div class="count">Занятия {span.start}–{span.stop-1} ↗</div></a>''')
        for number in span:
            title, lead = LESSONS[number]
            cards.append(f'''<a class="card" href="lesson_{number}.html" data-lesson="{number}">
              <div class="line1"><span class="id">ЗАНЯТИЕ {number}</span><span class="done-pill">○ Не пройдено</span></div>
              <h4>{title}</h4><p>{lead}</p>
              <div class="bottom"><span class="tag">{label}</span><span class="arrow" aria-hidden="true">↗</span></div>
            </a>''')
        feature = ""
        if key == "aes":
            feature = '<a class="feature" href="lesson_22.html#control"><strong>Текущий контроль</strong><span>После занятия 22 →</span></a>'
        elif key == "pki":
            feature = '<a class="feature" href="case-28.html"><strong>Итоговый кейс</strong><span>Аудит школьного портала →</span></a>'
        groups.append(f'''<section class="lesson-group" id="group-{key}" data-topic="{key}">
          <div class="group-head"><span class="roman">{numeral} / {label.upper()}</span><h3>{topic}</h3>
          <span class="description">Занятия {span.start}–{span.stop-1}</span></div>
          <div class="cards">{"".join(cards)}</div>{feature}</section>''')
    art = '''<div class="hero-illustration crypto-screen" aria-hidden="true">
      <div class="screen-title"><span></span><span></span><span></span> crypto.lab / verification</div>
      <div class="screen-row"><span>01 / АРИФМЕТИКА</span><b>3¹³ mod 17 = 12</b></div>
      <div class="screen-row"><span>02 / ОТКРЫТЫЙ КЛЮЧ</span><b>m → RSA → c</b></div>
      <div class="screen-row"><span>03 / ЦЕЛОСТНОСТЬ</span><b>✓ Тег подтверждён</b></div>
      <div class="screen-end">ВХОД → ПРЕОБРАЗОВАНИЕ → ПРОВЕРКА</div>
    </div>'''
    return page("Прикладная криптография", f'''
<section class="hero"><div class="container">
  <div class="herogrid"><div><div class="eyebrow">МОДУЛЬ 2 / PYTHON × КРИПТОГРАФИЯ · 10–11 классы</div>
    <h1>Прикладная<br><em>криптография</em></h1>
    <p>От арифметики остатков и учебного RSA до защиты паролей, сертификатов и аудита школьного портала.</p>
    <div class="actions"><a class="btn primary" href="lesson_15.html">Начать с урока 15 ↗</a><a class="btn ghost" href="#lessons">Открыть оглавление ↓</a></div>
  </div>{art}</div>
  <div class="statbar"><div class="stat"><b>14</b><span>уроков</span></div><div class="stat"><b>6</b><span>этапов маршрута</span></div>
    <div class="stat"><b>Python 3</b><span>задачи с разбором</span></div><div class="stat"><b>Аудит</b><span>итоговый кейс</span></div></div>
</div></section>
<main class="container" id="content">
  <section id="roadmap"><div class="section-head"><div class="eyebrow">ЛОГИКА КУРСА</div><h2>Маршрут защитника</h2></div>
    <div class="roadmap">{"".join(roads)}</div>
  </section>
  <section class="progress-panel" aria-label="Прогресс обучения">
    <div class="progress-ring" id="progress-ring" style="--pct:0%"><b id="progress-percent">0%</b></div>
    <div><div class="eyebrow">ЛИЧНЫЙ МАРШРУТ</div><h3 id="progress-heading">Всё готово к старту</h3>
    <p id="progress-text">0 из 14 занятий отмечено пройденными.</p></div>
    <a class="btn primary" id="resume" href="lesson_15.html">К занятию 15 →</a>
  </section>
  <section id="lessons">
  <div class="section-head"><div class="eyebrow">СОДЕРЖАНИЕ</div><h2>Модуль 2 · все занятия</h2></div>
  <div class="toolbar filters" hidden>
    <label class="search">⌕ <input id="search" type="search" placeholder="Найти тему, термин или занятие…" aria-label="Поиск занятий"></label>
    <div class="toggles" role="group" aria-label="Темы модуля">{"".join(filters)}</div>
    <label class="check-wrap"><input id="unfinished" type="checkbox"> Только непройденные</label>
  </div>
  {"".join(groups)}
  <p id="no-results" role="status" hidden>Ничего не найдено. Измените запрос или выберите другую тему.</p>
  </section>
  <section id="extras"><div class="section-head"><div class="eyebrow">МАТЕРИАЛЫ МОДУЛЯ</div><h2>Дополнительно</h2></div>
    <div class="extras"><article class="extra"><h3>Аудит школьного портала</h3><p>Подготовьте заключение по защите регистрации, входа и обмена сообщениями.</p><a href="case-28.html">Открыть итоговый кейс ↗</a></article>
    <article class="extra"><h3>Промежуточная аттестация</h3><p>Официальная аттестация проходит в личном кабинете курса.</p><a href="https://platforma-fa.ru/user/course/1460/20117">Перейти на платформу ↗</a></article></div>
  </section>
</main>''')


def build():
    theory, parts = load_theory()
    tasks, individual = load_tasks(parts)
    assessments = load_questions()
    for number in LESSONS:
        html = lesson_page(number, theory[number], tasks[number], individual[number], assessments.get(number, []))
        # Collapse space-only template lines while keeping Python examples intact.
        html = re.sub(r"(?m)^[ \t]+$", "", html)
        (ROOT / f"lesson_{number}.html").write_text(html, encoding="utf-8", newline="\n")
    (ROOT / "index.html").write_text(index_page(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
