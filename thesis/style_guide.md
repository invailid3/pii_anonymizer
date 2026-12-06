# Style guide extracted from the bachelor's thesis

Source: `static/ПМ43_ОрличеняАВ_2026.docx` — «Разработка прототипа системы управления обучением с использованием искусственного интеллекта» (ВКР бакалавра, КубГУ, 2026; 58 pages, 17 figures, 4 tables, 43 sources). It is the author's own previous work; the new master's course work must read like its sequel in tone, structure and level of detail, but on the PII anonymization project (hybrid rules + ruBERT NER + case-aware replacement module). Formal requirements are in `requirements.md`.

Write the thesis text in **Russian**.

## 1. Overall structure of the source

1. Title page (university header, "Допустить к защите", work type in capitals, title in capitals, author, direction, profile, supervisor, norm-controller, Краснодар, year)
2. РЕФЕРАТ (one page)
3. СОДЕРЖАНИЕ
4. ВВЕДЕНИЕ
5. Глава 1 – review of the subject area and state of the art (theory, definitions, classification, existing applications, methods/techniques)
6. Глава 2 – design: requirements, process analysis, architecture, technology choice
7. Глава 3 – implementation + research/experiments (client, server, integration of external services, then the experimental part with comparison tables)
8. ЗАКЛЮЧЕНИЕ
9. СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

Three chapters, each 3–6 numbered subsections (1.1, 1.2 …). Chapter 1 ≈ 35 % of the volume, chapter 2 ≈ 25 %, chapter 3 ≈ 40 %.

## 2. Part-by-part patterns

### Реферат
- Opens with `Выпускная квалификационная работа содержит N страниц, N рисунков, N таблицы и N источников.` (for the course work: `Курсовая работа содержит ...`).
- Keywords: UPPERCASE, comma-separated, ends with a period: `ПЕРСОНАЛЬНЫЕ ДАННЫЕ, ОБЕЗЛИЧИВАНИЕ, РАСПОЗНАВАНИЕ ИМЕНОВАННЫХ СУЩНОСТЕЙ, ОБРАБОТКА ЕСТЕСТВЕННОГО ЯЗЫКА, ТРАНСФОРМЕР.`
- Then three short paragraphs: `Объектом исследования являются ...`; `Цель ... работы – разработка ...`; `Целевым результатом работы является совокупность программ, ..., позволяющая обнаруживать в тексте персональные данные и заменять их безопасными эквивалентами.`.

### Введение
Pattern, in order:
1. Paragraph on the general trend ("Современные информационные системы накапливают большие объёмы текстов, содержащих персональные данные ..."), relevance stated through the risks of leaks and the need for automated anonymization tools.
2. Paragraph on the key technology direction and where the subject area sits ("Предметная область данной работы находится на пересечении ... , что определяет необходимость комплексного подхода ...").
3. "Данная выпускная квалификационная работа посвящена разработке ..., анализу особенностей ..., а также ...".
4. One paragraph per chapter: "Первая глава данной работы содержит обзор ...", "Вторая глава посвящена проектированию ...", "Третья глава содержит обзор процесса разработки, а также решения задачи ... и связанных с этим экспериментов."
5. Closing line: "Перечисленные выше главы совпадают также с задачами, которые решаются в данной выпускной квалификационной работе."

For the master's course work add (required by `requirements.md` §6): object, subject, aim, tasks, methods, novelty, practical significance.

### Chapter 1 (review)
- Starts with a definition of the key notion, with the admission that several definitions exist, then "Потому в рамках данной работы дадим понятие ..., которое под ним подразумевается."
- Lists areas/classifications as bulleted lists introduced by a sentence ending with a colon.
- History/development of the field in a short paragraph with years and names, then needs that came out of it ("Таким образом, к моменту ... сфера имела следующие потребности [8]:").
- Classification of applications by subject ("по следующим субъектам применения [9]").
- Review of concrete real-world cases, each as one paragraph with date, place, what was done, numeric result and a reference; also a critical remark ("Однако, стоит отметить, что ...").
- Review of techniques/methods: each technique gets one paragraph — name in italics-free plain text (English term kept in Latin), what it is, when applicable, an example in quotation marks «...», limitation.
- Ends the section with a summary of a "universal algorithm" or list of key points ("Таким образом, используя рассмотренные методы возможно составить ... Он состоит из следующих шагов:").

### Chapter 2 (design)
- Process analysis: description of the main process in one dense paragraph (actors, inputs, outputs), "Таким образом возможно составить схему «черный ящик» ..., представленную на рисунке 1.", then decomposition into subprocesses as a bulleted list `«Название» – пояснение;`.
- Functional requirements as a table (Номер | Название | Роль), then "Исходя из представленных функциональных задач была составлена диаграмма вариантов использования (use-case), представленная на рисунке 3." followed by activity/sequence diagrams.
- Non-functional requirements as bulleted list `Рациональность – ...;` (term – dash – explanation).
- Platform justification paragraph ("Платформой ... был выбран браузер, поскольку ...").
- Section "Внедрение ..." (the core research idea): list of tasks `... – данный способ относится к ...`, tied back to chapter 1 ("в соответствии с главой 1").
- Architecture: components, architectural style and why ("Была выбрана монолитная архитектура, поскольку она проста в понимании и использовании, а проблема масштабирования не критична в рамках разработки прототипа."), the ER diagram or data model, then a bulleted list of tools and versions, closing "Выбранные инструменты позволяют полностью удовлетворить поставленные требования и предоставляют низкую стоимость разработки."

### Chapter 3 (implementation and research)
- CLI/сервис: purpose, frameworks, why they fit, list of modules `name, который отвечает за ...;`, counts ("было реализовано 14 детекторов и 3 режима замены"), screenshots with figures.
- Сервер/демо: FastAPI-сервис и Streamlit-демо, comparison table of candidate models/services (criteria in rows, candidates in columns), decision paragraph "В соответствии с проведенным анализом был сделан выбор в пользу ..., который полностью удовлетворяет всем требованиям приложения.", integration steps, count of endpoints, version control and repository references as sources.
- Research: motivation → the naive baseline and its numbered problems (bulleted) → "Рассмотрим каждую проблему по порядку и предложим ее решение." → each solution with a concrete example, numbers (precision/recall/F1, leak rate) and screenshot → resulting pipeline as numbered list and as scheme → experiment design (configurations E1–E7 with abbreviations, criteria list, test set size, evaluation methods, how each criterion is computed) → results table → interpretation ("Исходя из результатов тестирования можно сделать вывод, что ...") → practical recommendation by text genre and PII category.

### Заключение
Three short paragraphs: (1) what was developed/analysed/studied, (2) what additionally was implemented and tested and what it showed, (3) technologies used. No new facts, no numbers beyond a few headline ones.

### Список источников
Mixed Russian and foreign sources, sorted in order of first citation, numbered. Types seen: books, journal articles with DOI, arXiv preprints, conference papers (NeurIPS, ACL, EMNLP), official reports, blogs/online guides with "(дата обращения: ДД.ММ.ГГГГ)", own GitHub repositories as the last items. Format per ГОСТ Р 7.0.100–2018 (see `requirements.md` §8).

## 3. Language and wording

- Register: formal academic Russian, impersonal. Past tense passive for what was done: "был использован", "было принято решение", "была составлена", "было реализовано", "были проведены тесты". Present tense for facts and description of the system: "Клиентская часть отвечает за ...", "Серверная часть взаимодействует с ...".
- First-person plural for guiding the reader: "Рассмотрим ...", "Обсудим каждый из них далее.", "Приведем пример ...", "выделим основные компоненты", "получим настройки, представленные на рисунке 11".
- Recurring connectors and phrases (reuse them):
  - "Стоит отметить, что ..."; "Также стоит отметить ..."; "Отметим, что ..."
  - "Таким образом, ..."; "Исходя из ... можно сделать вывод, что ..."
  - "Как было рассмотрено в первой главе ..."; "Как было сказано ранее ..."; "в соответствии с главой 1"
  - "В рамках данной работы ..."; "Далее в работе будут рассмотрены ..."
  - "Однако ..."; "При этом ..."; "В том числе ..."; "В свою очередь ..."; "Притом ..."
  - "Данный подход/способ/алгоритм ..."; "Данная техника может применяться в случае ..."
  - "Для решения данной проблемы ..."; "Рассмотрим каждую проблему по порядку и предложим ее решение."
  - "..., что позволяет ..."; "..., что существенно облегчило задачу ..."
  - "представлен(а/о) на рисунке N", "(рис. N)", "в таблице N", "приведен в таблице N".
- Foreign technical terms stay in Latin letters without quotes at first use (fine-tuning, token classification, named entity recognition, BIO, F1-score, leak rate); give the Russian explanation in the same sentence or in brackets. Abbreviations are introduced once in brackets: "искусственный интеллект (ИИ)", "персональные данные (ПД)", "распознавание именованных сущностей (NER)".
- Sentence length: medium to long, 20–40 words, usually one thought per sentence; paragraphs of 3–7 sentences. No rhetorical questions. No "я", no emotive words.
- Quotations of prompts, user inputs and examples use Russian guillemets «...» with a final period inside: «Иванов Иван Иванович, 12.03.1985 г.р., проживающий по адресу ...».
- Numbers: percent written as the word "процентов" in running text ("90 процентов обращений"), decimals with a dot in tables (0.11) and with a comma in running prose is acceptable; ranges with an en dash (5–10); units with a space.
- Tools and versions are named plainly ("python версии 3.11", "FastAPI", "Streamlit", "rubert-tiny2").
- Justifications are always stated: "..., поскольку ...", "..., т.к. ...".
- Admit limitations openly ("Ключевым недостатком является большая стоимость относительно других методов.").
- Each paragraph before a figure introduces it; each figure caption states what is shown and, for screenshots, the source: "скриншот демо-интерфейса Streamlit".

## 4. Layout and numbering conventions

- Chapter heading: `1 Название` style with Heading 1 (the source uses automatic numbering for level 1 and 2); subsections `1.1 Название` Heading 2; no third level was used. Headings are not bold and not underlined in this document; heading text is sentence case (not all caps) except unnumbered structural headings, which are centered UPPERCASE.
- Formatting: Times New Roman 14, justified, 1.5 spacing, first-line indent 1.25 cm, no space between paragraphs. See `requirements.md` §3.
- Lists: bulleted/dashed, left indent 720 twips (1.27 cm), lowercase items ending with `;` and `.` at the last item.
- Figures: image centered, caption centered below, `Рисунок N – Описание` (en dash with spaces), continuous numbering through the whole work (not per chapter).
- Tables: caption `Таблица N – Описание.` above the table, continuous numbering; header row with criterion/column names; table text may be smaller than 14 pt (the source tables are compact).
- Formulas: own line, formula centered or left, number `(N)` right-aligned, then "где" and symbol explanations as separate paragraphs ending with `;`/`.`. Reference to a formula in text: "представленной формулой (1)".
- Citations: `[N]` or `[N, M]` after the claim, before the period. Roughly one citation per 2–3 sentences in chapter 1; fewer in chapters 2–3 (own work and own repositories cited at the end).

## 5. Mapping to the PII anonymizer project (proposed skeleton for ~30 pages)

Working title (adjust with the supervisor): **«Разработка гибридной системы поиска и обезличивания персональных данных в русскоязычных текстах»**.

| Part | Content | Pages |
|---|---|---|
| Титульный лист, Реферат, Содержание | per `requirements.md` | 4 |
| Введение | relevance (growth of Russian-language text data, risks of PII leaks, 152-ФЗ «О персональных данных», limits of manual anonymization), aim, tasks, object/subject, methods, novelty, significance | 2 |
| **1 Обзор методов обнаружения и обезличивания персональных данных** | 1.1 персональные данные, категории и нормативная база; 1.2 задача NER и подходы к распознаванию (правила, словари, классические ML, трансформеры); 1.3 методы обезличивания и замены (маскирование, токенизация, псевдонимизация, склонение); 1.4 обзор инструментов и аналогов (Microsoft Presidio, Philter, i2b2 2014, Natasha, GLiNER); 1.5 выбор подхода | 7 |
| **2 Проектирование системы** | 2.1 постановка задачи и формализация (обнаружение, обезличивание, метрики); 2.2 функциональные и нефункциональные требования (таблица + use-case); 2.3 схема разметки BIO и типы ПД; 2.4 архитектура гибрида (правила + ruBERT + модуль замены), данные и обучение; 2.5 выбор инструментов | 7 |
| **3 Реализация и исследование** | 3.1 детекторы на правилах и валидаторы контрольных сумм; 3.2 генератор синтетики и сборка набора данных; 3.3 дообучение модели; 3.4 слияние спанов и обезличивание с поддержкой падежей; 3.5 эксперименты E1–E7, метрики и обсуждение ограничений | 7 |
| Заключение | | 1 |
| Список источников | 15–20 items | 2 |
| Приложения А–В | code fragments: regex detectors and validators, span merging, anonymization with declension | 3–5 (сверх объёма) |

All maths and numbers in the thesis must come from the actual code and runs in `pii/` (constants in `pii/config.py`) and from `docs/design.md` and `docs/milestones.md`; experiment numbers (E1–E7) must be measured by running the project, never invented.

## 6. What to do when writing

1. Read this file and `requirements.md` before producing any thesis text.
2. Produce the text in Russian, chapter by chapter, in Markdown source under `thesis/` (e.g. `thesis/01_intro.md`, `thesis/ch1.md` …), then assemble a .docx with the layout from `requirements.md` §3.
3. Reuse the wording patterns of §3 but do not copy any sentence of the bachelor's thesis verbatim.
4. Every figure/table/formula is numbered and referenced from the text; figures needing screenshots or diagrams are flagged as TODO for the user.
