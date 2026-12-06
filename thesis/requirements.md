# Requirements for the master's course work (КубГУ, магистратура, курсовая, весна 1 курс)

Source: `static/Требования_и_Пример_оформления_2026.docx` (section "Требования к выполнению курсовых и ВКР (магистратура) → Курсовая (весна 1 курс)", plus the sample layout and sample title pages in the same file).
Language of the thesis text: **Russian**. This file is in English for working use; Russian terms are the official ones.

## 1. Governing documents

1. Методические указания «Структура и оформление бакалаврской, дипломной и курсовой работ», 2021 (сост. Астапов М.Б., Карапетян Ж.О., Бондаренко О.А., Бондаренко В.В.). Title page: §2.1, p. 7.
   https://www.kubsu.ru/sites/default/files/insert/page/uchebno-metodicheskie_ukazaniya_struktura_i_oformlenie_magisterskoy_dissertacii_bakalavrskoy_diplomnoy_i_kursovoy_rabot.pdf
2. ГОСТ Р 7.0.100–2018 — bibliographic record and description (use it for the reference list). https://docs.cntd.ru/document/1200161674
3. ГОСТ 7.32–2017 — structure and formatting of a research report (use it for the Реферат: §5.3.2.2, §6.12). https://docs.cntd.ru/document/1200157208

Note: the docx sample says the text follows the 2019 edition of the guidelines; the list above says 2021. Treat the 2021 edition as current.

## 2. Requirements specific to "Курсовая (весна 1 курс), магистратура"

| Item | Requirement |
|---|---|
| Volume | **~30 pages** of the ПЗ (пояснительная записка), excluding code-listings appendices |
| Font | Times New Roman, **14 pt** |
| Line spacing | **1.5** |
| Margins | left **30 mm**, right **15 mm**, top **20 mm**, bottom **20 mm** |
| ПЗ contents | Реферат, Содержание, Введение, main-part sections, приложения with program-code fragments |
| Реферат | Per ГОСТ 7.32–2017 (§5.3.2.2, §6.12) |
| Содержание (TOC) | Subsection numbers are indented by **two characters** relative to section numbers; item numbers indented by **two characters** relative to subsection numbers |
| Page breaks | **Every structural element and every section of the main part starts on a new page** |
| Presentation | **No more than 12 slides**, talk length **5 minutes** |
| Norm control | **Done by the supervisor (научный руководитель)**, not by a separate norm-controller (for the thesis/ВКР in year 2 it is a separate normokontroler) |
| Title page | §2.1 of the guidelines, see §4 below |

Not required for the course work (only for the ВКР in spring of year 2): the separate review (рецензия), "Допустить к защите" block, ТЗ/schedule appendices as mandatory, a normokontroler signature. The sample file lists "Приложение 1. Техническое задание (ТЗ)", "Приложение 2. График выполнения задания" and "ОТЗЫВ руководителя" under the thesis/ВКР, not under the course work. Note: "ТЗ и график оформляются и подписываются при получении задания на курсовую работу (диплом)" — ask the supervisor whether ТЗ and schedule are expected for the course work.

## 3. Page layout (A4)

- Page size A4 (11906 × 16838 twips); margins 1701 / 850 / 1134 / 1134 twips (left / right / top / bottom) = 30 / 15 / 20 / 20 mm.
- Title page has no page number (`titlePg`); other pages are numbered in the footer, the title page counts as page 1.
- Body style: Times New Roman 14 pt, justified, spacing before/after 0, line spacing 1.5 (`line=360`), first-line indent 706 twips (about 1.25 cm).
- Chapter headings (level 1): Times New Roman 14, black, same paragraph settings. Each new chapter and each unnumbered structural element (РЕФЕРАТ, СОДЕРЖАНИЕ, ВВЕДЕНИЕ, ЗАКЛЮЧЕНИЕ, СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ, ПРИЛОЖЕНИЕ А, …) starts on a new page. Structural-element headings are centered, UPPERCASE.
- Code in appendices: monospace or TNR as in the sample (sample uses plain paragraphs, smaller spacing is acceptable); each appendix starts on a new page: "ПРИЛОЖЕНИЕ А" then a centered title, then a line like "Файл regex_detectors.py".

## 4. Title page (master's course work)

Taken from the sample for the master's course work (direction 02.04.02). Lines, top to bottom:

1. МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РОССИЙСКОЙ ФЕДЕРАЦИИ (centered)
2. Федеральное государственное бюджетное образовательное учреждение / высшего образования
3. «КУБАНСКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ»
4. (ФГБОУ ВО «КубГУ»)
5. Факультет компьютерных технологий и прикладной математики
6. Кафедра вычислительных технологий *(check: the bachelor's article used "Кафедра информационных технологий"; use the student's actual department)*
7. **КУРСОВАЯ РАБОТА**
8. Title of the work in capitals
9. `Работу выполнил ______ И. О. Фамилия` with "(подпись)" under the line
10. `Направление подготовки 02.04.02 — «Фундаментальная информатика и информационные технологии»` with "(код, наименование)" under; `курс 1`
11. `Научный руководитель` / `канд. техн. наук, доц. ______ И. О. Фамилия` with "(подпись, дата)"
12. Краснодар
13. Year (the sample says 2025; for this work use the actual year, 2026)

For the master's ВКР (not needed now) the page additionally has "Допустить к защите / заведующий кафедрой", "Руководитель ООП", "ВЫПУСКНАЯ КВАЛИФИКАЦИОННАЯ РАБОТА (МАГИСТЕРСКАЯ ДИССЕРТАЦИЯ)", "Направленность (профиль)" and "Нормоконтролер".

The student's direction, profile, supervisor's degree/name and department must be filled in by the user; do not invent them. Placeholders are fine until given.

## 5. Реферат (ГОСТ 7.32–2017) — structure from the sample

Heading "РЕФЕРАТ", then:

1. Line with volume data: `Курсовая работа N с., N ч., N рис., N табл., N источн., N прил.` (the sample for the ВКР: "Выпускная квалификационная работа 38 с., 4 ч., 29 рис., 1 табл., 8 источн., 4 прил.").
2. Keywords: 5–15 words/phrases in UPPERCASE, nominative case, separated by commas.
3. Text, in this order: object of research ("Объектом исследования ... является ..."); aim ("Цель работы: ..."); methodological base ("Методологическая основа исследования включает в себя ..."); results ("В результате работы было разработано ..."); scientific novelty ("Научная новизна работы заключается в том, что ..."); findings/conclusions.
4. One page.

## 6. Introduction (Введение) — content required

The guidelines require the introduction to reflect (stated for the ВКР, use it for the course work too): relevance and novelty of the topic, the state of the art of the problem, grounds and input data of the work, **object and subject, aim, tasks, methods of research, theoretical and practical significance, possible use of the results**. The sample ВКР introduction contains, in order: Актуальность → Основная цель → "Для реализации поставленной цели предполагается решить следующие задачи:" (bulleted) → Объект → Предмет → Информационная база и методологическая основа → Научная новизна → Теоретическая и практическая значимость.
(The bachelor's article from the user, see `style_guide.md`, uses a shorter introduction ending with a chapter-by-chapter description; for the master's work follow the full list above.)

## 7. Main body

- Sections numbered `1`, `1.1`, `1.1.1`. In the sample: chapter 1 — general theory; 2 — mathematical statement; 3 — implementation (program description, modules); 4 — analysis of efficiency (experiments, figure and table). Followed by Заключение, Список использованных источников, Приложения.
- Figures: caption centered **under** the figure: `Рисунок 1 – Название`. Tables: caption above: `Таблица 1 – Название` (sample uses a hyphen/dash). Each figure/table is referred to in the text before it appears ("представлен на рисунке 1").
- Formulas: on their own line, centered or left, number in parentheses at the right edge `(1)`; followed by "где" and the explanation of each symbol on separate lines, ending with `;` and the last with `.`.
- Lists: introduced by a sentence ending with a colon; items start lowercase and end with `;`, the last with `.` (sample uses either dashes or bullets).
- Citations in text: `[N]`, numbers in order of first appearance.

## 8. Reference list (Список использованных источников)

- Numbered, in order of appearance in the text; format per ГОСТ Р 7.0.100–2018. Sample formats (with the text type marker):
  - Book: `Фамилия, И. О. Название / И. О. Фамилия. — Город : Издательство, год. — N с. — ISBN ... — Текст : непосредственный.`
  - More than three authors: first author, then `[и др.]`.
  - Website: `Название : [сайт]. — Год. — URL: ... (дата обращения: ДД.ММ.ГГГГ). — Текст : электронный.`
  - Journal article: `Автор. Название / Автор. — Текст : непосредственный // Журнал. — Год. — Т., вып. — С. 139–146.`
  - Online article: add `— Текст : электронный`, `URL: ...`, `(дата обращения: ...)`.
- Source count: the sample ВКР has 8; the user's bachelor's article had 43. For a ~30 page course work, aim for roughly 15–20 relevant sources, mixed Russian and foreign.
- Include the project repository as a source if useful.

## 9. Appendices

- "приложения с фрагментами кода программы" are mandatory. Each is `ПРИЛОЖЕНИЕ А`, `Б`, `В`, … (Cyrillic letters), a centered title ("Основная программа", "Файл ..."), then the code of the named file.
- Keep fragments to key files only (regex detectors and checksum validators, the ruBERT NER wrapper, span merging, anonymization with declension), not the whole repository.

## 10. Defence

- Presentation: ≤ 12 slides, talk 5 minutes.
- Norm control through the supervisor.

## 11. Checklist before handing in

- [ ] ~30 pages of ПЗ (count from the title page, excluding code-listings appendices)
- [ ] Margins 30/15/20/20 mm, TNR 14, spacing 1.5, first-line indent ~1.25 cm
- [ ] Title page per §4, no page number on it
- [ ] Реферат per ГОСТ 7.32 with correct counts (pages, figures, tables, sources, appendices)
- [ ] Содержание with indented sub-levels (two characters per level)
- [ ] Every structural element and chapter starts on a new page
- [ ] Introduction contains relevance, aim, tasks, object, subject, methods, novelty, significance
- [ ] Every figure/table numbered, captioned and referenced
- [ ] References in ГОСТ Р 7.0.100–2018, all cited in text
- [ ] Appendices with code fragments
- [ ] Presentation ≤ 12 slides, 5 minutes
- [ ] Open question to the user: ТЗ and schedule appendices needed? Department name? Supervisor name?
