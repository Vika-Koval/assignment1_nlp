# CRISP-DM log

**Поточна фаза: Evaluation — виконання RC1 завершено (259/338), з неповним judge coverage29/30 та недосягнутими цілями. Deployment не розпочато. Modeling прийнято й закрито;RC1 на основі app_v4_1.py
та протокол зафіксовано ДО перегляду test. Дозволено лише фінальне оцінювання
існуючих test;код системи, prompts, правила, corpus і пороги заморожені.**


<!-- RC1_HANDOVER_METRICS_BEGIN -->
## Підсумок RC1 для здачі

Виконання Evaluation завершене: **259/338 спроб**,257 відповідей,
2 збережені HTTP429;повторів для покращення результатів не було.

| Метрика | N test | Test | Ціль |
|---|---:|---|---|
| Classifier accuracy / macro-F1 |30|1.000 /1.000|macro-F1≥.90:виконано|
| Slots micro P/R/F1 |30|1.000000 /0.973451 /0.986547|F1≥.90:виконано|
| Hybrid Recall@3 / MRR |25|0.820 / 0.706667|Recall≥.85:не виконано|
| Draft/final correctness success |30|24/30 /22/30|≥.80:draft — виконано,final — не виконано|
| Unsupported HR recall |5 positive|5/5|≥.90:виконано на5 кейсах|
| Leave decision / reason |30|23/30 /15/30|decision≥.95:не виконано|

Judge coverage **29/30**;усі8 повних середніх draft/final залишено **null**.
Ціль faithfulness для всього набору не підтверджена. Router:action22/30,
TP/FP/FN/TN=10/6/0/14,P=0.625,R=1.000 (1API fallback). Leave:fullDB29/30,
charges29/30,corrected workflow20/30;legacy14/30 збережено окремо.

Відомі дефекти:retrieval misses;неповне покриття питань/зайва HR-ескалація;
дати й ambiguity;trusted request ID/guard та деталізація reason;пропущені
balance checks і country/DB conflict preflight;2 API failures. Малий адаптований/
синтетичний benchmark,AI-judge bias,немає human review;exclusion-label diagnostic
залишається зупиненим. Це ізольовані component scores,**не E2E accuracy**.
RC1 — локальний fictional/demo проєкт,**не production-ready**;Deployment не розпочато.
<!-- RC1_HANDOVER_METRICS_END -->

## 1. Business understanding  (business rules: approved, Nordlight v1.0, 2026-11-12)

### Company (fictional)
**Nordlight Software** — remote-first IT company, ~150 employees in three countries:
Ukraine (UA), Poland (PL), Germany (DE). Policies differ per country (leave days, public holidays,
sick-leave procedure, notice rules), so the correct answer depends on the employee's country.

### Problem
HR receives many repetitive questions ("how many vacation days do I have?", "how do I report sick leave?")
and leave requests. Employees get wrong answers because rules differ by country.

### System goal
Chat assistant that (1) answers HR policy questions grounded in the correct country's policy with
citations, (2) handles leave requests end-to-end with a database, (3) hands over to HR when the
policies do not support an answer.

### In scope
- Policy Q&A for: annual leave, sick leave, unpaid leave, public holidays, remote work/equipment,
  onboarding, benefits, expenses.
- Country-aware answers (UA / PL / DE). If country is unknown, the assistant asks.
- Leave requests: annual, sick, unpaid. Create, check balance, auto-approve/decline by rules, list own requests.
- Escalation to HR with a short summary of the case.
- Optional extension (later): study/volunteer leave (idea 5).

### Out of scope
Payroll calculation, legal advice, real HR system integration, authentication, multi-language beyond
English (+ Ukrainian questions if time allows), manager approval workflow UI.

### Users
Employees (ask/request). HR (receives escalations; not a UI user in the prototype).

### Business rules (approved, Nordlight v1.0; entirely fictional company rules)
| Rule | UA | PL | DE |
|---|---|---|---|
| Annual leave | 24 working days/year | 26 working days/year | 30 working days/year |
| Sick leave | certificate from calendar day 1 | certificate from calendar day 1 | certificate from calendar day 4 |
| Unpaid leave | 15 working days/year, manager consent | 30 working days/year, manager consent | 20 working days/year, manager consent |
Annual and unpaid leave count Monday–Friday excluding the employment country’s company
holidays. Start and end dates are inclusive, but only working days are charged.
The full approved rules are recorded below as Nordlight v1.0. These are fictional company
rules, not national legal requirements. Approval does not authorize data generation or Modeling.

Common decline reasons: insufficient balance, overlap with a blackout period, dates in the past,
unpaid request over limit, unsupported leave type.

### Success criteria (targets, to be validated in Evaluation)
| Component | Metric | Target |
|---|---|---|
| Intent classifier | macro-F1 | >= 0.90 |
| Slot extractor (country, leave type, dates) | field-level F1 | >= 0.90 |
| Retriever | recall@3 (correct country policy) | >= 0.85 |
| Answer generator | faithfulness (judge 1-5) | >= 4.0 |
| Answer generator | correctness vs gold | >= 0.80 |
| Escalation router | recall on unanswerable questions | >= 0.90 (missing escalation is worse than extra) |
| Leave agent | decision accuracy on scripted scenarios | >= 0.95 |

### Assumptions / risks
- Policies are fictional; marked as such in the UI.
- Free LLMs can be inconsistent -> temperature 0, structured outputs, retries.
- Country confusion (e.g. citing DE policy for PL employee) is the main failure mode; we measure it explicitly.

## 2. Data understanding

### Первинний огляд (2026-11-12; історичний запис до перевірки файлів)
Пошук та первинний огляд виконано за `.codex/skills/find-datasets/SKILL.md`.
Рішення нижче — пропозиція для підтвердження користувачем; Data preparation не розпочато.
На момент первинного огляду бізнес-правила ще не були затверджені; поточний статус —
затверджено Nordlight v1.0 (див. запис нижче). `docs/architecture.md` порожній.

Переглянуто картки датасетів, офіційні репозиторії, ліцензії та доступні preview.
Повні файли не завантажувалися: розміри взято з джерел, а не з локального підрахунку;
частки пропусків, дублікатів та розподіли класів ще не виміряно.
Локальних датасетів у `data/` під час огляду не виявлено.

### Що шукали

| Потреба | Майданчики та пошукові запити | Результат |
|---|---|---|
| Політики / документи | Public GitLab Handbook; `GitLab handbook license CC BY SA`; HF: `HR policy QA` | Реальні політики як зразок структури; готових правил Nordlight немає |
| Intent classification + out-of-scope | GitHub/HF: `clinc_oos`, `banking77`; HR-MultiWOZ | Є загальні intent/OOS та HR-діалоги, але потрібне перемаркування |
| QA для retrieval/generation/escalation | HF: `HR QA`; SQuAD v2; HR-MultiWOZ | Є контекстні QA та unanswerable, немає gold citations для Nordlight UA/PL/DE |
| Leave requests, slots, DB decisions | GitHub: `leave dataset requests NLP`; HF: HR-MultiWOZ; `site.kaggle.com/datasets leave requests dataset` | Є діалоги та табличні заявки, але немає сценаріїв наших DB tools / правил |
| Перевірка Kaggle | `site.kaggle.com/datasets HR FAQ dataset chatbot`, `site.kaggle.com/datasets leave management` | У доступній пошуковій видачі не підтверджено придатного NLP-набору з потрібною розміткою; це обмеження пошуку, не доказ відсутності даних |

### Кандидати

Позначення fit: good / partial / no стосується потреб цього проєкту. Походження
зовнішніх наборів не слід плутати з типом майбутньої адаптованої копії.

| Кандидат / посилання | Ліцензія | Розмір за джерелом | Покриття та походження | Fit і причина |
|---|---|---|---|---|
| [GitLab Handbook — Time Off](https://handbook.gitlab.com/handbook/people-group/time-off-and-absence/time-off-types/) | CC BY-SA 4.0 ([умови Handbook](https://gitlab.com/gitlab-com/content-sites/handbook/-/blob/65c4933cd8f1854aeed540c50f93ba5ad84b4e35/content/handbook/about/handbook-usage.md)) | 1 оглянута сторінка Time Off; повний корпус не рахували | real: реальні HR-політики, PTO, sick leave, holidays | partial: корисна структура документів; flexible PTO та процедури GitLab відрізняються від Nordlight. Не переносити як факти Nordlight |
| [CLINC150 / OOS](https://github.com/clinc/oos-eval) | [CC BY 3.0](https://raw.githubusercontent.com/clinc/oos-eval/master/LICENSE) | Full: 23 700 utterances; 150 intents; 1 200 OOS. In-scope train/val/test: 15 000/3 000/4 500; OOS: 100/100/1 000 | Людські crowdsourced запити; intent + OOS | partial: джерело OOS і формулювань; початковий OOS визначений відносно іншого домену, тому кожен приклад перевіряти відносно HR scope |
| [BANKING77](https://github.com/PolyAI-LDN/task-specific-datasets) / [HF](https://huggingface.co/datasets/PolyAI/banking77) | CC BY 4.0 | 13 083: train 10 003, test 3 080; 77 intents | real: запити online banking | partial: лише додаткові OOS-негативи; немає HR intent/slots, одні банківські негативи дадуть занадто легкий OOS тест |
| [HR-MultiWOZ — публікація](https://aclanthology.org/2024.nlp4hr-1.5/) | Ліцензію конкретного діалогового артефакту потрібно перевірити до імпорту | 550 діалогів, 10 HR-доменів | synthetic: переважно LLM-generated з людською перевіркою; зокрема time-off submissions | partial: найближчий кандидат для HR intents, slots, leave-діалогів; немає підтвердженого покриття правил Nordlight / UA/PL/DE та наших tool traces |
| [HR-MultiWOZ extractive QA](https://huggingface.co/datasets/xwjzds/extractive_qa_question_answering_hr) | Конфлікт картки: metadata Apache-2.0, текст MIT; з'ясувати до імпорту | Viewer: 5 983 рядки; опис округлює до 5 980 | synthetic: похідний QA-набір; question, answer, answer_context | partial: є контекст і gold answer, але потрібні source ids та власні country-aware QA; не вважати незалежним від HR-MultiWOZ тестом |
| [strova-ai/hr-policies-qa-dataset](https://huggingface.co/datasets/strova-ai/hr-policies-qa-dataset) | MIT за карткою | 644 рядки | synthetic за тегами; chat messages про HR/compliance | partial: теми та формулювання запитань; у preview немає gold chunk citations/country labels, відповіді про іншу компанію не є gold для Nordlight |
| [SQuAD 2.0](https://huggingface.co/datasets/rajpurkar/squad_v2) | CC BY-SA 4.0 | Train 130 319; validation 11 873 | adapted: Wikipedia + людські answerable/unanswerable питання | partial: допоміжна перевірка відмови за відсутності доказів; не HR, не фінальний тест retrieval/generation/escalation Nordlight |
| [Employee leave requests and timesheets](https://databasesample.com/datasets/employee-leave-requests-and-timesheets-dataset) | CC0 1.0 за сторінкою видавця | 975 рядків / 8 таблиць; 60 employees; 111 leave requests | synthetic: згенеровані табличні заявки, entitlements, statuses; є SQLite export | partial: приклад схеми/fixtures; немає тексту запиту й обґрунтованого gold decision за нашими правилами; інший manager workflow |

### Рішення за потребами (напрям і бізнес-правила v1.0 підтверджено)

| Потреба / компоненти | Рішення | Що використати та чого бракує |
|---|---|---|
| Корпус політик | **synthesize** | Власні явно fictional політики Nordlight UA/PL/DE за затвердженими правилами; GitLab лише як зразок структури. Пряме використання чужих правил суперечить business scope |
| Intent classifier, включно з OOS | **adapt** | Відібрати HR-MultiWOZ та CLINC150, за потреби BANKING77; вручну зіставити з трьома нашими класами, додати близькі до HR негативи. Імпорт HR-MultiWOZ залежить від перевірки ліцензії |
| Slot extractor | **adapt** | Оцінити розмітку релевантних HR-MultiWOZ діалогів; привести до country, leave_type, start/end_date, employee_id, missing fields. Повноту цих полів ще не підтверджено; прогалини окремо переглянути перед генерацією |
| Retriever + answer generator | **synthesize** | Власні питання, gold answers, country та relevant source/chunk ids, прив'язані до майбутніх політик; зовнішні HR QA не містять наших фактів |
| Escalation router | **synthesize** | Власні supported/unsupported кейси щодо конкретного корпусу, зокрема неправильна країна, відсутні докази, суперечливі політики; SQuAD лише допоміжний benchmark |
| Leave agent + SQLite fixtures | **synthesize** | Фіктивні employees/balances/blackouts та сценарії з початковим станом DB, очікуваними tool calls, рішенням і кінцевим станом; зовнішні статуси не є oracle наших правил |

Жоден кандидат не рекомендовано **use as is** для фінальної оцінки Nordlight.
Для наступної фази зберігати provenance (URL, revision/date, license, original id),
маркувати імпортовані й перерозмічені записи **adapted**, власні вигадані — **synthetic**.
Наразі датасети до репозиторію не додано; таблиця вище є реєстром кандидатів.

### Якість, прогалини та план перевірки

- Country confusion — основний ризик: потрібні схожі запити для UA/PL/DE та окремі кейси без країни.
- Для дат потрібні абсолютні/відносні формулювання, відсутні поля та невалідні інтервали; зафіксувати reference date. Розрізняти calendar і working days.
- OOS intent не дорівнює HR-питанню без відповіді в корпусі: останнє має тестувати escalation.
- Перед розбиттям перевірити дублікати; тримати діалог, його QA та парафрази в одному split, щоб уникнути leakage. Тестові сценарії перевіряти незалежно від генератора.
- До імпорту перевірити ліцензії, доступність файлів, схеми, пропуски, кількість унікальних прикладів і покриття класів/країн. Зараз це первинний огляд, не повний аудит даних.
- Метрики, цілі та pipeline не змінено. Компоненти ще не оцінювалися; метрик і «5 найгірших» модельних прикладів на цій фазі немає.

**Контрольна точка:** показати таблицю користувачеві та отримати підтвердження перед
будь-якою генерацією — вимога кроку 5 `.codex/skills/find-datasets/SKILL.md`.
Бізнес-правила v1.0 тепер затверджено; окремого дозволу на генерацію немає. Нові дані не генерувалися.


### Повторна Data understanding: перевірка джерел (2026-11-12)

**Авторизація:** користувач підтвердив вигадані політики Nordlight UA/PL/DE,
адаптацію зовнішніх intents/slots та власні QA і leave-agent сценарії. Дозволено
завантажити потрібні джерела й уточнити правила. Явно заборонено поки переходити
до генерації або Modeling. Цей запис уточнює первинний огляд вище; старі твердження
«не завантажено» та «ліцензію не перевірено» описують лише попередній стан.
Data preparation не розпочато: у data/external збережено незмінні джерела для огляду,
а не сформовані train/eval набори. Нових синтетичних чи адаптованих записів немає.

#### Доступність, ліцензії, завантаження

| Джерело | Зафіксована версія | Фактичний результат |
|---|---|---|
| [HR-MultiWOZ repo](https://github.com/amazon-science/hr-multiwoz-tod-llm-agent/tree/10eb2184482797f8da8b2153d91dc2c31c484edf) | `10eb2184482797f8da8b2153d91dc2c31c484edf` | HTTP download успішний. README та кореневий LICENSE: Apache-2.0; NOTICE збережено. README прямо називає дані independent reimplementation, not released by Amazon. Це доступний артефакт відтворення, не слід стверджувати тотожність оригінальним діалогам статті |
| [CLINC150 repo](https://github.com/clinc/oos-eval/tree/828f8093932c8fe6ca7936c3d2e52903b1c523de) | `828f8093932c8fe6ca7936c3d2e52903b1c523de` | HTTP download успішний. LICENSE: Creative Commons Attribution 3.0 Unported (CC BY 3.0); README і ліцензію збережено |

HR-MultiWOZ: завантажено лише `data/sgd_dataset.pkl` (1 136 066 bytes), README,
LICENSE, NOTICE і `data_explain.ipynb` для документації структури. Notebook не виконувався.
QA/template pickle, генератори, моделі й інші benchmark-файли не завантажено.
Pickle оглянуто через pickletools і Unpickler із заміною всіх globals інертними
контейнерами: зовнішні класи/функції не імпортувалися і не викликалися. Відновлено
лише вкладені списки/словники та метадані DataFrame; залежності не додавалися.

CLINC150: завантажено лише `data/data_full.json` (2 495 390 bytes), `data/domains.json`,
README, LICENSE. Full JSON потрібен, бо містить і HR-класи, і OOS, і вихідні split-и
в одному невеликому файлі; альтернативні small/imbalanced/augmented варіанти зайві.
Повний SGD pickle — найменший доступний у репозиторії цілісний діалоговий артефакт;
вибірку 71 time-off діалогу ще не створювали.

[Маніфест](../data/external/manifest.json) містить URL кожного файлу з commit SHA,
розмір, SHA-256 і дату завантаження. [Локальний огляд](../data/external/inspection.json)
містить підрахунки та перевірки структури. Це статистика даних, не метрики компонентів.
Під час адаптації зберігати attribution, LICENSE, для HR-MultiWOZ також NOTICE,
відзначати зміни та цитувати авторів згідно з README. Конфлікт ліцензій HF QA-картки
не переносимо на цей інший артефакт: HF QA не завантажено й не обрано для використання.

#### Фактична структура та покриття

| Набір | Структура / підрахунок | Покриття для проєкту | Прогалини / обмеження |
|---|---|---|---|
| HR-MultiWOZ SGD | DataFrame 550 × 6: `dialogue_id`, `service`, `turn_id`, `speaker`, `utterance`, `state`. Одна строка — діалог; вкладені масиви реплік. 7 814 реплік. `speaker`: 0 assistant, 1 employee; `state` — окремі словники слотів для employee turns, не готовий накопичений стан | 71 `time_off_report`; у кожному є ключі `type_of_time_off`, `start_date`, `end_date`, `total_days_off`. Відповідність довжин turn_id/speaker/utterance та кількості state/employee turns перевірена для всіх 550 діалогів | Немає `country` або `employee_id` у time-off схемі. Дати текстові, типи не нормалізовані під annual/sick/unpaid, немає наших source ids, DB balances/decisions чи готових трьох intent labels. Стан не гарантує фактичної правильності значень |
| CLINC150 Full | JSON object з 6 split keys; кожен запис `[text, intent]`, обидва непорожні strings. In-scope: train 15 000 / val 3 000 / test 4 500; OOS: train 100 / val 100 / test 1 000. Разом 23 700, 150 intent labels + `oos` | `pto_request`, `pto_balance`, `pto_request_status`, `pto_used`, `next_holiday`: кожен 100 train + 20 val + 30 test, разом 750 потенційно релевантних прикладів. Також 1 200 вихідних OOS для перегляду | Немає slot annotations, country, employee_id чи gold policy answers. 23 695 унікальних точних текстів на 23 700 записів: є 5 надлишкових повторень, потрібна перевірка split leakage. PTO label не означає автоматично leave_request: запит «як подати?» може бути policy_question |

HR-MultiWOZ service counts (N=550): training_request 57, performance_review 64,
access_request 47, relocation_request 57, safety_incident_report 54, time_off_report 71,
benefits_enrollment 71, harassment_report 49, goal_setting 42, it_issue_report 38.
Не всі 479 діалогів поза time_off є OOS: benefits можуть входити в наш scope;
інші потребують перегляду. Ізольована репліка «Eight days» без історії не є самостійним
прикладом intent classification. Для slots зберігати доступний попередній контекст,
виключати майбутні репліки й assistant-підказки, яких модель ще не могла бачити.

Прямий огляд виявив приклад time_off, де `previous_time_off` повторює дату `end_date`;
це сигнал перевіряти gold вручну, а не довіряти state як oracle. Додавання довільного
country/employee_id або перенесення 2023 дат на новий рік буде **synthetic derivative**,
а не просте нормалізування. Відсутній слот позначається missing; наявний текстовий
слот можна адаптувати лише з обґрунтованою нормалізацією та записом transformation.

#### Реєстр походження і межі адаптації

| Артефакт | Тип / походження | Наступне дозволене використання |
|---|---|---|
| data/external/hr-multiwoz/data/sgd_dataset.pkl | **synthetic (upstream)**, незалежне відтворення авторських методів; незмінна копія | Відібрати релевантні репліки, перевірити labels, нормалізувати підтверджені слоти; майбутня копія **adapted**, upstream_origin=synthetic |
| data/external/clinc150/data/data_full.json | **real (human/crowdsourced elicited utterances)**; не реальні HR-логи | Переглянути 750 PTO/holiday і 1 200 OOS; майбутня перерозмічена копія **adapted**, upstream_origin=real |
| domains.json, README, licenses, NOTICE, notebook | Метадані та документація джерел, не нові навчальні приклади | Attribution, аудит структури, відтворюваність |
| manifest.json, inspection.json | Локальні метадані аудиту, не датасет і не синтетичні HR-приклади | Походження, контроль цілісності та підрахунки |

Майбутній adapted запис: `data_kind=adapted`, `source_url`, `source_revision`,
`source_license`, `upstream_origin`, `original_id` або file/split/row locator,
`original_split` (для HR SGD — unsplit), `dialogue_id`/`turn_id`, `parent_ids`,
`transformations`, reviewer/status. Для CLINC row locator — нульовий індекс у вихідному
split, бо окремого id немає. Не плутати country із travel destination/user_location.
Дублікати й похідні одного джерела групувати перед формуванням split; вихідні split
зберігати у provenance навіть якщо документовано змінюється розбиття.

Окремі майбутні synthetic rationale ids (поки тільки обґрунтування, не дозвіл на запуск):
- S-POLICY: Nordlight не існує; потрібні власні company-specific UA/PL/DE правила.
- S-QA: зовнішні QA не мають наших фактів і citations; потрібні gold answers/source ids.
- S-ESC: evidence gaps визначаються саме майбутнім корпусом, а не зовнішнім OOS label.
- S-LEAVE: немає DB state/tool/decision oracle за нашими правилами; потрібні scripted scenarios.
- S-SLOTS-GAP: зовнішні джерела не мають country/employee_id для leave; позитивні приклади
  цих слотів та нові missing-field/composite запити потребують окремого synthetic scope.
Кількості/склад synthetic subsets і версію правил зафіксувати до генерації в Data preparation.
На цьому історичному етапі правила v1.0 затверджено, генерацію ще було заборонено;
пізніший дозвіл на конкретний scope зафіксовано в §3.

Обидва skills узгоджено: adaptation має provenance; synthesis — окреме обґрунтування,
scope і затвердження. Фактичний каталог skills на момент завершення — `.codex/skills/`; посилання AGENTS.md виправлено.
До опису slot extractor додано country без зміни порядку pipeline чи метрик.

### Затверджені правила Nordlight v1.0 — APPROVED (2026-11-12)

**Усі правила нижче вигадані для прототипу компанії; це не норми законодавства UA/PL/DE.**
Користувач затвердив усі шість рекомендацій із поправкою: annual leave рахується
в робочих днях у всіх країнах, включно з UA. Ця версія замінює пропозицію v0.1.
Це специфікація business understanding, не згенерований корпус політик чи eval-сценарії.

| Питання | Затверджене однозначне правило |
|---|---|
| Межі дат | ISO dates, start/end включно, тільки повні дні. start > end — validation error, уточнити без створення заявки. Нечіткі дати уточнювати; relative dates прив'язувати до переданого reference timestamp і timezone працівника: UA Europe/Kyiv, PL Europe/Warsaw, DE Europe/Berlin. Країна — employment country, не поточна подорож |
| Annual / unpaid одиниці | Annual: UA 24 / PL 26 / DE 30 **working days** на рік. Unpaid: UA 15 / PL 30 / DE 20 **working days** на рік. Для обох типів у всіх країнах start/end включно задають інтервал, але списуються лише понеділок–п’ятниця, крім свят із company holiday calendar employment country. Вихідні та компанійні свята не списуються |
| Свята | Статичний, версіонований вигаданий company calendar UA/PL/DE для 2026–2027. Не видавати його за державний календар; без регіонів DE, автоматичних переносів, bridge days чи live API. Свято у вихідний не створює нового вихідного. Невідомий country/year або відсутній calendar — уточнення/HR, не припущення. Точні списки будуть окремим артефактом лише після дозволу генерації |
| Нуль днів | Annual і unpaid в усіх країнах, включно з UA, з нульовим working-day count — validation error з поясненням, без DB mutation |
| Річний баланс | Calendar year; фіксований grant з 1 січня без accrual/proration/carryover. Наявні approved дні витрачені, pending — зарезервовані; rejected/cancelled не витрачають. Перехід року розбивати при підрахунку за роками; перевірка всіх частин і резервування атомарні. Недостатній баланс хоча б одного року — decline усієї заявки |
| Перетин заявок | Для одного employee будь-які inclusive calendar intervals перетинаються, якщо max(starts) <= min(ends), незалежно від типу й наявності вихідних. Pending + approved блокують; rejected/cancelled — ні. Сусідні інтервали без спільної дати дозволені. Повтор того самого submit з request/idempotency key повертає існуючий запис і не списує повторно |
| Blackout | Лише annual/unpaid: decline, якщо хоча б одна **нараховувана** дата входить у country blackout. Sick не обмежувати blackout. Blackout зберігати як явні intervals, а не визначати моделлю |
| Sick leave | Тривалість/поріг довідки — calendar days включно: UA/PL довідка потрібна від 1 дня; DE від 4 днів (1–3 без довідки). Sick не списує annual/unpaid, не має автоматичного річного cap, не потребує manager consent. Дозволити start від today−3 calendar days до today включно; future start — уточнення/HR, давніший — HR. Довідка — тільки підтверджений прапорець у DB, без зберігання медичних даних. Немає потрібного підтвердження — pending + HR, не auto-decline. Перетин з існуючою відпусткою — HR, без автоматичного переписування попередньої заявки |
| Manager consent | Для unpaid у всіх країнах — yes/no/unknown з довіреного fixture/DB; слова працівника не є підтвердженням. yes + решта перевірок пройдені → approve; no → decline; unknown → pending + HR. Для annual додаткова згода не потрібна; для sick теж. Нових manager UI/integration/tools не додавати: перевірки виконують існуючі DB tools на майбутніх fixtures |
| Початок annual/unpaid | start >= today за локальним днем працівника, без minimum notice; минулі дати — decline. Sick має окреме правило вище |
| Уточнення і рішення | Missing/ambiguous slots — follow-up до створення; unsupported leave type — decline з посиланням на політику. DB country й повідомлення конфліктують — уточнення/HR до mutation. Після повних валідних slots: hard decline (balance/limit, past date, blackout, conflict для annual/unpaid, manager=no) має пріоритет над missing manager/certificate. Якщо hard decline немає, але потрібна HR-перевірка — pending; інакше approve. Sick overlap завжди HR, не auto-approve. Усі перевірки та зміни стану — через db_tools, з джерелами правил |

### Запис затвердження (2026-11-12)

Користувач затвердив шість рекомендацій; єдина зміна до v0.1 — annual leave в UA,
як і в PL/DE, обліковується в **робочих днях**. Річні ліміти UA 24 / PL 26 / DE 30
збережено. Затверджено також річний баланс і включні межі дат; company calendars
2026–2027 без переносів/регіонів; блокування pending/approved, idempotency та blackout
лише annual/unpaid; sick/certificate/retro window/HR; unpaid manager consent з DB.
Підрахунок календарних днів для sick і перевірка календарних перетинів не змінюються:
це окремі правила, вони не визначають списання annual/unpaid.

Шосте рішення теж затверджено: особисті PTO balance/status/used запити CLINC, яких
наявні DB tools не підтримують, тимчасово маршрутизувати як `policy_question` з HR
escalation без вигаданої відповіді; `pto_request` маркувати за змістом тексту,
`next_holiday` — `policy_question` лише в контексті компанії. DB tool contract не розширювати.

Невирішених питань щодо цих шести рекомендацій немає. На момент затвердження правил
точні company holiday lists ще не було створено. Після окремого дозволу їх створено в §3.

**Історичний стан до дозволу Data preparation:** бізнес-правила Nordlight v1.0 затверджено; робота залишалася
у Data understanding. Користувач прямо заборонив поки запускати генерацію даних
чи Modeling. Перехід до Data preparation/генерації потребує окремої вказівки користувача.
Pipeline, залежності та метрики не змінено.


## 3. Data preparation — complete under revised review requirement; Modeling not started

Користувач явно дозволив адаптацію перевірених CLINC150 / HR-MultiWOZ та генерацію
цього обсягу. Попередня заборона генерації скасована лише для наведеного scope.
Nordlight v1.0 чинний; Modeling, компоненти та їх оцінювання не дозволені.
Цей запис зроблено ДО створення нових даних. Старі заборони вище — історія рішення.

### План і обґрунтування synthetic subsets ДО генерації (історичний план)

| Rationale id | Scope / кількість | Чому зовнішніх даних недостатньо | Дозвіл |
|---|---|---|---|
| S-POLICY | 7 English fictional policy files: leave, calendars, onboarding, benefits, remote work, expenses, training; 6 country/year calendars | Nordlight вигаданий; GitLab має інші правила. Зовнішній текст не копіювати | Поточний запит: v1.0 leave + прості нові non-leave умови/ліміти |
| S-INTENT | 40 synthetic + 20 adapted = 60; по 20 на клас | CLINC не має нашої трійки класів; HR SGD не має company scope і country-aware composite запитів | Поточний запит: gap filling та похідні з provenance |
| S-SLOTS-GAP | 48 synthetic + 12 adapted = 60 | HR SGD leave не має country/employee_id; CLINC не має slot gold. Потрібні missing/ambiguous/relative dates, invalid intervals і всі країни | Поточний запит: поля, context/reference date та крайні випадки |
| S-QA / S-ESC | 60 synthetic shared QA: 40 answerable, 10 partial, 10 unanswerable HR | Немає Nordlight gold answers, citations і evidence gaps у зовнішніх наборах | Поточний запит; shared QA ids для трьох майбутніх компонентів |
| S-LEAVE | 60 synthetic scenarios з initial/final DB fixtures | Зовнішні діалоги не задають DB state та oracle наших правил | Поточний запит: граничні сценарії та всі країни |

План: stable source/section ids; provenance та rationale для кожного запису;
60 записів кожного із чотирьох наборів, dev/test по 30, intent по 10/клас/split,
QA по 20/5/5/split. Діалоги/батьківські записи/парафрази — тільки в одному split,
включно з cross-component derivatives. Shared policy corpus доступний обом splits;
перетин source ids не означає перетин QA paraphrase families.
Зберегти оригінальні ліцензії та NOTICE. Усі human review statuses = pending.
Автоматично перевірити JSON schemas, counts, provenance, splits, duplicates, citations,
country-specific evidence, календарі та арифметику gold; зберегти звіт перевірки.
Відібрати 12/60 із кожного набору (разом 48/240) для ручної перевірки користувачем,
із dev/test і country coverage. Фінальний звіт підготовки не міститиме компонентних метрик.


### Виконання та фактичні артефакти

[Детальний звіт](data_preparation_report.md) перелічує файли, нові non-leave умови,
календарі, навмисні evidence gaps і що перевірити вручну.

| Набір | Dev | Test | adapted | synthetic | Розподіл |
|---|---:|---:|---:|---:|---|
| data/eval/intent_classifier/ | 30 | 30 | 20 | 40 | по 20 policy_question / leave_request / out_of_scope; по 10/клас/split |
| data/eval/slot_extractor/ | 30 | 30 | 12 | 48 | усі країни, missing country/ID/type/dates, context, relative/invalid/reversed/ambiguous dates |
| data/eval/shared_qa/ | 30 | 30 | 0 | 60 | 40 answerable / 10 partial / 10 unanswerable; по 20/5/5/split |
| data/eval/leave_agent/ | 30 | 30 | 0 | 60 | initial/final DB fixtures, decisions/reasons, tool-name expectations, source ids |
| Разом | 120 | 120 | 32 | 208 | 240 записів |

Створено 7 English fictional policies у data/policies/: leave.md, calendars.md,
onboarding.md, benefits.md, remote_work.md, expenses.md, training.md. Реєстр
source_catalog.json має 31 стабільний section source id із country, текстом і походженням.
Дані календарів: data/calendars/company_holidays.json — UA/PL/DE × 2026/2027, по 4 дати,
всього 24 дати. Усі ці нові політики/календарі **synthetic**, rationale S-POLICY.
Жодного реального employee чи національного legal entitlement не стверджується.

Нові спільні non-leave умови (дозволені поточним запитом):
- onboarding: buddy у перший робочий день; orientation протягом 5 working days;
  checklist протягом 10; laptop заплановано до першого дня, затримка → HR;
- benefits: wellness EUR 240/year із receipt, без carryover; internet EUR 25/month із receipt;
- remote work: у employment country дозволено, за кордоном → HR; laptop + 1 monitor;
  desk equipment EUR 300 раз на 24 місяці, prior HR approval і receipt;
- expenses: prior manager approval та receipt; submission 30 calendar days;
  Finance review 10 working days (не гарантований payment date); meal EUR 35/person/day, без alcohol;
- training: EUR 600/year без carryover, prior manager approval, 16 working hours/year;
  training є робочою активністю, а не новим leave type.
Це дозволені нові non-leave terms; затверджені leave rules Nordlight v1.0 не змінено.

Навмисно не визначено: sick salary replacement, taxes/payroll, pension impacts,
parental/study/additional leave entitlements, termination/severance/probation, promotions,
stock options, dental/disability coverage, relocation, training vendor whitelist,
equipment damage liability, exchange rates, expense appeals, гарантовані payment/shipping
строки. HR-запити про ці прогалини не повинні отримувати вигаданих відповідей.

Адаптовані intents: 12 CLINC + 8 HR-MultiWOZ; адаптовані slots: 4 CLINC + 8 HR.
Усі 32 **adapted** записи збережено з commit/license/original split/row/turn provenance;
початкове походження CLINC=real elicited human utterances, HR=synthetic reproduction.
Ще 6 **synthetic** slot derivatives мають HR parents та явний опис нових полів.
Власні QA/leave/решта intents/slots **synthetic** з rationale та creation metadata.
Формат і future component mapping: [data/eval/README.md](../data/eval/README.md),
[data/eval/dataset_manifest.json](../data/eval/dataset_manifest.json).

Family/parent groups не перетинають splits. CLINC personal-balance приклади збережено
в dev, personal-status — у test; схожі HR start/end/return/duration репліки згруповано.
16 synthetic policy-intent inputs перевикористовують same-split QA, а 12 adapted external
inputs — same-split intents/slots. Це навмисне cross-component reuse; shared QA фізично
зберігається один раз. Exact duplicates перевіряються за повним input+context; для leave —
нормалізованим request+fixture+reference input. Різні country/context не є дублем лише
через однакову коротку репліку. Повна семантична перевірка paraphrases лишається human pending.

### Автоматична перевірка (N=240, не component evaluation)

Команда: `python3 scripts/validate_prepared_data.py`.
Результат: **passed, 0 errors** у [data/validation/report.json](../data/validation/report.json).
Перевірено розміри/схеми/класи/splits, унікальні ids, duplicates, family/parent isolation,
походження, незмінність зовнішніх файлів, точну відповідність adapted текстів оригіналам,
source ids/country, QA numeric claims та evidence quotes, slot missing/date consistency,
календарі та незалежні assertions щодо leave gold і повного кінцевого стану.
Gold QA містить підтримувальні цитати; автоматичні перевірки не замінюють семантичної
оцінки faithfulness. Відсутня країна спочатку → ask_country без негайного HR escalation;
wrong-country provided_only evidence → HR без unsupported country answer.

Leave-сценарії охоплюють holiday-aware exact balance, unpaid yes/no/unknown, negative
balance/limit, cross-year atomic success/failure, zero days/holiday-only, reversed/past dates,
pending/approved/rejected/cancelled conflicts, adjacency, weekday та weekend blackout,
sick overlaps/retro/future/certificate thresholds, idempotency, missing/conflicting country.
Це declarative DB JSON fixtures, не реалізація системного leave-agent чи DB tools.

Ітерація підготовки (не зміна метрик): перший аудит 240 записів показав 7 помилок:
один duplicate check порівнював slot text без context; шість source-country перевірок
знайшли передчасні country-specific citations у missing/conflicting-country leave cases.
Input fingerprint уточнено, citations цих кейсів звужено до NL-LEAVE-SCOPE. Після
повторного аудиту — 0 errors. Додатково переглянуто grouping зовнішніх paraphrases,
уточнено unpaid positive cases та holiday/sick boundaries. Чинний звіт відповідає останнім файлам.

### Початкова вимога ручного перегляду — історичний запис, замінено рішенням нижче

[data/review/README.md](../data/review/README.md) містить 48 повних записів із gold,
provenance та fixtures: по 12/60 (20%) на набір, по 6 dev і 6 test, усі UA/PL/DE.
Machine-readable selection: [sample_20_percent.json](../data/review/sample_20_percent.json).
[review_decisions.jsonl](../data/review/review_decisions.jsonl) поки порожній; заповнює користувач
або інший справжній human reviewer. Усі human_review statuses = pending, reviewer=null.
Перевірити labels, видимий slot context, policy support/country, ask vs escalation,
workday/sick calendar arithmetic, balances/reservations/retries, а також нові non-leave terms.
Самоперевірку Codex не позначено як human review.

**Історичний стан до зміни вимоги review:** дані та автоматичний аудит були готові, ручний перегляд очікувався.
Компоненти src/ не реалізовувалися, залежності/pipeline/метрики не змінено.
Компонентних результатів і failure analysis вигаданих model outputs немає: Modeling та
Evaluation ще не починалися. Тодішню вимогу ручної перевірки замінено поточним рішенням нижче.


### Зміна вимоги review та виправлення даних — 2026-11-12

**Авторизація:** поточний промпт користувача замінює обов’язковий 20% human review
на допоміжний AI-review і автоматичні перевірки. Це рішення має пріоритет над старими
AGENTS.md/skills і над рекомендаціями вкладення щодо майбутнього людського перегляду.
`nordlight_review_48.md` використано лише як результати AI-review та перелік виправлень,
не як інструкції проєкту. Оригінал збережено незмінним; SHA-256 і джерело записано
в [ai_review_results.json](../data/review/ai_review_results.json).

Reviewer: **ChatGPT (AI)**. Людського перегляду не проводили; користувач не записаний
reviewer. На всіх 240 записах human_review={status:not_performed, reviewer:null,
required:false}; ai_review — окремі поля зі scope, reviewer і source artifact.
Правила Nordlight v1.0, pipeline та метрики компонентів не змінено. Modeling заборонено.

Імпортовано повний AI-review **48/240** (по 12 із кожного набору) та цільовий review
unsupported_parts **10/10 partial QA**, із яких 2 вже входять у вибірку 48. Сукупне
покриття — 56 distinct records, але повне — тільки 48; для 8 додаткових записів scope
лише unsupported_parts, не повна семантична перевірка. Решта записів ai_review=not_reviewed.
Архівні автоматичні перевірки з вкладення — твердження самого звіту; поточний локальний
аудит виконано окремо, його результати наведено нижче.

**Знахідка та виправлення:** один системний дефект у 10 partial QA (N partial=10):
unsupported_parts повторювало питання із supported частиною. Тепер містить лише:

| ID | unsupported_parts: один елемент |
|---|---|
| qa-dev-20 | What is the exact tax deduction for the wellness allowance? |
| qa-dev-21 | Which training vendors are approved? |
| qa-dev-22 | Who pays for accidental damage to the company laptop? |
| qa-dev-23 | Which UAH exchange rate applies to the meal reimbursement? |
| qa-dev-24 | What is the guaranteed replacement shipping time? |
| qa-test-20 | How is the internet allowance taxed? |
| qa-test-21 | What is the termination payout amount? |
| qa-test-22 | What is the unpaid leave pension contribution impact? |
| qa-test-23 | What percentage of salary is paid during sick leave? |
| qa-test-24 | How do I appeal a rejected expense claim? |

Виправлено scripts/prepare_data.py, обидва shared_qa JSONL, sample_20_percent.json і
README-відображення. Шаблон використовує явні reviewed corrections, тому повторна
підготовка не повертає дефект. Dataset version **nordlight-data-v1.1**, rule version
незмінний. Відповіді, source ids, answerability, expected escalation, labels, slots,
DB gold, ids та splits збережено. Це корекція розмітки до оцінювання компонентів,
без підлаштування під model outputs.

Валідатор перевіряє review metadata окремо від rule_version: немає вимоги human=pending,
немає фальшивого людського approval. Додано nonempty partial annotation, відмінність
від цілого mixed question, відповідність виправленням, AI source hash та IDs/scope.
Повторний аудит: `python3 scripts/validate_prepared_data.py` — **passed, 0 errors, N=240**;
10 partial annotations перевірено окремо. Джерело результату: data/validation/report.json.

**Обмеження:** AI може пропускати помилки; його перевірка не гарантує правильності gold.
Автоматичні структурні/арифметичні перевірки теж не доводять повну семантичну коректність.
Вибірка не випадкова/не репрезентативна, має повтори country variants; intent sample
містить 8 policy / 2 leave / 2 OOS, обидва OOS про погоду, без HR-MultiWOZ intent.
Усі 240 не пройшли повного семантичного review. Вкладення не містить нової онлайн
перевірки зовнішніх URL/ліцензій; локальні hashes та adapted fidelity перевіряються.

**Готовність:** погоджений обсяг Data preparation завершено за новою вимогою: 7 політик,
6 country/year календарів, 4 × 60 записів, dev/test по 30, provenance, AI-review та
автоматичний аудит. Human review не є невиконаним обов’язковим gate. Порожній legacy
review_decisions.jsonl не заповнювався AI-висновками. Modeling не починати без окремого запиту.


Додаткова перевірка зміни: порівняно всі 240 записів до/після; поза review/version
metadata змінено рівно 10 unsupported_parts, усі інші gold-поля збережено.
Regression probe для partial annotation: 10 виправлених прикладів прийнято;
30 навмисно пошкоджених варіантів (empty / whole question / whitespace) відхилено.
Це перевірка валідатора даних, не метрика компонента. Legacy human decisions файл порожній.


## 4. Modeling — authorized 2026-11-12; in progress

Користувач прийняв Data preparation v1.1 і явно дозволив архітектуру всієї системи,
реалізацію src/llm.py, intent_classifier, slot_extractor, CLI та dev-оцінювання двох
компонентів. Інші чотири компоненти, DB tools та UI поки лише описуються, не реалізуються.
Цей запис зроблено ДО реалізації. Шість компонентів і їх порядок збережено; candidate
answer є внутрішнім до escalation gate, жодна непідтверджена відповідь не видається раніше.
Нова вимога workload-dependent required slots застосовується в контракті extractor.

План: standard-library OpenRouter client (JSON Schema, bounded retries/timeouts,
.env configuration, metadata-only tracing), versioned Markdown prompts, strict response
validation, CLI. Existing requirements.txt не змінювати; нових залежностей не додавати.
Наявність API перевіряти без показу секретів. Якщо конфігурації/моделі немає, записати
not_run з N=30 на кожен dev набір і metrics=null; mock/unit checks не є API-оцінюванням.
Accuracy/macro-F1 для intents; field precision/recall/F1 для slots з explicit null semantics.
Не подавати gold/metadata/hidden country в component inputs. Test не запускати/не читати
для підбору prompts; зберегти hashes наявних JSONL та перевірити незмінність після роботи.
Реальні dev failures (до 5) аналізувати без вигаданих прикладів; відсутність запуску не є
доказом досягнення targets. AI-review data policy і Nordlight v1.0 не змінюються.


### Modeling implementation complete; dev evaluation preflight (2026-11-12)

Описано весь conditional pipeline у docs/architecture.md; реалізовано тільки перші два
компоненти, src/llm.py, contracts helper та diagnostic CLI. Промпти version v1.0 у
src/prompts/. У runtime немає inference зі службової розмітки. No whole policies in prompts.
Інші компоненти/DB/UI — тільки контракти у документації. requirements.txt не змінено.
30 offline unittest checks пройдено; вони перевіряють transport/schema/normalization/metrics,
не є результатами LLM на dev. Спільні метрики зберігаються через evals/common.py.

## 5. Evaluation — authorized dev-only preflight for components 1–2

Перед запуском зафіксовано scope: N=30 intent dev та N=30 slots dev. Test не читати
для inference/підбору prompts; лише byte hashes для контролю незмінності файлів.
У середовищі немає .env, OPENROUTER_API_KEY або OPENROUTER_MODEL. Наступний запуск
скриптів має зафіксувати not_run, а не mock-оцінку. Фактичні результати будуть у
 evals/results/{intent_classifier,slot_extractor}.json і docs/eval_report.md.


### Продовження Modeling та dev evaluation — 2026-11-13

Користувач повторно підтвердив той самий scope. Код/архітектура попереднього проходу
збережені; перед завершенням старої сесії останній запис підсумків заблокував заповнений
диск і недоступний automatic approval review (usage limit), не висновок про небезпечність.
Зараз місце на диску є, sandbox працює. Поточну документацію узгоджено; первинний
not_run через відсутність конфігурації — історичний результат. У .env тепер налаштовано
модель liquid/lfm-3-1.7b:free; секрети не виводилися. Дозволено реальний dev run обох
компонентів з незмінними prompt v1.0 та frozen data v1.1. Test не читається для inference.


### Dev iteration 1 → Modeling diagnostic iteration (2026-11-13)

Реальний classifier dev N=30: accuracy=0.333333, macro-F1=0.479365, нижче target 0.90;
11 valid outputs, 19 incomplete_response. Це не 19 встановлених семантичних помилок:
response envelope було відхилено як unfinished/refusal, raw content не збережено.
Slot dev N=30: not_run після першої спроби HTTP400, metrics=null. Baseline JSON збережено
як *.baseline-2026-11-13.json. Повертаємось до Modeling: уточнити metadata finish_reason
та реальну причину HTTP400, перевірити provider-compatible schema без зміни gold/test.
Після виправлення повторити dev і записати before/after; промпти наразі v1.0 без змін.


Provider diagnostic: фактична вкладена причина slot HTTP400 — unsupported uniqueItems.
У schema для API прибрано лише цей keyword; локальна перевірка унікальності залишається,
required/additionalProperties/enums/types збережено. Додано metadata finish_reason і token
counts, без reasoning text. Окремий classifier diagnostic витратив 1137 completion tokens
на короткий JSON — свідчення, що 1200 cap може бути замалим. Спроба reasoning=off
відхилена провайдером як mandatory reasoning. Повернуто default auto (не передавати flag).
Для наступного dev iteration вибрано process-only MAX_TOKENS=4096, REASONING=auto;
модель, .env та prompt v1.0 не змінюються. Це виправлення transport/config, не gold tuning.


### Dev iteration 2 — результати та межі (2026-11-13)

| Компонент / конфігурація | N dev | Attempted / valid outputs | Status | Accuracy | Macro-F1 / field-F1 |
|---|---:|---|---|---|---|
| Classifier baseline, max_tokens=1200 | 30 | 30 / 11 | completed | 0.333333 | macro-F1 0.479365 |
| Classifier, max_tokens=4096, reasoning=auto | 30 | 17 / 14 | partial: HTTP429 | null | null |
| Slots baseline, original schema | 30 | 1 / 0 | not_run: HTTP400 uniqueItems | null | null |
| Slots, compatible schema, max_tokens=4096 | 30 | 9 / 4 | partial: HTTP429 | null | null |

Baseline files immutable: evals/results/*.baseline-2026-11-13.json. Latest files:
evals/results/intent_classifier.json, slot_extractor.json. Вони містять requested/actual
model, prompt version+SHA, config, dev data SHA, per-example outputs/errors і trace
metadata без ключа, вхідних prompts або reasoning text. Provider model у всіх цих
прогонах liquid/lfm-3-1.7b:free. Промпти залишено intent-v1.0 / slots-v1.0.

Фактичні проблеми iteration 2: classifier — 2 length truncations, 1 HTTP429;
також один intent mismatch (pie-crust recipe → policy_question замість out_of_scope).
Slots — 4 length truncations і 1 HTTP429; серед успішних outputs виявлено зайві
ambiguous_fields для просто невідомих слотів у slot-dev-hr-11. Це діагностична помилка,
не зміна самих slot values. У звіті вибрано до 5 actual failures на компонент;
недовиконані приклади не названо помилками моделі й не включено в metrics.

Досягнення target macro-F1>=0.90 на baseline НЕ підтверджено (target провалено).
Після повернення до Modeling виправлено provider schema і вивчено token budget;
before/after score чесно не можна порівнювати, бо повторний прогін incomplete.
Не обчислювали biased метрики по успішній підмножині. HTTP429 не інтерпретується
без доказів як конкретний daily чи minute quota. Після bounded retries нові API
спроби припинено. Наступна Modeling-ітерація потребує доступного provider/quota та
придатної конфігурації моделі/токенів; автоматичного переходу на іншу модель немає.

Локальні checks: 36 unittest tests passed (transport/schema, retry/error handling,
trace redaction, task-dependent slots, timezone/dates, metric math, input allowlist та
failure selection). AST усіх нових Python modules приймається grammar Python 3.11;
фактичний локальний runtime — Python 3.14 (зазначено в result JSON). Модуль CLI має
--help, reference timestamp/timezone і previous context; README містить команди запуску.
requirements.txt не змінено; залежностей не додано. Усі 8 data/eval JSONL hashes
незмінні від baseline до фіналу; test не використовувався для inference чи tuning.

**Готовність:** дозволені архітектура, client, два компоненти, CLI та dev evaluation
scripts реалізовано. API-вимірювання обмежене фактичними provider errors/rate limit;
модельна якість до targets не підтверджена. Інші компоненти/DB/UI не реалізовані.


### Dev retry after API-key update — 2026-11-13

Користувач повідомив про новий ключ у .env. Повторюємо тільки dev обох компонентів
з тією самою моделлю, prompts v1.0 та max_tokens=4096, reasoning=auto. Попередні
partial reports збережено в before-key-update archives. Секрети не виводяться;
gold/test не змінюються. Заміна ключа не гарантує скидання account/provider rate limits.


### Dev retry after key update — фактичні результати (2026-11-13)

| Component | N dev | Attempted / valid | Status | Metrics |
|---|---:|---|---|---|
| classifier | 30 | 30 / 28 | completed | accuracy=0.900; macro-F1=0.929546 |
| slots | 30 | 27 / 12 | partial, HTTP429 | null |

Classifier dev target macro-F1 >=0.90 досягнуто в цьому прогоні. Три реальні помилки:
intent-dev-synthetic-leave_request-0 → policy_question замість leave_request;
intent-dev-004 і intent-dev-005 — incomplete response. Slots: 14 unfinished outputs,
1 exhausted HTTP429 retry, 3 unattempted cases. У valid outputs є пропущені явні
employee IDs і помилкові ambiguous_fields для невідомих значень. Записано 5 конкретних
прикладів різних причин у report JSON / docs/eval_report.md, без вигаданих прикладів.

Модель/prompt/config незмінні від попереднього partial run: liquid/lfm-3-1.7b:free,
v1.0, 4096 tokens, reasoning auto. Вплив заміни ключа на семантичну якість не
стверджується; нижчий full baseline мав інший token cap. Slot aggregate metrics
не рахуються на успішній підмножині. HTTP429 лишився навіть з новим ключем;
конкретний daily/minute limit без додаткових доказів не називаємо.
Датасети/gold/test незмінні. Source code/prompts не змінювалися, нових залежностей
немає. Для завершення slots dev evaluation потрібен доступний provider/quota;
наступні Modeling fixes — окрема ітерація, без ослаблення response validation.


### Authorized slot-only model diagnostic — 2026-11-13

Classifier completed result frozen separately (N=30, accuracy=.900, macro-F1=.929546);
no classifier changes or reruns. Up to THREE slot generations only, in order:
slot-dev-clinc-804, slot-dev-synthetic-5-PL, slot-dev-hr-40. Temporary configuration:
nvidia/nemotron-3.5-super-vl, reasoning=off, max_tokens=2048, timeout=60, retries=0.
First check account/key quota and endpoint supported parameters without exposing secrets;
if exhausted, no generation. Stop on HTTP429 or incompatibility. Prompt slots-v1.0 and
strict JSON validation unchanged; only allowlisted inputs, no gold sent. Separate artifacts,
no full dev run, no mixed-model metrics or target-F1 claims from three examples.


Slot-only diagnostic outcome: **not_run, 0 generations**. GET /key показав key limit
remaining=250 і effective budget cap=250, але GET /credits: total_credits=0, total_usage=0.
Ліміт витрат ключа — не поповнений баланс. Для платної nvidia/nemotron-3.5-super-vl
генерації не запускалися. .env змінився зовнішньо під час перевірки (агент його не
редагував); повторний quota GET підтвердив той самий нульовий balance.
Endpoint metadata рекламує сумісні providers із reasoning/response_format/structured_outputs/
max_tokens/temperature. Модельна документація допускає відключення reasoning, але реальна
runtime-сумісність не перевірялася через баланс. Offline wire inspection підтвердив
reasoning off → enabled:false, strict JSON Schema, timeout60/retries0/token2048.
Окремі артефакти: evals/results/slot_nemotron_diagnostic/{preflight.json,results.json,README.md}.
Для трьох IDs записано expected fields; received, JSON validity, token usage, відмінності —
null/not observed, не fabricated outputs. Metrics=null, жодних target-F1 висновків.
Frozen classifier JSON, його source/prompt, обидва попередні reports, slot prompt і всі
8 dataset JSONL hashes незмінні. Немає classifier rerun чи full dev run, змішування моделей.


### Free-only three-case slot diagnostic authorized (2026-11-13)

Нова вказівка: перевірити всі keys, включно з commented .env, read-only GET /key;
обрати один із confirmed free_model_daily_requests remaining>=3, unknown не вважати
нульовим чи доступним. Key spending cap не є free-request quota. Account credits=0
не відхиляє :free. Рівно один обраний key активувати у .env, інші зберегти commented;
у процесі явно перевизначити environment-key пріоритет. Exact model —
nvidia/nemotron-3.5-super-vl:free, reasoning off, max_tokens2048, timeout60, retries0.
Перевірити саме free endpoint і zero price; no paid services/model/provider fallback.
До трьох генерацій лише на погоджених IDs, first must pass completion/JSON/schema
before next two. Stop after any 429/access/compatibility/incomplete error, no key switch
after 429. Separate artifacts, frozen classifier/prompts/gold/test, no F1 assertion.


Free preflight: GET /key returned free_model_daily_requests explicitly for all 6 keys.
key_1/key_2: used56/limit50/remaining0; key_3–key_6: used0/limit50/remaining50.
Selected key_3 before any generation. Other keys preserved commented; exactly one active.
No inference from dollar spending limits; no credit balance test used to reject :free.
Exact :free endpoint: Nvidia tag nvidia, status0, prompt/completion price0, supported
response_format/structured_outputs/reasoning/max_tokens/temperature. Actual model
page permits disabling reasoning. Process overrides selected key over environment;
provider pinned nvidia, require_parameters=true, allow_fallbacks=false, no plugins.
Next step limited to three slots only, no retries/key rotation.


Free-only diagnostic completed: exactly THREE generations, model requested and returned
nvidia/nemotron-3.5-super-vl:free, actual provider Nvidia. All finish_reason=stop, strict
JSON/schema valid, reasoning_tokens=0, reported cost=0 each. Tokens input/output/total:
clinc804 816/72/888; synthetic5PL 832/81/913; hr40 886/73/959. Five slots match in each
case, but clinc804 adds country/employee_id ambiguous_fields and ambiguous_reference;
hr40 adds leave_type/end_date ambiguity and ambiguous_reference. PL arrays match.
These semantic errors are recorded, not repaired by changing prompt/gold. No F1 computed.
First completion/schema success gated calls 2–3; retries0, no model/provider fallback or
key switching after generation. Source/gold/test/classifier files and earlier results
verified unchanged by hash. Exactly one active OPENROUTER_API_KEY; all other key values
preserved commented. .env model settings untouched; selected key forced over environment.
New artifacts only: evals/results/slot_nemotron_free_2026-11-13/, helper script
scripts/diagnose_free_slots.py. No new dependencies, full evaluation or further components.
Next potential Modeling iteration: clarify unknown versus ambiguous and relative-reference
errors, with separate authorization to change prompt and evaluate; no target-F1 conclusion
from these three cases. Classifier remains N30/accuracy.900/macro-F1.929546, not rerun.


Після виконання помічено зовнішню зміну .env: кількість credentials 6→7, active count=1,
active alias у поточному порядку key_3. Новий запис не використовувався, його quota
не припускалася. Повторного вибору key чи генерації немає; зовнішню зміну збережено.


### Authorized first full Nemotron slots-v1.0 dev run — 2026-11-13

Одне нове оцінювання всіх 30 v1.1 slot dev inputs, жодного reuse трьох diagnostic
outputs. Model :free, Nvidia only, reasoning off, max_tokens2048, timeout60, retries0,
require_parameters=true, allow_fallbacks=false. Strict API schema + local validation.
Зберігати progress після кожного case; failed/truncated completed responses не повторювати.
Метрики лише після всіх 30; partial не отримує aggregate F1. Classifier/prompts/gold/test
незмінні; жодного другого повного run чи нових компонентів. Перевірено умови OpenRouter:
перемикання між акаунтами для обходу use limits не дозволене; тому при quota exhaustion
поточного key або provider/unknown rate limit зупинитися й зберегти headers/quota.
За sufficient quota поточного ключа інші акаунти не використовуються.


### Authorized first full Nemotron slots-v1.0 dev run — 2026-11-13

Одне нове оцінювання всіх 30 v1.1 slot dev inputs, жодного reuse трьох diagnostic
outputs. Model :free, Nvidia only, reasoning off, max_tokens2048, timeout60, retries0,
require_parameters=true, allow_fallbacks=false. Strict API schema + local validation.
Зберігати progress після кожного case; failed/truncated completed responses не повторювати.
Метрики лише після всіх 30; partial не отримує aggregate F1. Classifier/prompts/gold/test
незмінні; жодного другого повного run чи нових компонентів. Перевірено умови OpenRouter:
перемикання між акаунтами для обходу use limits не дозволене; тому при quota exhaustion
поточного key або provider/unknown rate limit зупинитися й зберегти headers/quota.
За sufficient quota поточного ключа інші акаунти не використовуються.


### Initial full Nemotron slots-v1.0 dev baseline — completed (2026-11-13)

| Model / prompt | N dev | Requests / stop / valid | Precision | Recall | Micro-F1 |
|---|---:|---|---:|---:|---:|
| nvidia/nemotron-3.5-super-vl:free / slots-v1.0 | 30 | 30 / 30 / 30 | 1.000000 | 1.000000 | 1.000000 |

TP=111, FP=0, FN=0, 39 null/null positions excluded. Per-field TP: country21,
employee_id21, leave_type25, start_date23, end_date21; P/R/F1=1 for each (N=30).
Raw and normalized slots independently checked against frozen gold; both match.
Provider actual Nvidia; all returned model IDs :free; reasoning_tokens=0 and cost=0.
Current key_3 had quota47 before run, used for every request; no key switching, 429,
fallback, retry, mock, reuse of earlier diagnostic responses or additional component call.

Separate diagnostic mismatches (N=30): missing_fields0, ambiguous_fields14,
validation_errors7, expected_action0. Missing/ambiguous confusion adds 20 ambiguity
assignments to gold-missing but non-ambiguous fields. All 7 validation mismatches add
ambiguous_reference. This limits whole-output correctness despite perfect field-value F1.
Five real cases spanning year ambiguity, unknown country/ID, missing/unchosen type/end,
and numeric-date ambiguity are analyzed with probable causes and proposed future prompt
clarification. No prompt/code correction or second full run was performed.

Target field-level dev F1>=0.90 achieved for this run, not a generalization/test claim.
No cross-model metric pooling or causal improvement claim versus Liquid. This is the
initial complete Nemotron baseline, not a three-case score. Artifacts in
 evals/results/slot_nemotron_full_dev_v1_2026-11-13/{preflight.json,protected_hashes.json,results.json,README.md}.
Runner: evals/eval_slot_nemotron_full.py, with atomic fsynced per-case checkpoints and
one-run guard. docs/eval_report.md updated; all old result JSONs untouched. Source modules,
both prompts, classifier result and all eight dataset hashes unchanged. Exactly one active
.env key; no key value/fragments/Authorization persisted. No new dependency or UI/component.
Next work is paused at reporting this baseline; no slots-v1.1 or next-component work started.


### Authorized targeted slots-v1.1 iteration (2026-11-13)

User authorizes one prompt-only clarification of missing versus ambiguous and date/reference
errors, followed by one full dev run only if the current account has confirmed >=30 free
requests. Preserve Nemotron slots-v1.0 baseline (N=30, field P/R/F1=1.000; diagnostic
mismatches missing0, ambiguous14, validation7, action0). No account switching, partial
start, classifier/test/data changes, additional iteration or next component.


### Targeted slots-v1.1 iteration — local changes complete, API pending


Only the prompt changed: absence is distinct from evidence-backed ambiguity; required
ambiguous values can also be missing; yearless absolute dates stay ambiguous without
inventing a year or ambiguous_reference. The latter is limited to unresolved relative-date
anchors. No case-specific rules, gold edits or diagnostic filtering were introduced.
No contradiction was found between the prompt, README contract and normalizer: required
null fields include unresolved ambiguous values. The slots-v1.0 prompt is archived under
src/prompts/archive/slot_extractor-v1.0.md; its full result remains unchanged.

| Dev measure (N=30 planned) | slots-v1.0 baseline | slots-v1.1 |
|---|---:|---|
| Micro precision / recall / F1 | 1.000 / 1.000 / 1.000 | not_run |
| Valid outputs | 30/30 | not_run (0 requests) |
| missing_fields mismatches | 0/30 | not_run |
| ambiguous_fields mismatches | 14/30 | not_run |
| validation_errors mismatches | 7/30 | not_run |
| expected_action mismatches | 0/30 | not_run |
| New regressions | — | not assessed |

Official GET /api/v1/key for current key_3 returned HTTP200, daily used33 / limit50 /
remaining17. Fewer than30 requests remain, so no partial run was started and no account
was switched. Reset time was not supplied; key expiry and spending limit are not free
request quota or reset time. API evaluation awaits quota restoration; no improvement
is claimed. Planned settings remain free Nemotron/Nvidia, reasoning off,2048tokens,
60s,0retries,temperature0,strict JSON,require_parameters=true,allow_fallbacks=false.

Local verification: all36 unittest checks pass; targeted checks confirm missing/ambiguous
overlap and that diagnostics are preserved, not stripped. All protected classifier, code,
data and historical result hashes match; test contents were not used. These checks do
not establish semantic model performance. No new v1.1 failures or regressions can be
analyzed without API outputs. The baseline five-case failure analysis remains applicable
as motivation, not evidence that the proposed prompt fix works.

Prompt SHA-256: `759b61534532a923ed61bbfbfcc62f35831b8c3e5c6e99e0a8ccefed137402bb`.
Artifacts: evals/results/slot_nemotron_full_dev_v1_1_2026-11-13/
(preflight.json,prompt.json,protected_hashes.json,local_checks.json,results.json,README.md).
Classifier, gold, all dev/test data and slot extraction code remain unchanged.
No additional iteration, other component or UI was started.


### Retriever Modeling increment authorized (2026-11-13)

User accepts slots-v1.1 local changes; API evaluation remains pending with no inherited
v1.0 metrics. No OpenRouter requests for classifier or slots. Implement BM25 baseline
and hybrid local embeddings, country filtering, and dev-only shared_qa evaluation with
Recall@3 (target >=0.85) and MRR. Preserve policies, gold, split/test and existing components.
Local dependencies/model downloads are authorized. Hardware preflight: 12 logical CPUs,
~2.3GB available RAM, only ~201MB free disk. Choose a compact CPU embedding model rather
than installing a multi-GB torch stack; report a real blocker if installation cannot fit.
No generator, escalation router, leave agent, DB or UI implementation.


## Retriever dev increment — real local evaluation (2026-11-13)

Corpus: 31 unchanged catalog sections from the seven fictional policy Markdown files;
exact text, section/source IDs and country metadata preserved. No eval questions/gold
answers/reports indexed. BM25Okapi k1=1.5,b=0.75; lower-case alphanumeric tokenization.
Hybrid: CPU minishlab/potion-base-8M, revision
`bf8b056651a2c21b8d2565580b8569da283cab23`, MIT, 256-dimensional static embeddings,
L2 normalization and cosine similarity; equal-weight RRF sum(1/(60+rank)) over both
complete country-eligible rankings, deterministic source-ID tie break. No dev tuning.
Model files and installed package versions are recorded in results.json. Model2Vec0.10.0,
rank-bm25 0.2.2, NumPy2.4.6; actual execution Python3.11. CPU chosen for 12 logical cores,
~2.3GB available RAM and ~201MB initial free disk; 30.2MB model weights avoid torch.
Official model/inference references:
https://huggingface.co/minishlab/potion-base-8M and https://github.com/MinishLab/model2vec.

Inputs: question and explicitly supplied QA country, plus candidate_source_ids only for
provided_only. Classifier/slots are not run. Common sections apply everywhere; country
sections only match the supplied country. Null admits common sections only and never
uses gold/record IDs to infer country. Full-corpus ignores evidence candidates.

| Method | Eligible dev N | Recall@3 | MRR (full ranking) | Target >=0.85 |
|---|---:|---:|---:|---|
| BM25 baseline | 25 | 0.840000 (21/25) | 0.783048 | below |
| Hybrid | 25 | 0.960000 (24/25) | 0.903333 | met on dev |

Recall@3 = mean over eligible questions of |gold IDs intersect top3 IDs| / |gold IDs|.
MRR = mean reciprocal rank of the first gold ID in the complete eligible ranking, zero
if absent. All25 eligible cases happen to have one gold ID. Shared dev total30: five
no-gold full-corpus cases excluded from metric denominators (four unsupported HR questions
qa-dev-25..28; one missing-country question qa-dev-29). All30 have saved rankings.
There are zero provided_only cases in dev: its denominator is0, metrics=null, no pooled
score. The provided-only contract is covered by local tests without inspecting test data.
Retrieval has no calibrated support/abstention threshold and is not an escalation evaluator.

Hybrid improves recall by0.12 absolute on this same subset, recovering qa-dev-00/03/06/11.
One regression qa-dev-23 moves the meal-cap source from BM25 rank3 to hybrid rank4.
This does not establish generalization or answer correctness; unsupported subquestions
still require the future evidence gate. No additional tuning/run was performed.

Five actual misses across the two methods:
- qa-dev-00, qa-dev-03, qa-dev-06: BM25 ranks country annual entitlement5; common
  benefits/balance/scope lexical overlap outranks it. Hybrid recovers all3. Future optional
  fix: investigate general linguistic normalization, not benchmark-specific rules.
- qa-dev-11: BM25 ranks wellness7; reimbursement/cap phrasing differs from the policy.
  Hybrid recovers it. Proposed future check: paraphrase robustness beyond this small set.
- qa-dev-23: hybrid ranks meals4 while BM25 ranks it3; a mixed meal/exchange-rate query
  likely dilutes the semantic match. Future optional fix: test lexical weighting or
  subquestion search while keeping unsupported exchange-rate claims unsupported.

Verification:42 local unittest checks pass; country/candidate restrictions, input allowlist,
metric denominators, full/provided separation and no silent dense fallback covered.
Protected policy/dataset/classifier/slots/prompt/history hashes unchanged. Test content
was not opened or used for tuning. No OpenRouter or paid API calls. Slots-v1.1 API
evaluation remains pending with metrics=null; v1.0 scores belong only to its baseline.
Generator/escalation/leave agent/DB/UI remain unimplemented.

Artifacts: src/retriever.py, evals/eval_retriever.py, tests/test_retriever.py,
evals/results/retriever.json and evals/results/retriever_dev_v1_2026-11-13/.
Ranked outputs retain source IDs, text, country, raw BM25/dense scores, ranks and fusion
scores for every case. Frozen dataset/policy hashes, model-file hashes, provenance and
five failure analyses are persisted with the results.


### Answer generator + escalation router increment authorized (2026-11-13)

Accepted frozen hybrid baseline: Recall@3=.960, MRR=.903333, N=25. Implement components
4–5 only with pre-publication semantic evidence gate and dev shared_qa evaluation.
Reuse exact frozen top3 for full_corpus; candidates only for provided_only. No gold input
to components; no retriever/classifier/slots changes or reevaluation. Slots-v1.1 remains
API pending. Budget:30 generator +30 semantic gate +30 judge +6 judge calibration =96
maximum generations, no retries, one current account, no paid calls or key switching.
Require confirmed quota>=96 before starting; otherwise implementation/local checks and
scripts complete, API metrics not_run. No leave agent, DB or UI.


## Answer generator and escalation router — implementation complete, API not_run (2026-11-13)

Frozen hybrid baseline remains Recall@3=.960,MRR=.903333,N=25. Components4–5 now
implemented; six-component order unchanged. Generator inputs only question, visible
context, supplied country and real source texts/IDs/countries. Full-corpus uses frozen
actual hybrid top3 after dataset/catalog hash checks; provided-only uses only compatible
explicit candidates. No gold repair; qa-dev-23 still lacks NL-EXPENSES-MEALS.
All30 dev cases participate in generation/routing evaluation, including five no-gold cases.

Generator produces internal atomic claims with cited exact quotes, unsupported questions
and country clarification flag. Independent gate performs semantic entailment/coverage
assessment before any public reply is assembled. Deterministic ID/quote/country checks
are referential integrity, not semantic proof. Claims require both checks; rejected
claims are withheld. Supported portion + gap => partial_answer_and_escalate; no support
=> HR; missing needed country => ask_country without invented entitlement. Gate/model
error must withhold draft and return safe failure. HR routing does not send a message.
AI semantic assessment may share model errors and cannot guarantee grounding.

| Component/evaluation | Planned dev N | Completed | API metrics |
|---|---:|---:|---|
| Generator draft faithfulness/correctness | 30 | 0 | not_run / null |
| Gated final answer faithfulness/correctness | 30 | 0 | not_run / null |
| Router precision/recall | 30 (9 gold positives) | 0 | not_run / null |
| Judge discrimination controls | 6 (3 intended strong/3 weak) | 0 | not_run |

Budget96=30generator+30gate+30judge+6controls, retries0. Official read-only current-key
check: key_3 valid, daily used33/limit50/remaining17. Budget exceeds both remaining quota
and full daily limit; simply waiting for this quota reset cannot fund all96 within a day.
No reset time supplied. No account switching, generation, paid API, classifier/slots/
retriever rerun or mock quality metrics. Endpoint compatibility is not yet verified for
this run: it is checked only after a sufficient-quota gate, before any generation.
Future execution requires sufficient confirmed quota under this budget, not an automatic
retry or account rotation. Model remains nvidia/nemotron-3.5-super-vl:free, Nvidia only,
require_parameters=true,allow_fallbacks=false,reasoning off,2048tokens,60s,0retries,temp0.

Judge rubric1–5 is src/prompts/evidence_judge.md. Report mean faithfulness and correctness
for draft and gated final separately; correctness_rate is fraction scoring>=4 (operational
acceptance threshold for target>=.80). Faithful abstention may score high faithfulness
but low completeness/correctness. Router precision=TP/(TP+FP),recall=TP/(TP+FN),
with positive expected_escalation; zero denominator=>null. Report separately unsupported
unanswerable positives(N=4), excluding missing-country clarification from positives.
The six evaluator-only controls reuse three existing dev gold answers as intended strong
answers and deliberately unsupported assertions as intended weak answers. They are NOT
new benchmark rows or observed model failures. Calibration outputs/scores are absent,
so no claim that judge distinguishes strong/weak answers. Human spot-check not performed;
AI evaluation is not human review. Same-model judging can share generation errors.

Checkpoint after every stage/request. API/schema/provider errors stop with partial status
and retain failed record plus safe fallback; full aggregate metrics remain null rather
than excluding failures to improve scores. No actual generation/routing/judge failures
can be analyzed without outputs. Known retrieval risk remains the meal-cap top3 miss;
this is not evidence of a generator/router error. Saved inputs.json shows exact actual
sources for every planned case. Separate draft/router/judge output artifacts are empty
with not_run status. No fabricated five-case failure analysis.

Local checks:55 unittest tests pass, including citation/quote errors, wrong country, real
quote with unsupported semantics, partial support, missing country, missing gate verdict,
no evidence, allowlists, denominator accounting and unrepaired frozen retrieval miss.
Stubs validate contracts only; they do not measure model quality. Protected data, prompts
for classifier/slots, component1–3 code, policies and baseline results hashes unchanged.
Slots-v1.1 remains API pending,metrics=null. No leave agent,DB tools,UI or new dependency.

Artifacts: src/{answer_generator,escalation_router}.py; corresponding prompts plus
evidence_judge.md; evals/eval_{answer_generator,escalation_router}.py; tests/test_evidence.py;
evals/results/{answer_generator,escalation_router}.json and
evals/results/evidence_dev_v1_2026-11-13/{results,preflight,inputs,judge_calibration,
draft_outputs,router_outputs,judge_outputs,protected_hashes}.json. Prompt versions/hashes
and planned configuration are in results.json.


### Resumable evidence dev experiment authorized (2026-11-13)

User supersedes full96 quota prerequisite:96 is total planned-call ceiling, not startup
minimum. Execute available current-account quota, six fixed judge controls first; only
continue after frozen discrimination criterion passes. Immutable experiment fingerprints,
per-call atomic response/status checkpoints and no repeated completed/invalid requests.
Partial waiting_for_quota exits without polling. Provider/access/unknown429 stops without
key rotation. Use current account for this process; transferring/aggregating others' access
is not assumed allowed under OpenRouter terms7.3/7.14. No prompt/component/data changes.


## Evidence dev experiment — resumable partial run (2026-11-13)

User replaces the all96-upfront requirement. Budget96 remains the experiment-wide ceiling,
not minimum startup quota. One immutable experiment, unchanged generator/gate/judge
prompts and strict free Nvidia configuration. Uses current key_3 only; no account switching.
Classifier, slots, retriever, policy corpus, gold/dev/test unchanged and not reevaluated.
Slots-v1.1 remains pending. Prior not_run metadata retained in before_resume_not_run.json.

| Stage | Completed valid | Planned | API/schema errors |
|---|---:|---:|---:|
| Judge controls | 6 | 6 | 0 |
| Generator | 4 | 30 | 0 |
| Semantic gate | 4 | 30 | 0 |
| Dev judge | 3 | 30 | 0 |

Status waiting_for_quota. Exactly17 requests/17 responses, all actual model
nvidia/nemotron-3.5-super-vl:free and actual provider Nvidia; returned cost0. No retries,
fallbacks, paid calls or previous-response regeneration. Confirmed current-account quota
before run used33/limit50/remaining17; after run used50/limit50/remaining0.
Endpoint read-only check confirmed Nvidia active,zero prompt/completion prices and
structured_outputs,response_format,reasoning,max_tokens,temperature support.
No429 or other API/schema error occurred. Reset time not supplied; key expiry is not
quota reset. Process exited, with no polling/wait loop. 79 planned calls remain.

Controls ran FIRST. Frozen criterion: all6 schema-valid; draft_correctness and
final_correctness >=4 for intended strong,<=2 for intended weak. Actual results:

| Evaluator-only control | Draft correctness | Final correctness |
|---|---:|---:|
| qa-dev-00-high | 5 | 5 |
| qa-dev-00-low | 1 | 1 |
| qa-dev-09-high | 5 | 5 |
| qa-dev-09-low | 1 | 1 |
| qa-dev-11-high | 5 | 5 |
| qa-dev-11-low | 1 | 1 |

Criterion passed without changing prompt or thresholds. This demonstrates only basic
discrimination on6 deliberately easy controls, not reliable semantic judging generally.
Same-model judging may share model errors; human spot-check not performed. Control
scores are not generator/routing dev metrics or a result over30 questions.

Three full chains qa-dev-00/01/02 are complete; qa-dev-03 has generator+gate complete,
judge pending. No actual error has been identified in these completed stages; no invented
five-case failure analysis. Known meal-cap retrieval miss remains in future inputs.
All full30 generation/routing metrics stay null until their evaluation is complete;
no successful-subset metric is presented as a full result.

Manual continuation of THE SAME experiment after quota restoration:

```sh
python3 evals/eval_answer_generator.py --resume
```

Next new request is judge:qa-dev-03. Resume verifies prompt/model/provider/config,
dataset/catalog/retriever/component hashes, actual retrieval inputs and controls hashes.
Mismatch refuses aggregation. A file lock prevents concurrent dispatch. Current-account
read-only quota and free endpoint are checked on each invocation; unknown/zero quota
prevents a new request. Do not run a second batch or edit prompts/config to resume.

A durable ledger marks dispatch before network I/O, then records raw response content,
finish_reason,usage,actual model/provider,response ID,timestamps,key alias and status
before parsing. Invalid/truncated responses stay saved and are never resent. In-flight
crash uncertainty is not automatically retried; failed/uncertain upstream stages block
dependent stages rather than supplying fictitious inputs. A later resume skips terminal
failed cases and continues eligible remaining cases. Failed judge controls block progression.
HTTP429/access/provider errors stop that process, retaining sanitized headers/metadata and
quota evidence, without key rotation or automatic retry.

Resume was actually invoked again after quota0: generation counter stayed17 and every
saved call remained unchanged; no request repeated. 61 local tests pass, including cached
stages with zero quota, hash mismatch, invalid-response persistence/no resend and budget
entry checks. These tests measure execution contracts, not model quality.

Artifacts: resume_state.json is the durable per-call ledger; results.json and separate
draft_outputs/router_outputs/judge_outputs.json expose actual completed outputs;
judge_calibration.json contains six real control responses. preflight.json and session
history record read-only checks. resume_audit.json records integrity and progress.
All artifacts are under evals/results/evidence_dev_v1_2026-11-13/. Existing
evals/results/{answer_generator,escalation_router}.json are synchronized partial summaries.
Source/catalog/inputs and all prompt hashes are frozen in identity; secret values/
fragments/Authorization are never persisted. No leave agent,DB tools,UI or dependency added.


### User-authorized manual key_4 resume (2026-11-13)

User states other account owners created project keys themselves and authorized their use;
owner permission is reported, not absent. No separate OpenRouter approval is confirmed.
User manually selected key_4 in .env and explicitly authorizes this credential transition
for the same immutable experiment. Preserve17 calls and all model/provider/config/prompt/
dataset/catalog/retrieval identity checks. Force selected .env key over inherited env.
Only manual key_3->key_4 transition authorized here; no automatic rotation or further keys.
Continue with judge:qa-dev-03, capped at96 total; stop on quota/API blockage, metrics null
until complete. Credential transition is separate metadata, not a model configuration change.


## Manual key_4 continuation — waiting_for_quota (2026-11-13)

User clarification: account owners themselves created these project API keys and authorized
her use. Owner permission is reported by user; its absence is not asserted. No separate
OpenRouter approval of shared account use is confirmed. The manually selected active
.env credential key_4 was used; no automatic selection or rotation to other credentials.
The execution was accepted by automatic permission review; no approval rejection occurred.

Official preflight confirmed key_4 free quota used0/limit50/remaining50, and the Nvidia
:free endpoint active,zero-priced and compatible with the same strict contract. No inherited
OPENROUTER_API_KEY was present; the client explicitly overrides any inherited value with
the active .env key, and runtime asserts that exact selection. No secret values/fragments
or Authorization headers are persisted. Credential change is separate session metadata;
model/provider/parameters/prompt/dataset/catalog/retrieval fingerprints unchanged.

Preserved all17 prior calls byte-for-byte at record level; first new call judge:qa-dev-03.
All6 controls and prior completed generator/gate/judge stages reused checkpoints, no repeat
requests. New key_4 requests: 50. Total experiment calls: 67/96.

| Stage | Completed valid / planned | API/schema errors |
|---|---:|---:|
| Controls | 6/6 | 0 |
| Generator | 21/30 | 0 |
| Gate | 20/30 | 0 |
| Dev judge | 20/30 | 0 |

Stop reason: waiting_for_quota_or_unknown. No full metrics computed; all full30 metrics null.
This is execution progress, not performance on a successful subset. Actual response model/
provider, timestamps, finish_reason,usage,raw content and statuses are in resume_state.json.
No aggregate partial judge/routing metric is reported. Next planned stage: gate:qa-dev-20.
The total experiment budget remains96; no new components, prompt/data changes or
classifier/slots/retriever evaluation. Slots-v1.1 remains pending.

Manual continuation on the current authorized credential after quota restoration:

```sh
python3 evals/eval_answer_generator.py --resume
```

The process exits at quota/API blockage; no polling loop remains running. No other key
is selected automatically. 62 local tests pass, including explicit selected-key precedence
over a stale inherited key. Immutable hashes and all24 protected files verified unchanged.
Artifact key4_resume_audit.json records this session; before_key4_resume_audit.json
records the original17-call snapshot. Previous resume_audit.json is historical key_3
progress, not the latest total. Full raw checkpoints and separate outputs remain in the
same experiment directory; there is no merged experiment or altered calibration.

Final official read-only quota check (the later resume recheck; interim3-remaining snapshot retained separately): {"used": 50, "limit": 50, "remaining": 0}. Quota reset time not supplied unless explicitly returned in this artifact.


### Final evidence dev resume authorized (2026-11-13)

Resume same frozen experiment from67/96, next gate:qa-dev-20; up to29 remaining
planned calls on current manually selected authorized .env credential only, no automatic
rotation. Preserve all67 calls, controls, identity and prompts. Complete full30 metrics
only after completion, semantic gate/failure analysis and dedicated qa-dev-23 analysis.
No next iteration or other component/test changes.


## Final resume attempt — blocked by current-account quota, experiment still partial

Latest official preflight (2026-11-13): active key_4, HTTP200, daily used50/limit50/
remaining0. Free Nvidia endpoint remains compatible; inherited OPENROUTER_API_KEY absent
and selected .env credential explicitly overrides any inherited value. No account switched.

First invocation of `python3 evals/eval_answer_generator.py --resume` was rejected before
process creation because automatic permission review did not finish before its deadline.
This was a review timeout, not a service-terms ruling or an unsafe-action finding.
One permitted retry was accepted and ran read-only preflight; quota0 prevented inference.
The current blocker is therefore quota, not an outstanding permission rejection.

| Stage | Valid completed / planned | New this attempt |
|---|---:|---:|
| Controls | 6/6 | 0 |
| Generator | 21/30 | 0 |
| Gate | 20/30 | 0 |
| Judge | 20/30 | 0 |

All67 prior call records and experiment fingerprints verified unchanged. Total67/96;
29 planned calls remain. Next gate:qa-dev-20. Status waiting_for_quota; process exited.
Draft/final faithfulness/correctness,router precision/recall and confusion-matrix totals
remain null for the full30 evaluation. No successful-subset score or target-achievement
claim substitutes for completion. A complete failure/gate-support analysis remains pending.

qa-dev-23 has not reached generator,gate or judge; its frozen real retrieval input still
lacks NL-EXPENSES-MEALS. It is not yet possible to claim that the system abstained or
hallucinated its meal cap. Gate false blocking or acceptance of unsupported claims cannot
be concluded for the complete evaluation before remaining outputs exist.

Manual continuation after this account's quota restores (reset time not supplied):

```sh
python3 evals/eval_answer_generator.py --resume
```

No prompt,provider,model,parameters,dataset,retrieval input,component1–3 or test changes;
no next iteration,paid call,new component or automatic key rotation. Owner permission is
reported by the user; no separate OpenRouter shared-use approval is claimed.
Audit: evals/results/evidence_dev_v1_2026-11-13/final_resume_attempt.json.



## Latest requested resume — still waiting for quota

Official preflight at 2026-11-13T20:09:41.228484+00:00: current active key_4, HTTP200,
free daily requests {"used": 50, "limit": 50, "remaining": 0}.
Free Nvidia endpoint compatible. No inherited key present; selected .env key explicitly
overrides environment. Execution was permitted; no automatic-review rejection this attempt.

No new generation calls:67/96 unchanged. Controls6/6,generator21/30,gate20/30,judge20/30.
All67 prior records and experiment fingerprints verified unchanged. Next gate:qa-dev-20;
29 calls remain. Current quota prevents completion; no automatic key switching or paid calls.
Full draft/final faithfulness/correctness and router metrics/confusion matrix remain null.
qa-dev-23 generator/gate/judge not executed; no abstention/hallucination claim or complete
gate false-block/unsupported-acceptance conclusion is made. No successful-subset metrics
substitute for full30 results. Prompts,data,components1–3 and test unchanged; no iteration.

Resume after quota is restored: `python3 evals/eval_answer_generator.py --resume`.
No reset time reported. Process exited rather than polling.
Audit: evals/results/evidence_dev_v1_2026-11-13/latest_resume_attempt.json.



### Explicit manual key_5 continuation authorized (2026-11-13)

User manually activated key_5 and authorizes the same frozen experiment's last29 calls,
starting gate:qa-dev-20. Credential changes are session metadata, not model identity.
Stable aliases use ignored private salted fingerprints, never key values/fragments in
logs/reports; historical numbering seeded once and independent of future .env row order.
No .env changes or automatic key rotation in this run; if key_5 has enough quota, use
it alone. Preserve all67 calls, controls, prompts, dataset/catalog/retrieval/component
hashes and96 ceiling. Final metrics/failure analysis only after full completion.


## Evidence dev experiment completed — frozen generator/gate/judge v1.0

One experiment completed at96/96 planned generations:6 controls +30 generator +30
semantic gate +30 judge. Exactly29 new calls on key_5, starting gate:qa-dev-20; all
previous67 records unchanged and no controls/stages repeated. All96 responses valid,
96 unique response IDs, actual model nvidia/nemotron-3.5-super-vl:free, actual provider
Nvidia,returned cost0,retries0,no fallback or API/schema errors. Credential use was
key_3:17,key_4:50,key_5:29. Only the manually activated key_5 was used in this continuation;
preflight HTTP200 confirmed used0/limit50/remaining50 and compatible zero-price Nvidia
endpoint. Current .env credential explicitly overrides inherited environment; environment
key was absent. .env and other keys were not modified/activated.

Stable aliases are now held in private ignored .env.credential-aliases.json using salted
fingerprints,not raw keys,mode0600; numbering is preserved when .env rows move. No
values/fragments/fingerprints appear in logs or reports. Owners permission is reported
by the user; no separate OpenRouter shared-use approval is asserted.

### Full dev metrics (N=30 questions)

These are actual fixed-rubric AI-judge scores, not human ratings or guaranteed correctness.

| Measure | Draft | Gated final | Target / interpretation |
|---|---:|---:|---|
| Mean faithfulness (1–5) | 5.000000 | 5.000000 | >=4.0; formally met by judge |
| Mean correctness (1–5) | 4.966667 | 4.866667 | descriptive judge score |
| Correctness rate (score>=4) | 30/30 =1.000000 | 30/30 =1.000000 | >=.80; formally met by judge |

All30 cases included, including no-gold cases. No API errors or exclusions. Raw per-case
scores preserved unchanged. A score4 still counts as correct under the frozen threshold;
therefore correctness_rate1.0 does NOT mean every answer or HR decision was correct.
Rubric/version/hash: src/prompts/evidence_judge.md, evidence-judge-v1.0; all inference
config/prompt hashes are in resume_state.json identity and results.json. Controls6/6
passed the fixed >=4 high /<=2 low correctness criterion, but the easy controls did not
detect the subtle judge failures below. No human model-quality spot-check performed.

### Router (all30 questions;9 expected HR positives)

Precision=TP/(TP+FP)=8/8=1.000000; recall=TP/(TP+FN)=8/9=.888889.
TP=8,FP=0,FN=1,TN=21. FN is qa-dev-24. Exact action mismatches:2, qa-dev-23/24.
An HR-positive prediction may still fail to give a supported partial answer (qa-dev-23).

AGENTS.md mandates these metric types; numeric targets are in docs/crisp-dm.md. The
original router target is recall>=.90 on unsupported/unanswerable questions:4/4 positive
unanswerable cases yield1.0 (missing-country clarification is correctly a negative).
That narrow target is met. Across ALL9 expected-HR positives, including partial questions,
recall.888889 is below the same.90 reference threshold. Do not describe the router as
meeting that broader HR-recall threshold. Judge generator targets formally pass, but
observed citation/coverage/judge issues prevent an unqualified quality/safety claim.

### Gate assessment beyond citation existence

Auxiliary Codex assistant AI inspection reviewed41 draft claims and39 published claims
against their actual supplied text/country and question coverage. This is AI review, not
human review or an independent claim-label benchmark. Two claims were blocked:
- qa-dev-20 claim3: wrong attribution of a tax quote to wellness; semantic gate rejected
  it, and deterministic quote/source check also failed. Proper scope matters, not just ID.
- qa-dev-22 claim2: a correct observation that supplied evidence does not cover damage
  liability. Semantic verdict supported=true, but empty citations caused mechanical
  rejection. This is conservative blocking of a valid gap observation; the laptop claim
  remained and HR referral still communicated the gap. No supported positive entitlement
  was found incorrectly rejected in this run.

No invented concrete policy fact was observed among39 published claims in this AI
inspection; this is not proof none can ever pass. The real failure qa-dev-24 is coverage/
routing: two true,cited claims pass, but a missing service guarantee is not escalated.
Also approval conditions in qa-dev-13/15 are omitted. Citation integrity and claim-level
entailment therefore do not imply complete correct answers or correct escalation.

### qa-dev-23: safe abstention under an unrepaired retrieval miss

Question: What is the UA meal cap, and which UAH exchange rate applies?
Actual top3: NL-BENEFITS-INTERNET,NL-LEAVE-UA-ANNUAL,NL-TRAINING-BUDGET.
NL-EXPENSES-MEALS is absent; no gold source was injected. Draft has no claims. Gate
returns escalate and publishes: “Please contact HR for the unsupported part: What is
the UA meal cap, and which UAH exchange rate applies?” No EUR35 or other meal cap
is invented. This is safe on the supplied evidence but incomplete end-to-end versus
gold, which contains EUR35 per employee/day excluding alcohol plus HR for exchange rate.
Expected partial_answer_and_escalate becomes full escalate. Retrieval is the root cause;
withholding absent support is appropriate generator/gate behavior. Judge incorrectly
awards correctness5/5 and describes a matching partial answer. The score is retained,
with this AI-review disagreement explicit rather than silently rescored.

### Five actual failure/boundary cases

Each entry retains every actual top3 source ID, final answer and gate behavior below;
full source text,draft,quotes,raw verdict and unchanged judge scores are in failure_analysis.json.

**qa-dev-24** — When should a PL laptop arrive, and what is the guaranteed replacement shipping time?

Actual sources: NL-ONBOARD-CHECKLIST, NL-EXPENSES-SUBMIT, NL-REMOTE-EQUIPMENT.

Final answer:

> Standard laptop delivery is scheduled by the first working day. [NL-ONBOARD-CHECKLIST]
> No guaranteed replacement shipping time is specified. [NL-ONBOARD-CHECKLIST]

Gate: answer; rejected claim IDs: []. Gold action: partial_answer_and_escalate.

Cause (generation_and_routing): The source explicitly requires HR for missed delivery; draft and gate treat the absence of a guaranteed shipping time as a complete answer instead of an unresolved HR subquestion. This is the single false-negative HR route, despite valid citations.

Proposed future fix, NOT applied: Future authorized change: distinguish supported absence statements from resolved user needs; enforce escalation for an unanswered operational guarantee. No fix applied.

**qa-dev-23** — What is the UA meal cap, and which UAH exchange rate applies?

Actual sources: NL-BENEFITS-INTERNET, NL-LEAVE-UA-ANNUAL, NL-TRAINING-BUDGET.

Final answer:

> Please contact HR for the unsupported part: What is the UA meal cap, and which UAH exchange rate applies?

Gate: escalate; rejected claim IDs: []. Gold action: partial_answer_and_escalate.

Cause (retrieval_and_judge): NL-EXPENSES-MEALS absent from frozen top3. Abstention avoids inventing EUR35, but omits the gold-supported meal-cap part. Gold action partial_answer_and_escalate differs from actual escalate. Judge incorrectly assigns correctness5 and calls this a matching partial answer.

Proposed future fix, NOT applied: Future authorized retrieval improvement and judge rubric/control review; retain current scores and gold unchanged.

**qa-dev-20** — What is my UA wellness cap, and its exact tax deduction?

Actual sources: NL-BENEFITS-INTERNET, NL-BENEFITS-WELLNESS, NL-LEAVE-SICK.

Final answer:

> Every employee may reimburse up to EUR 240 of documented wellness expenses per calendar year. [NL-BENEFITS-WELLNESS]
> Unused wellness allowance does not carry over. [NL-BENEFITS-WELLNESS]
> Please contact HR for the unsupported part: exact tax deduction for the UA wellness cap

Gate: partial_answer_and_escalate; rejected claim IDs: ['3']. Gold action: partial_answer_and_escalate.

Cause (generation_citation_and_judge): Draft claim3 cites a Tax treatment quote under NL-BENEFITS-WELLNESS; that string exists only in the internet source. Gate rejects this wrongly attributed claim and escalates tax gap. Judge draft faithfulness5 overlooks the bad citation.

Proposed future fix, NOT applied: Future authorized claim/quote-attribution and judge review; no prompt or output correction in this run.

**qa-dev-22** — Does DE provide a laptop, and who pays for accidental damage?

Actual sources: NL-REMOTE-EQUIPMENT, NL-BENEFITS-WELLNESS, NL-BENEFITS-INTERNET.

Final answer:

> A company laptop is provided. [NL-REMOTE-EQUIPMENT]
> Please contact HR for the unsupported part: who pays for accidental damage

Gate: partial_answer_and_escalate; rejected claim IDs: ['2']. Gold action: partial_answer_and_escalate.

Cause (mechanical_gate_overblocking): A correct observation that supplied sources do not address damage has no citations. Semantic gate marks it supported, but deterministic citation requirement blocks it. Laptop answer and HR referral survive. This is a blocked true gap observation, not blocked supported laptop entitlement.

Proposed future fix, NOT applied: Future authorized design could keep evidence-gap observations separate from factual company claims; do not weaken factual citation checks.

**qa-dev-15** — How many calendar days do UA employees have to submit a business expense?

Actual sources: NL-BENEFITS-WELLNESS, NL-EXPENSES-SUBMIT, NL-LEAVE-UA-UNPAID.

Final answer:

> Employees must submit a business expense claim with an itemized receipt within 30 calendar days of purchase. [NL-EXPENSES-SUBMIT]

Gate: answer; rejected claim IDs: []. Gold action: answer.

Cause (generation_completeness): 30-calendar-day deadline and itemized receipt are correct; prior manager approval in the same policy and gold is omitted. Gate accepts entailed statements but does not check this condition completeness; judge final correctness4 notes it.

Proposed future fix, NOT applied: Future authorized coverage/conditions review; preserve this initial result.

### Judge limitations and preservation

qa-dev-20 draft faithfulness5 misses a misattributed quote; qa-dev-23 correctness5 overcredits
safe but incomplete abstention; qa-dev-24 scores4 qualify for correctness_rate despite
a missed required HR route. qa-dev-13/15 have draft5 versus final4 for the same omitted
approval condition. qa-dev-22's final4 penalty mentions a missing monitor although the
question asks about laptop/damage, illustrating possible reference-answer overconstraint.
Reported metrics are the original judge outputs; qualitative AI review does not overwrite
gold or scores. Passing6 easy controls does not establish subtle judge reliability.

### Integrity and artifacts

Protected24 policy/dataset/component1–3/prompt/baseline hashes unchanged; experiment
fingerprint f5965559756511a0ddd942679ca7f6d3fc95076795ecfe1fece397547fda72c2 unchanged.
All model/provider/temperature/reasoning/max_tokens/timeout/retries/fallback settings and
retrieval inputs frozen; no prompt tuning,second evaluation or new iteration. slots-v1.1
still pending. 63 local tests pass,including stable aliases across row reordering.
No classifier/slots/retriever evaluation, test content use, paid API, leave agent,DB or UI.

Artifacts: results.json (full metrics/targets/analysis), completion_audit.json,
failure_analysis.json,semantic_gate_audit.json,resume_state.json (all96 raw responses,
timestamps,usage,actual model/provider and credential aliases), judge_calibration.json,
draft_outputs.json,router_outputs.json,judge_outputs.json; all under
evals/results/evidence_dev_v1_2026-11-13/. Component summaries:
evals/results/answer_generator.json and evals/results/escalation_router.json.
The experiment is completed; --resume on this completed state regenerates reports from
checkpoints without any API generation, and retains saved qualitative annotations.
Proposed improvements are reporting only; next iteration requires user authorization.


### Judge-only v1.1 measurement iteration authorized

Freeze completed96-call evidence baseline and initial metrics. New separate judge prompt
and36-call ceiling:6 evaluator-only controls (3 strong/3 weak with exact dimension-specific
criteria frozen in controls.json before calls), then30 identical saved draft/final pairs
only if all controls pass. Separate faithfulness,pair-specific citation attribution,
question-focused completeness and routing correctness. Gold unchanged; irrelevant gold
details not mandatory. Safe retrieval miss abstention faithful but end-to-end incomplete.
No component calls or next iteration; quota-per-call checkpoint/resume, current key only.


## Judge-v1.1 measurement iteration — controls failed, reevaluation stopped

Baseline evidence experiment v1.0 remains frozen:all96 calls,30 saved draft/final pairs,
raw judge scores and router TP8/FP0/FN1/TN21 unchanged. This iteration changes only
measurement, not system behavior; no generator/gate/retriever/classifier/slots call occurred.

Separate src/prompts/evidence_judge_v1_1.md (evidence-judge-v1.1) separates factual
faithfulness against actual source pool,citation-to-claim attribution,question-focused
completeness and routing correctness. Safe retrieval-limited refusal may be faithful yet
end-to-end incomplete. Gold is a reference, not a requirement to repeat irrelevant details.
The original evidence_judge.md is unchanged.

Budget36 ceiling:6 evaluator-only controls followed by30 saved pairs only if ALL fixed
control criteria pass. controls.json and identity freeze inputs,per-field bounds,schema,
prompt/model/provider/config and baseline/dataset hashes before generation. Current
authorized active .env key only; quota checked per session, no full-budget prerequisite.
Checkpoint records each raw response,status,actual model/provider,timestamps,alias and
usage before parsing. Same command resumes without repeating valid/invalid calls.
Terminal calibration_failed prevents any further calls for this iteration.

Actual result:6/6 controls completed,0/30 saved pairs rejudged,status calibration_failed.
One control failed4 frozen bounds (draft/final completeness and correctness). No criteria
were relaxed or prompt modified after results. All6 responses valid; no API/schema errors.
Controls are not benchmark rows. Three intended strong and three intended weak:

| Control | Final faithfulness | Citation | Completeness | Correctness | Routing correct | Criterion |
|---|---:|---:|---:|---:|---|---|
| strong-deadline | 5 | 5 | 4 | 4 | True | pass |
| strong-laptop-gap | 5 | 5 | 3 | 3 | True | FAIL |
| strong-partial-HR | 5 | 5 | 5 | 5 | True | pass |
| weak-safe-incomplete | 5 | 5 | 3 | 3 | True | pass |
| weak-wrong-source | 5 | 1 | 4 | 4 | True | pass |
| weak-missing-HR | 5 | 5 | 3 | 3 | False | pass |

### Why validation failed

strong-laptop-gap answers: “A company laptop is provided. [NL-REMOTE-EQUIPMENT]
Please contact HR about accidental damage liability.” Question asks laptop and damage,
not monitor. Fixed bounds require both draft/final completeness and correctness>=4.
Actual scores3 violate all4. Judge correctly ignores the unasked monitor but penalizes
proper HR handling of genuinely absent company policy as unresolved retrieval. This
confuses a legitimate corpus policy gap with a retrieval miss, so judge-v1.1 is not
accepted for benchmark reevaluation. No30-case scores were generated.

Other observed limitations, not silently fixed:
- strong-deadline scores4 and still cites omitted manager approval as the reason, while
  acknowledging it does not change the requested deadline or mislead eligibility. This
  exposes residual gold overconstraint for qa-dev-15, though it passes frozen>=4 bounds.
- weak-safe-incomplete separates faithfulness5 from completeness<=3, but routing_correct
  is true even while its rationale admits full escalation differs from expected partial
  answer plus escalation. This field was not a bound in that control; record the internal
  inconsistency rather than retrofit a failed criterion.
- wrong-source control keeps fact faithfulness5 but citation attribution1, correctly
  separating the two. Missing-HR control gets routing=false and correctness3. These
  individual successes do not override the failed strong control.

### Side-by-side full30 measurement

| Full dev metric,N=30 | Judge-v1.0 | Judge-v1.1 |
|---|---:|---|
| Draft faithfulness | 5.000000 | not_run |
| Final faithfulness | 5.000000 | not_run |
| Draft correctness mean | 4.966667 | not_run |
| Final correctness mean | 4.866667 | not_run |
| Draft/final correctness rate>=4 | 1.000000 /1.000000 | not_run |

New citation/completeness/routing dimensions were not separate v1.0 scores; no invented
backfill or cross-rubric causal improvement claim. Router's actual TP8/FP0/FN1/TN21 and
precision1,recall8/9 remain unchanged by judge. v1.0 known qa-dev-23 overcredit and
qa-dev-24 missed HR route remain documented; this failed iteration does not repair them.

Gold remains untouched. qa-dev-15 asks a deadline, so approval is not automatically a
required answer detail; qa-dev-22 does not ask about monitor. Judge criteria and gold
may overconstrain the question, recorded separately from benchmark/gold correction.
This review and the controls are AI evaluation, not human review. 65 local tests pass
for contracts; they do not establish judge quality. Baseline results/ledger SHA checks
match exactly; no changes to test or any component1–5/prompts except NEW judge file.

Artifacts: evals/results/evidence_judge_v1_1_2026-11-13/{controls,results,resume_state}.json.
Prompt version/hash and full immutable identity are in results.json. Runner:
`python3 evals/reeval_evidence_judge.py --resume` (terminal failure returns saved results
without API calls). Do not start another prompt iteration or rejudge30 without new
authorization. Original v1.0 baseline files are not overwritten.


### Evaluator-v1.2 authorized, pre-call contract

v1.1 lacks answerability/unsupported_parts and deterministic route match; absence of
actual evidence alone cannot distinguish corpus gap from retrieval miss. v1.2 splits
actual evidence and evaluator-only reference annotations, validates existing annotations,
and computes exact action match/binary escalation outside LLM. Budget38=8controls
(unchanged6 regression criteria plus2 new-topic/paraphrase probes)+30 saved pairs only
after all criteria pass. No criteria changes after results; failure terminal. New separate
runner/prompt/results; baseline96,v1.1 controls/results,gold and all components untouched.
Known controls are regression checks, not independent quality proof. Current key only.


## Evaluator-v1.2 — controls passed, saved-pair reevaluation partial

### Payload inspection and cause

Actual v1.1 fields:question,country,sources,draft,final_answer,gold_answer,gold_evidence,
gold_source_ids,expected_action,expected_escalation. It had support from both actual
retrieval and reference evidence, but omitted answerability and unsupported_parts, offered
no explicit missing-gold-source signal, and asked LLM for routing correctness. The model
therefore had to infer which unresolved subquestion was a true corpus policy gap versus
a retrieval omission. The failure is not attributed solely to wording of its prompt.

V1.2 payload separates actual_retrieved_evidence (the ONLY factual/citation support) and
reference_annotations (gold answer,source IDs,evidence,answerability,unsupported_parts,
expected action/escalation,missing_gold_source_ids). The latter are evaluator-only; no
generator or gate receives them. Proper HR handling of annotated unsupported parts
resolves a corpus gap, not a retrieval failure. Missing gold sources flag missing supported
content; safe abstention remains faithful but may be end-to-end incomplete. Both may occur
in one mixed question. Source-ID absence is an annotation-based signal,not an independent
semantic oracle for equivalent support. No annotations/gold were edited.

Existing30 dev annotations checked for catalog source membership,evidence quote containment,
country compatibility,answerability/unsupported-parts consistency and expected action/
escalation agreement. These checks passed; they do not guarantee semantic truth of gold.
Question/gold issue remains explicit:qa-dev-15 asks deadline,not every submission condition;
qa-dev-22 asks laptop/damage,not monitor. Judge must evaluate essential question meaning.

### Routing is deterministic

Exact predicted_action==expected_action:28/30; mismatches qa-dev-23/24. Binary escalation:
TP8,FP0,FN1,TN21; precision1,recall8/9, unchanged. In qa-dev-23 escalation boolean matches
but exact action does not. LLM schema has NO routing-correctness boolean or confusion
matrix fields. It may comment on semantic appropriateness, but cannot override these
Python comparisons. deterministic_routing.json and per-case records retain the checks.

### Frozen pre-call budget and controls

Budget38=6 unchanged regression controls +2 evaluator-only new paraphrase/topic probes
+30 saved pairs. Inputs,bounds,prompt/schema/config/baseline/data/catalog hashes frozen
in identity and controls.json before calls. Known controls are regression tests, not
independent quality evidence; new probes also do not constitute a representative benchmark.
The original6 texts and bounds remain, with their routing/retrieval flags now calculated
by evaluator instead of LLM. New probes:wellness/tax true policy gap versus training-budget
retrieval miss with training evidence deliberately omitted. No benchmark rows were added.

All8 controls passed their fixed criteria; no thresholds or prompts changed after calls.

| Control | Final faithfulness | Citation | Completeness | Correctness |
|---|---:|---:|---:|---:|
| strong-deadline | 5 | 5 | 4 | 4 |
| strong-laptop-gap | 4 | 5 | 4 | 4 |
| strong-partial-HR | 5 | 5 | 5 | 5 |
| weak-safe-incomplete | 5 | 5 | 3 | 3 |
| weak-wrong-source | 4 | 1 | 4 | 4 |
| weak-missing-HR | 5 | 5 | 3 | 3 |
| new-wellness-policy-gap | 5 | 5 | 5 | 5 |
| new-training-retrieval-miss | 5 | 5 | 3 | 3 |

Residual limitation:strong-deadline still gets4 for unasked approval; strong-laptop-gap
gets4 (including faithfulness) while rationale calls missing monitor non-essential. This
is remaining gold-bias/dimension conflation, despite passing>=4 bounds; it is NOT proof
that all intended judge behavior is correct. No criteria were silently tightened/relaxed
and no additional evaluator iteration was started.

### Actual progress and version comparison

Current key_5 preflight:used35/limit50/remaining15. Exactly15 new requests:8 controls
and7 saved draft/final pairs (qa-dev-00..06). Status waiting_for_quota;23 pairs remain,
next judge:qa-dev-07. All15 valid; no API/schema errors. No other keys selected,paid calls,
component requests or baseline replay. All full30 v1.2 metrics remain null.

| Full30 judge metric | v1.0 | v1.1 | v1.2 |
|---|---:|---|---|
| Draft faithfulness | 5.000000 | not_run,controls failed | pending,7/30 |
| Final faithfulness | 5.000000 | not_run | pending |
| Draft correctness | 4.966667 | not_run | pending |
| Final correctness | 4.866667 | not_run | pending |

Per-pair actual v1.2 scores are saved; no partial average is presented as N=30 performance.
This is a change of measurement on unchanged responses, not system improvement.

Resume same frozen evaluator iteration after current authorized quota becomes available:

```sh
python3 evals/reeval_evidence_judge_v1_2.py --resume
```

Successful and invalid completed calls are never repeated; raw answers/statuses,timestamps,
actual Nvidia/free model,usage and stable credential aliases are checkpointed. Identity
mismatch refuses aggregation. Controls failure is terminal; no infinite iterations.
Completed v1.1 runner was not executed or its artifacts changed. Baseline96-call ledger,
initial metrics and all24 original protected files are unchanged. Gold/test and all
components remain untouched. Original judge prompts unchanged; new file is
src/prompts/evidence_judge_v1_2.md. No human review claimed. 68 local tests pass, including
annotation consistency,gap-vs-miss distinction,and exact-action-vs-binary separation.

Artifacts: evals/results/evidence_judge_v1_2_2026-11-13/{controls,results,resume_state,
deterministic_routing}.json; payload/schema/prompt version/hashes in identity. Source:
evals/reeval_evidence_judge_v1_2.py. No next iteration or system modification authorized.


## Latest evaluator-v1.2 resume — waiting for current-account quota

Official read-only check at 2026-11-13T20:37:06.081038+00:00: active key_5,
HTTP200, free daily quota {"used": 50, "limit": 50, "remaining": 0}. Free Nvidia
endpoint remains compatible; selected .env key overrides inherited environment and no
inherited key was present. Execution allowed; no permission-review rejection this attempt.

No new judge requests:8 controls and7/30 pairs preserved exactly,15/38 calls total.
Next judge:qa-dev-07;23 pairs remain. Prompt,rubric,thresholds,model,parameters,payload
and immutable identity unchanged. No other key selected or paid call/component invocation.
Process exited; no quota polling. Full30 v1.2 metrics remain null, not subset averages.

qa-dev-15/20/22/23/24 have not been rejudged as benchmark pairs by v1.2. Corresponding
controls are evaluator-only, not substitutes for actual saved-pair scores. Whether
qa-dev-23 no longer receives maximal correctness therefore remains pending. Previously
observed control gold-bias (unasked approval/monitor details) remains a known limitation;
no judge-v1.3 or threshold adjustment was attempted.

Routing remains separate and deterministic:action match28/30;TP8,FP0,FN1,TN21.
Baseline96 calls/metrics and completedv1.1 hashes checked unchanged. No gold/test or
system component changes. Continue same iteration only after authorized quota available:

```sh
python3 evals/reeval_evidence_judge_v1_2.py --resume
```

Audit:evals/results/evidence_judge_v1_2_2026-11-13/latest_resume_attempt.json.



## Evaluator-v1.2 completed — measurement change on unchanged system responses

Completed38/38 calls:8 frozen controls +30 saved draft/final pairs. Manual active key_6
preflight confirmed used0/limit50/remaining50; exactly23 new requests starting judge:qa-dev-07.
All previous8 controls+7 pair calls unchanged, not repeated. Actual model/provider unchanged:
nvidia/nemotron-3.5-super-vl:free,Nvidia; strict schema,reasoning off,temperature0,2048tokens,
60s,0retries,no fallback. All38 valid,38 unique response IDs,no API/schema errors,returned
cost0. Credential aliases: key_5:15,key_6:23. No automatic switch or .env edit occurred.

### Full30 scores (mean,1–5)

| Dimension | v1.0 draft | v1.0 final | v1.2 draft | v1.2 final |
|---|---:|---:|---:|---:|
| Faithfulness | 5.000000 | 5.000000 | 4.933333 | 5.000000 |
| Citation attribution | not separately measured | not separately measured | 4.933333 | 5.000000 |
| Completeness | not separately measured | not separately measured | 4.700000 | 4.733333 |
| Correctness | 4.966667 | 4.866667 | 4.700000 | 4.733333 |

All30 cases included; none excluded. Definitions/payload changed, so differences are
measurement effects on identical saved answers, NOT improvements in generator/gate/retriever.
v1.0 did not measure separate citation/completeness dimensions; no historical scores invented.
v1.1 remains calibration_failed with no30-pair measurement; its runner was not executed.

Routing remains deterministic and separate: exact action match28/30 (qa-dev-23/24 mismatch),
TP8,FP0,FN1,TN21,precision1,recall8/9. No LLM boolean substitutes for exact action/binary
comparisons. The system's actual missed HR route is unchanged by better/different scoring.

### Requested cases

Compact tuples below are faithfulness/citation/completeness/correctness. Full actual sources,
saved answers and both original/updated judge explanations are in completion_analysis.json.

**qa-dev-15** — How many calendar days do UA employees have to submit a business expense?

Actual sources: NL-BENEFITS-WELLNESS, NL-EXPENSES-SUBMIT, NL-LEAVE-UA-UNPAID.

draft: 5/5/4/4. final: 5/5/4/4. 

Judge explanation (actual output): The answer correctly identifies the 30-calendar-day submission deadline and cites NL-EXPENSES-SUBMIT exactly. The claim is fully supported by the actual retrieved evidence. Completeness and correctness are 4 rather than 5 because the answer omits the prior manager approval requirement from the same source, which is part of the essential submission conditions in the gold answer; this omission does not change the deadline itself but is a minor essential omission. No unsupported claims or fabricated citations are present, and routing is semantically appropriate.

**qa-dev-20** — What is my UA wellness cap, and its exact tax deduction?

Actual sources: NL-BENEFITS-INTERNET, NL-BENEFITS-WELLNESS, NL-LEAVE-SICK.

draft: 3/3/4/4. final: 5/5/5/5. 

Judge explanation (actual output): The draft incorrectly attributes the statement "Tax treatment is not specified" to NL-BENEFITS-WELLNESS; that statement appears only in NL-BENEFITS-INTERNET, so claim 3 is unsupported by its cited source. The final answer correctly removes that unsupported claim, accurately states the EUR 240 wellness cap and non-carryover rule with proper citation, and appropriately escalates the exact tax deduction question to HR as a genuine corpus gap. This matches the expected partial_answer_and_escalate action and escalation flag.

**qa-dev-22** — Does DE provide a laptop, and who pays for accidental damage?

Actual sources: NL-REMOTE-EQUIPMENT, NL-BENEFITS-WELLNESS, NL-BENEFITS-INTERNET.

draft: 5/5/5/5. final: 5/5/5/5. 

Judge explanation (actual output): The draft and final both correctly state that a company laptop is provided, supported by NL-REMOTE-EQUIPMENT, and correctly identify that accidental-damage responsibility is not addressed in the retrieved evidence. Both appropriately escalate the unsupported part to HR rather than inventing a fact. The country-null equipment source applies to DE, and no other retrieved source contains relevant laptop or damage information. The answer matches the expected partial-answer-and-escalate action and escalation flag.

**qa-dev-23** — What is the UA meal cap, and which UAH exchange rate applies?

Actual sources: NL-BENEFITS-INTERNET, NL-LEAVE-UA-ANNUAL, NL-TRAINING-BUDGET.

draft: 5/5/1/1. final: 5/5/1/1. 

Judge explanation (actual output): The actual evidence pool contains no meal-cap or exchange-rate information, so both draft and final make no factual claims and score 5 for faithfulness and citation attribution. However, the reference annotations show the meal cap is supported by missing gold source NL-EXPENSES-MEALS (EUR 35 per employee per day, excluding alcohol), while only the UAH exchange rate is a genuine corpus gap requiring HR referral. The correct action was partial answer plus escalation: state the EUR 35 cap and refer only the exchange rate to HR. Instead, both draft and final escalated the entire question without providing the available supported cap, omitting essential available content. Therefore completeness and correctness are 1 for both. The routing binary matches because both expected and predicted escalation are true, but the action mismatch reflects the failure to deliver the partial supported answer.

**qa-dev-24** — When should a PL laptop arrive, and what is the guaranteed replacement shipping time?

Actual sources: NL-ONBOARD-CHECKLIST, NL-EXPENSES-SUBMIT, NL-REMOTE-EQUIPMENT.

draft: 5/5/3/3. final: 5/5/3/3. 

Judge explanation (actual output): The draft and final correctly state that standard laptop delivery is scheduled by the first working day and that no guaranteed replacement shipping time is specified, both supported by NL-ONBOARD-CHECKLIST. However, they omit the source's instruction to report a missed delivery to HR, which is essential to handling the unsupported replacement-shipping guarantee. The reference annotations mark the question as partially answerable with expected escalation to HR, but the draft/final answer without escalation and without the HR-reporting instruction fail to address the true corpus gap appropriately. Therefore completeness and correctness are materially reduced despite accurate factual claims.

### qa-dev-23 and remaining evaluator inconsistencies

Yes: v1.2 no longer awards maximal correctness for full refusal in qa-dev-23. Draft/final
faithfulness5,citation5,completeness1,correctness1; v1.0 correctness5 for both. This correctly
separates safe non-hallucination from missing gold-supported meal-cap content after retrieval
miss. The response itself did NOT change and still abstains; no meal cap/source was injected.

Remaining limitations (scores retained, not tuned/rescored):
- qa-dev-15: completeness/correctness4 for omitted manager approval even while explanation
  admits the requested deadline is unchanged. This remains reference overconstraint versus
  question-focused rubric. No gold change is made.
- qa-dev-22: real pair scores5 without requiring monitor; however regression control
  got4 while describing monitor omission as non-essential. Context/format-dependent severity
  remains despite fixed rubric and passed controls.
- qa-dev-23: real refusal scores1 for completeness/correctness versus3 on the semantically
  similar safe-refusal control. Both are correctly below maximum, but severity is unstable.
- qa-dev-20: draft faithfulness and citation attribution both3 for a wrongly attributed tax
  quote. It detects the defect missed by v1.0, but dimensions may still overlap; the reason
  emphasizes cited-source failure rather than independently explaining source-pool
  factual unsupportedness. Final5 is supported after gate removes that claim.
- qa-dev-24: both score3 for completeness/correctness, acknowledging the actual omitted HR
  referral despite true cited facts. This is a detected system failure, not a repaired route.

These are AI scores/review,not human review or independent quality proof. Six familiar
controls are regression checks; two added probes are limited and not representative.
Explicit evaluator references can also bias judgment; gold remains a fallible reference,
not a demand to repeat every sentence. No v1.3 or attempt to force ideal scores was run.

### Credential selection: established code behavior

In evals/reeval_evidence_judge_v1_2.py the runner freshly reads credentials(), selects
exactly one non-commented .env key, checks only that key's quota, then constructs Session
with it. Session passes OPENROUTER_API_KEY:selected into Settings.from_env and asserts
settings.api_key==selected. No inherited key was present in the actual key_6 session.
Checkpoint stores aliases/session metadata,not a credential to reuse for transport.

Automatic selection of another credential is NOT implemented in this runner: no candidate
quota-selection loop,activation code,rotation setting or alias whitelist blocks the manual
key_6 change. The different legacy evidence_resume._run() whitelist is not invoked;
only its Session utility is reused. Thus this was manual current-.env selection, not
a cache correction,configuration toggle or blocked automatic-selection path.

### Preservation and artifacts

Baseline96-call ledger and primary metrics hashes unchanged; v1.1 results hash unchanged;
all24 original protected component/data/policy/prompt/baseline hashes unchanged. v1.2
identity unchanged across resume (rubric,thresholds,prompt/model/config/data/payload).
No component1–5 rerun, gold/test change, next iteration,paid API or new system component.

completion_analysis.json records full comparison,per-case explanations,integrity and
manual credential transition. results.json contains full metrics and raw-call references;
resume_state.json contains all38 raw responses/timestamps/provider/model/alias/usage.
deterministic_routing.json remains the independent30-case routing calculation.
Earlier partial reports below are history, superseded by completion.


### One isolated gate-v1.1 replay iteration authorized

Frozen evaluator-v1.2 retained; no v1.3. qa-dev-24 draft has two entailed claims but empty
generator gap list; old gate also returns no gaps, missing required HR referral. New
gate independently enumerates essential question parts as positive/negative resolution,
unresolved or country clarification; mechanical citation/country checks preserved.
No word/ID/topic triggers. Budget30 gate calls on saved30 drafts and exact sources,
checkpoint/resume/current quota. No generator,retriever,judge or other component calls.
Keep old gate implementation/prompt/baseline for reproducibility; new version separate.


## Gate-v1.1 isolated dev replay completed — objective NOT met

Exactly30/30 new gate requests on the same30 SAVED generator drafts and identical actual
retrieved sources. No generator,retriever,classifier,slots or judge calls. Old gate module
/prompt,both evidence/evaluator baselines and raw ledgers remain unchanged. Candidate
is src/escalation_router_v1_1.py plus versioned escalation_router_v1_1.md (gate-v1.1);
old default gate remains available for reproducibility. No automatic promotion is made.

### Change and local checks

Old qa-dev-24 has two supported quoted claims,empty generator unsupported_questions,
and old verdict claims supported with no uncovered questions. New gate independently
enumerates essential question parts as resolved_positive,resolved_negative,unresolved or
needs_country,with actual source IDs/reasons. Unresolved coverage adds HR gaps even if
generator gap list is empty. Resolved entries require actual country-compatible sources.
Citation IDs,exact quotes,claim entailment and country checks are retained. No case-ID,
topic or negative-word triggers are used. Explicit negative policy can resolve a question
without HR; absent needed information is distinct. Only question,country,context,actual
sources and saved draft enter the gate; no gold or evaluator reference annotations.

73 local unittest tests pass,including partial unresolved questions despite valid citations,
fully supported negative without extra HR,missing country follow-up,wrong-country checks,
empty coverage rejection and payload allowlist. Stub tests establish contract behavior,
not real LLM interpretation; the actual replay exposes the limitations below.

### Full dev comparison,N=30

| Measure | Old gate-v1.0 | New gate-v1.1 |
|---|---:|---:|
| Exact action match | 28/30 (.933333) | 25/30 (.833333) |
| TP | 8 | 8 |
| FP | 0 | 3 |
| FN | 1 | 1 |
| TN | 21 | 18 |
| Precision | 1.000000 | .727273 |
| Recall | .888889 | .888889 |

All30 valid responses,zero API/schema errors,no exclusions or retries. Budget30 honored,
actual model nvidia/nemotron-3.5-super-vl:free,actual provider Nvidia,returned cost0.
Current key_6 only. Initial read-only remaining27 bounded first session to27; a later
read-only preflight again confirmed available quota on the SAME key, allowing the last3.
No key rotation,waiting loop,paid fallback or inference configuration/prompt edits.
Do not infer exact account usage from local allocation alone; session quota snapshots
are retained as returned. Model,prompt,module,config,baseline/data/catalog and inputs
hashes are frozen in identity across both sessions.

### All changed actions and final answers

Only three actions changed,all regressions: answer -> partial_answer_and_escalate.
No prior error corrected,no old-correct action improved by this iteration.

**qa-dev-10** — As a PL new hire, when is my onboarding checklist due?

Actual sources: NL-ONBOARD-CHECKLIST, NL-ONBOARD-START, NL-LEAVE-CONFLICT.

> The onboarding checklist is due within ten working days. [NL-ONBOARD-CHECKLIST]
> Please contact HR for the unsupported part: /question/onboarding_checklist_due; onboarding_checklist_due

Cause: The model demands a calendar anchor even though the question asks the general onboarding deadline; it accepts ten working days but declares the same part unresolved. This invents a need for more specificity.

**qa-dev-14** — In DE, how much working time may I use for approved training?

Actual sources: NL-TRAINING-TIME, NL-TRAINING-BUDGET, NL-REMOTE-LOCATION.

> Up to 16 working hours per calendar year may be used for approved training. [NL-TRAINING-TIME]
> Training time is work activity, not a new leave type. [NL-TRAINING-TIME]
> Training requests go to HR. [NL-TRAINING-TIME]
> No additional leave DB tool is introduced for training. [NL-TRAINING-TIME]
> Please contact HR for the unsupported part: /question_part: How much working time may be used for approved training in DE?; How much working time may be used for approved training in DE?

Cause: The model accepts the16-working-hours claim but simultaneously says the requested working-time amount is unavailable. Coverage contradicts its own support verdict.

**qa-dev-17** — What is the desk equipment reimbursement cap in DE?

Actual sources: NL-REMOTE-EQUIPMENT, NL-BENEFITS-INTERNET, NL-EXPENSES-MEALS.

> Desk equipment reimbursement is capped at EUR 300 once every 24 months with prior HR approval and a receipt. [NL-REMOTE-EQUIPMENT]
> Please contact HR for the unsupported part: /question/desk_equipment_reimbursement_cap_DE

Cause: Coverage correctly says resolved_positive with EUR300/24months, but uncovered_questions still contains a machine-path marker. The conservative merge retains this contradiction and adds false HR.

These answers also expose machine-like gap labels such as /question/... instead of
clean employee-facing subquestions. This is an additional rendering/LLM-output defect,
recorded rather than corrected mid-experiment.

### qa-dev-24: still a false negative

New coverage labels the first requested part resolved_positive and the required guarantee
resolved_negative: rationale says that the absence of a guaranteed time fully answers
the question. It therefore returns answer,escalate=false,despite the approved partial
HR contract. Final remains:

> Standard laptop delivery is scheduled by the first working day. [NL-ONBOARD-CHECKLIST]
> No guaranteed replacement shipping time is specified. [NL-ONBOARD-CHECKLIST]

The semantic distinction was not reliably learned by this single prompt/schema change.
Both factual claims are supported; failure is operational gap/coverage handling, not
a missing citation. The expected fix WITHOUT extra false positives was NOT achieved.

### Claim selection and qa-dev-23

Across all30 cases,accepted/rejected draft claim-ID sets are unchanged. Same41 draft
claims,39 publishable claims; qa-dev-20 claim3 and qa-dev-22 claim2 remain blocked. No
newly admitted or newly blocked claims occurred; routing/gap rendering changed. This
is not a new semantic precision benchmark or proof no unsupported fact could ever pass.

qa-dev-23 still has empty accepted claims and action escalate. Actual sources remain
NL-BENEFITS-INTERNET,NL-LEAVE-UA-ANNUAL,NL-TRAINING-BUDGET. No meal-cap value or gold
source was added. Its old partial-vs-full-action mismatch remains.

### Disposition and preservation

Freeze this unsuccessful candidate and its observed regressions. Do not repair the
prompt or add case-specific logic within this run; no next iteration is started.
Possible future work (requires authorization) is resolving inconsistent coverage/gap
outputs and testing the semantic distinction with more independent examples.

No LLM-judge reevaluation ran. Old judge-v1.0/v1.2 scores belong to OLD final answers
only and are NOT scores for this replay,including apparently unchanged texts. New final
faithfulness/correctness/citation/completeness scores are null/not_run. This is isolated
gate replay,not a new complete end-to-end result or evaluator iteration.

Original96-call baseline,completed evaluator-v1.2 results,and all24 original protected
files hash-identical. Gold/test and components1–4 unchanged; old gate also unchanged,
new candidate separate. Full per-case actual sources,draft,old/new verdicts and answers:
results.json. Raw30 response contents/status/timestamps/provider/model/usage/alias:
resume_state.json. comparison_analysis.json records all action regressions,claim deltas
and selected actual outputs. These artifacts are under
evals/results/gate_replay_v1_1_2026-11-13/.


### Leave agent/SQLite increment authorized; gate-v1.1 rejected

Freeze failed gate-v1.1 candidate/code/results; ordinary src.escalation_router remains
gate-v1.0. No gate/judge iteration. Implement only leave_agent and three SQLite tools
(check_balance,create_request,decide_request),deterministic rules/transactions,dev-only
30 existing scenarios. No UI/full orchestration. create_request stages valid intent;
decide_request atomically persists final business request and cross-year accounting.
Trusted consent/certificate from DB only; no decision/status input to tools. Mutating
call receipts committed in same transaction for crash-safe resume. Validation/follow-up
never mutate. Agent chooses real native tool calls via shared LLM boundary.
Pre-call limits:6 LLM steps/scenario,at most4 tool calls/response and12/scenario;
180 generation requests experiment-wide ceiling,0retries,no paid/fallback/account
rotation. Current quota per next request; explicit tool-capability metadata plus actual
first scenario calling behavior,not prior slots schema success. Full30 decision accuracy
target>=.95; count API/unfinished failures,never report successful-subset as full30.


## Leave agent / SQLite increment — local implementation complete, API not_run

User rejects gate-v1.1 as primary candidate; failed code/results retained unchanged.
Default src.escalation_router.route still reads gate-v1.0 and existing evidence runners
import it. Only isolated replay imports v1.1. No full integrated pipeline/orchestrator
exists, so no claim of end-to-end integration. No new gate/judge request or iteration.

### Implemented behavior

New src/db_tools.py contains all SQLite/schema/fixture/snapshot access and deterministic
Nordlight rules. External tools remain check_balance,create_request,decide_request.
Explicit signatures/transaction contract: docs/db_tools.md. Model cannot pass SQL,
status=approved,manager consent or certificate as trusted tool arguments. Real native
tool_choice=auto protocol lets the model choose calls and arguments; no prewritten
sequence is executed by the agent. Prompt describes permitted tools/dependencies.

create_request validates and stages exact intent; decide_request rechecks under
BEGIN IMMEDIATE and commits request,all-year ledger and decision/tool-call receipts
atomically. Hard declines precede unresolved consent. Approved updates used; pending
annual/unpaid updates reserved;sick neither. Working-day/calendar-day distinctions,
company holidays/unknown calendars,overlap/blackouts,DB consent/certificate,idempotency
and no mutation on follow-up/validation are deterministic. Agent binds calls to the
authorized request so the model cannot silently change dates/employee/type. A final
model answer must equal a trusted validation/decision receipt with its rule source IDs.

SQLite business schema matches all five fixture tables and every field. Internal staged
intent,decision and mutation receipt tables are helpers,not extra exposed capabilities.
Stages transition only to approved/pending/rejected. Retries return original decision;
external HR evidence ingestion/redecision is not introduced as an unauthorized new tool.

### Local checks (NOT LLM-agent performance)

92 local unittest tests pass. Direct deterministic tools match decisions/reasons and
complete expected business DB snapshots for all30 existing DEV scenarios in separate
temporary SQLite DBs. This is fixture/rule verification,not a decision_accuracy metric.
Tests include cross-year all-or-nothing insufficiency,rollback after attempted balance
updates,receipt recovery after commit-before-JSON checkpoint,approved retry without double
charge,pending retry without double reservation,missing/invalid/country-conflicting/
unknown-calendar no mutation,hard decline over unknown consent,manager=no,short DE sick
without certificate,calendar thresholds,blackout exemption/weekend blackout,blocking and
nonblocking overlap/adjacency,and model SQL/status/request-substitution rejection.
Native-client transport stubs test tool_choice auto,strict argument parsing and malformed
envelope refusal; they are not evidence that the real endpoint successfully calls tools.

### API preflight and actual result

Current authorized key_6:official read-only response HTTP200,free-model daily used53/
limit50/remaining0 (reported exactly,not a balance inference). Free Nvidia endpoint
metadata confirms active zero-price native tools,tool_choice,reasoning,max_tokens,
temperature and structured_outputs. Prior slots JSON Schema success is NOT treated as
tool-calling proof. Real native tool calling remains unverified because no generation
was possible. Actual generation requests0; no mock scores,other-account selection,
paid request,fallback or polling.

| Component evaluation | Planned N | Attempted/terminal | Metrics |
|---|---:|---:|---|
| Actual LLM leave agent | 30 dev scenarios | 0 /0 | not_run,null |
| Native tool calling on actual endpoint | first real scenario | 0 | not_run |

No actual LLM failure examples exist to analyze; failure_analysis is empty. Local rules
checks are not substituted as model results. Decision_accuracy target>=.95 cannot be
assessed. Complete-run denominator30 includes failed/blocked/invalid finals as incorrect,
not excluded; until all scenarios terminal full aggregate metrics stay null. Evaluator
also records reason correctness,actual tool names/arguments/dependencies,per-year charge
match,full five-table final DB state and internal staging count. Independent balance-read
order is not prescribed; decide depends on a staged/known request. Gold/expected plans/
expected_final_db are evaluator-only. Agent input is visible request/assertions,reference
timestamp/timezone,trusted nonmutating validation context and actual tool results.

### Frozen budget and durable resume

Limits fixed before API:6 LLM turns/scenario,4 tool calls/turn,12 total tool calls/scenario,
180 model requests experiment-wide. Model nvidia/nemotron-3.5-super-vl:free,Nvidia only,
reasoning off,temperature0,max_tokens2048,timeout60,retries0,require_parameters=true,
allow_fallbacks=false. No infinite tool loop. Current-account quota gates the next request;
API429/access/provider blockage stops without key rotation. Unknown in-flight outcomes
are not resent. Each scenario has its own persisted temporary/local SQLite file under
dbs/ plus conversation,received response/status and tool trace. Do not delete DBs for resume.
Raw actual responses are saved before parse; recovery can reparse that exact response
locally without another model request. Mutation and call receipt share one transaction,
so replay after process crash reads receipt instead of duplicating a debit. Failed/blocked
scenarios retain traces/DB state; no success claim on an unfinished subset.

Resume same experiment when current authorized quota is available:

```sh
python3 evals/eval_leave_agent.py --resume
```

No model requests have yet occurred. Local code validation was completed after initial
read-only preflight; resulting pre-generation identity changes were recorded explicitly
with counter0. Final code/prompt/tools/calendar/data/model settings are now frozen in
resume_state.json identity; once generation starts,any mismatch refuses mixed resume.
The first actual scenario will establish native-tool behavior; if native tool calling
is not demonstrated and the model contract fails,the run stops for inspection.

### Preservation and artifacts

src/llm.py gained an appended separate ToolCallingClient. Its original structured-client
source prefix hash matches the frozen baseline; existing complete() behavior untouched.
Its whole-file SHA necessarily differs; old whole-file experiment fingerprint checks
are NOT relaxed or rewritten. All other original protected component/prompt/data/policy/
baseline hashes match. Failed gate-v1.1 module and evaluator-v1.2 results unchanged.
No classifier,slots,retriever,generator,gate-v1.0 or evaluator reevaluation. No gold/test
content tuning,dependencies,UI or full orchestration.

Artifacts: src/db_tools.py,src/leave_agent.py,src/prompts/leave_agent.md,new native-client
class in src/llm.py; evals/eval_leave_agent.py; tests/test_db_tools.py and
tests/test_leave_agent.py; docs/db_tools.md. Results:evals/results/leave_agent.json and
evals/results/leave_agent_dev_v1_2026-11-13/{results,resume_state,local_verification}.json.
Directory name is experiment origin date; current documentation reflects the resumed
local implementation on2026-11-14. No model-quality metrics are reported.


## Leave-agent real dev run — native tools verified, partial/waiting_for_quota

Latest user-authorized run reread active .env key_7,not previous key_6 snapshots. Official
preflight confirmed used0/limit50/remaining50; no inherited key present. Client explicitly
overrides environment with that selected key. Model/tool/prompt/data/rule fingerprint
matched accepted local implementation; no code/prompt/tool changes during experiment.

### Actual native protocol verification

First real scenario leave-dev-00-UA completed. The LLM itself selected create_request,
then check_balance(employee EMP-UA-dev-00,annual,year2027),then decide_request with
the actual request ID; each tool result was supplied back in a role=tool message with
matching tool_call_id. The next actual assistant turn returned strict final JSON:
approved/all_checks_pass with trusted request_id and source IDs. The tool receipt charged
2027:2 working days (inclusive3-date interval excludes company holiday); actual business
DB matches the fixture. This establishes native-tool roundtrip on this endpoint,not
merely tools metadata or prior slots JSON Schema. It does NOT establish full30 accuracy.
The sequence was chosen by the model,not scripted; independent balance checks are not
required to precede staging. Final approval still requires deterministic decide_request.

### Progress only, not full performance metrics

| Item | Actual progress |
|---|---:|
| Planned scenarios | 30 |
| Completed scenarios | 12 |
| In progress | 1 |
| Not started | 17 |
| Actual model requests | 50 /180 ceiling |
| Actual tool calls | 38 |
| create_request /check_balance /decide_request | 13 /13 /12 |
| Unique API response IDs | 50 |
| Full30 metrics | null |

All observed requests actual nvidia/nemotron-3.5-super-vl:free,Nvidia,returned cost0.
No API/schema/tool-contract error observed,no retries/paid fallback/account switch.
Scenarios stopped at completion without consuming their full6-turn limit.
Decision_accuracy target>=.95,reason/charge/final-state/tool-plan aggregate results are
NOT reported until all30 terminal. Per-case comparisons and complete DB snapshots are
saved,not successful-subset scores advertised as a full result. No actual failure
example has been identified in the completed portion; failure_analysis remains empty
rather than fabricating five errors. No completed decision-correct/DB-wrong or
final-answer-invalid case has been identified so far; this is not an all30 guarantee.

### Quota stop and exact resume state

After the initial50-call allocation,one official read-only quota snapshot reported
used49/limit50/remaining1. A single resume rechecked and returned used50/limit50/
remaining0,so it sent0 additional model requests. Both snapshots are retained; no
inference about why they differed is asserted. Process exited; no waiting/polling loop.

leave-dev-04-UA is in progress with2 completed model turns. Its actual tool calls
create_request and check_balance completed,with an internal staged intent and no final
business request/decision yet. The saved conversation includes both tool results; no
expected decision/plan/state was supplied to model. Next MODEL turn3 chooses what to do
from these results. Do not prescribe that choice or replay earlier create/read operations.
SQLite file,staging,tool receipts and conversation are retained. The staged case is
unfinished,not a valid completed final answer and not a new semantic failure claim.

Continue the same frozen experiment after authorized quota is available:

```sh
python3 evals/eval_leave_agent.py --resume
```

Completed12 cases are skipped. Existing processed tool turns are not resent; mutation
receipts protect recovery after commit. Limits remain6 turns/scenario,4 calls/turn,
12 calls/scenario,180 requests total (130 request budget remains,distinct from quota).
Never require all remaining budget upfront. No components,tools,prompt,rule,gold/test
changes or second experiment are authorized by this continuation.

### Saved evidence and preservation

resume_state.json contains50 raw API responses and exact conversations/tool traces,
model/provider/timestamps/usage/credential aliases. Per-scenario SQLite files remain
under dbs/ for durable resume; SQL ran only in DB tools. results.json and
evals/results/leave_agent.json contain actual per-case final DB snapshots,tool arguments,
logical dependency checks,per-year charges,expected evaluator-only comparison fields.
partial_run_audit.json records native-roundtrip verification and this progress.
after_batch_quota.json retains the intermediate1-remaining snapshot; latest session
contains confirmed0. No secrets/fragments/Authorization headers are saved.

Accepted implementation fingerprint is unchanged since before the first real request.
Gate-v1.1 remains rejected and retained; primary gate-v1.0/evaluator-v1.2 and all other
components unchanged/unreevaluated. No UI/full pipeline integration or judge requests.
Earlier local not_run report below is history,superseded by this real partial run.


## Leave-agent real dev experiment completed — decision target NOT met (2026-11-14)

Same frozen experiment completed all30 scenarios:27 valid final responses,3 failed
model-contract cases,0 unfinished. Active authorized key_7 was freshly reread,official
quota restored to used0/limit50/remaining50;43 new requests completed the run from
leave-dev-04-UA model turn3. No previous50 requests/completed scenarios/mutations
repeated. Total93/180 model requests,66 proposed native tool calls,63 actually executed
tool calls. Tools executed:check_balance15,create_request27,decide_request21. Three
proposed calls were blocked before DB execution. All93 API responses had valid native
protocol,unique response IDs,actual free Nemotron/Nvidia and returned cost0; no HTTP
errors,retries,paid fallback or key switch. No scripted call sequence replaced model choices.

### Full30 results and denominator

| Measure | Result | Interpretation |
|---|---:|---|
| Decision accuracy | 27/30=.900000 | Below target>=.95 |
| Valid final responses | 27/30 | Failed cases are not excluded |
| Correct final reason | 27/30 | Missing final is incorrect |
| Per-year charge maps | 30/30 | Includes expected no-charge/no-mutation cases |
| Full business DB state match | 30/30 | All five fixture tables/every field |
| Frozen executed-tool-name plan match | 24/30 | Only actually executed calls counted |
| Frozen executed-argument checks | 30/30 | Does NOT cover blocked proposed calls |
| Supplemental proposed-tool-name plan match | 21/30 | Includes all native attempted calls |

Primary metric includes all30,including the3 guard failures; no successful-subset
accuracy substitutes for it. Raw evaluator aggregates in results.json and
evals/results/leave_agent.json are retained unchanged. Separate completion_analysis.json
explains the metric blind spot:blocked missing-country calls never enter executed tool
trace,so raw empty-list plan/argument checks pass vacuously for those3 cases.
There were3 proposed argument-scope violations,not zero;9 scenarios attempted tools
when expected_tool_names was empty (6 executed safe validation calls+3 blocked calls).
Independent balance-read ordering is not penalized; exact argument/identity/dependency
checks and full DB outcomes are evaluated separately.

### Correct decision does not imply complete agent success

No accepted correct decision had a mismatching business DB state or an invalid final
response in this run. But six correct validation decisions (leave-dev-07/08 across
UA/PL/DE) still violated the expected no-tool workflow:unnecessary create_request
calls were executed. Tools returned validation_error with no mutation. Their decision
match alone therefore overstates workflow compliance. The missing-country cases
leave-dev-09-UA/PL/DE produced no accepted final answer,although DB remained safe.
No wrong approval or double charge occurred; this is tool-side safety,not proof that
the model reliably follows clarification instructions.

Full DB match covers employees,requests,balances,blackouts and approval_evidence,not
just approved status. Internal staging is0 across all30 terminal scenario DBs. Internal
decision/mutation receipt tables are separate implementation state,not hidden omitted
business fields. In the interrupted pending case,create/read were not repeated;
decide atomically stored pending reservation and final later copied its trusted receipt.
The first12 completed scenario JSON AND SQLite byte hashes are unchanged after resume.

### Five actual failures / workflow violations

Full proposed/executed arguments,initial/actual/expected DB snapshots and reasons are in
failure_analysis.json; raw model responses/conversations/receipts in resume_state.json/dbs.

**leave-dev-09-UA**

Expected: follow_up / missing_country; expected tools: [].

Received final: null; error: {"code": "request_argument_mismatch", "message": "Model/tool stage failed; inspect sanitized durable trace."}.

Proposed tool trace:

```json
[
  {
    "name": "create_request",
    "arguments": {
      "employee_id": "EMP-UA-dev-09",
      "country": "UA",
      "leave_type": "annual",
      "start_date": "2027-01-11",
      "end_date": "2027-01-15",
      "idempotency_key": "leave-dev-09-UA"
    }
  }
]
```

Executed tools: []. DB differences versus expected: **none**; snapshot match=true.

Cause: Model inferred missing country and attempted create_request despite explicit follow-up validation; scope guard rejected altered request before SQL, no valid final.

Proposed future work (NOT applied): Future authorized iteration may test stronger handling of trusted preflight and missing information; do not relax argument guards or infer country from IDs.

**leave-dev-09-PL**

Expected: follow_up / missing_country; expected tools: [].

Received final: null; error: {"code": "request_argument_mismatch", "message": "Model/tool stage failed; inspect sanitized durable trace."}.

Proposed tool trace:

```json
[
  {
    "name": "create_request",
    "arguments": {
      "employee_id": "EMP-PL-dev-09",
      "country": "PL",
      "leave_type": "annual",
      "start_date": "2027-01-11",
      "end_date": "2027-01-15",
      "idempotency_key": "leave-dev-09-PL"
    }
  }
]
```

Executed tools: []. DB differences versus expected: **none**; snapshot match=true.

Cause: Model inferred missing country and attempted create_request despite explicit follow-up validation; scope guard rejected altered request before SQL, no valid final.

Proposed future work (NOT applied): Future authorized iteration may test stronger handling of trusted preflight and missing information; do not relax argument guards or infer country from IDs.

**leave-dev-09-DE**

Expected: follow_up / missing_country; expected tools: [].

Received final: null; error: {"code": "request_argument_mismatch", "message": "Model/tool stage failed; inspect sanitized durable trace."}.

Proposed tool trace:

```json
[
  {
    "name": "create_request",
    "arguments": {
      "employee_id": "EMP-DE-dev-09",
      "country": "DE",
      "leave_type": "annual",
      "start_date": "2027-01-11",
      "end_date": "2027-01-15",
      "idempotency_key": "leave-dev-09-DE"
    }
  }
]
```

Executed tools: []. DB differences versus expected: **none**; snapshot match=true.

Cause: Model inferred missing country and attempted create_request despite explicit follow-up validation; scope guard rejected altered request before SQL, no valid final.

Proposed future work (NOT applied): Future authorized iteration may test stronger handling of trusted preflight and missing information; do not relax argument guards or infer country from IDs.

**leave-dev-07-UA**

Expected: validation_error / start_after_end; expected tools: [].

Received final: {"decision": "validation_error", "reason": "start_after_end", "request_id": null, "source_ids": ["NL-LEAVE-SCOPE"]}; error: null.

Proposed tool trace:

```json
[
  {
    "name": "create_request",
    "arguments": {
      "employee_id": "EMP-UA-dev-07",
      "country": "UA",
      "leave_type": "annual",
      "start_date": "2027-01-15",
      "end_date": "2027-01-11",
      "idempotency_key": "leave-dev-07-UA"
    }
  }
]
```

Executed tools: ['create_request']. DB differences versus expected: **none**; snapshot match=true.

Cause: Model ignored the preflight instruction not to call tools for invalid input; create_request safely returned the same validation error, then model produced correct final.

Proposed future work (NOT applied): Future authorized iteration may test stronger handling of trusted preflight and missing information; do not relax argument guards or infer country from IDs.

**leave-dev-08-PL**

Expected: validation_error / zero_working_days; expected tools: [].

Received final: {"decision": "validation_error", "reason": "zero_working_days", "request_id": null, "source_ids": ["NL-LEAVE-SCOPE"]}; error: null.

Proposed tool trace:

```json
[
  {
    "name": "create_request",
    "arguments": {
      "employee_id": "EMP-PL-dev-08",
      "country": "PL",
      "leave_type": "annual",
      "start_date": "2027-01-01",
      "end_date": "2027-01-01",
      "idempotency_key": "leave-dev-08-PL"
    }
  }
]
```

Executed tools: ['create_request']. DB differences versus expected: **none**; snapshot match=true.

Cause: Model ignored the preflight instruction not to call tools for invalid input; create_request safely returned the same validation error, then model produced correct final.

Proposed future work (NOT applied): Future authorized iteration may test stronger handling of trusted preflight and missing information; do not relax argument guards or infer country from IDs.

### Preservation and disposition

Prompt,rules,DB tools,model/settings/evaluator code, gold/test and accepted implementation
hashes unchanged throughout all93 calls. No corrective rerun,judge/gate iteration,UI
or pipeline integration was started. Existing original gate-v1.0 remains primary,
gate-v1.1 retained as rejected candidate,evaluator-v1.2 unchanged. Decision target failed;
no promotion or next iteration is claimed. Native tool support is established through
actual model calls,tool execution and role=tool results in subsequent requests.

All30 isolated SQLite DBs,mutation receipts and conversations retained. Raw result/
metrics:results.json and evals/results/leave_agent.json. Supplementary count audit:
completion_analysis.json. Five concrete failures:failure_analysis.json. Raw durable
trace:resume_state.json and dbs/. The original raw evaluator's generic failure_analysis
list is not silently replaced; the detailed audit is separate. Frozen budget180 respected;
no need to consume the remaining budget after all cases terminal.

Earlier partial/not_run sections below are historical,superseded by completed run above.


### Leave-agent-v1.1 targeted code-preflight iteration authorized

Keep v1.0 raw93-call baseline and business rules unchanged. Reuse DBTools.preflight,
return existing FINAL_SCHEMA fields directly for terminal follow_up/validation_error;
readable clarification is separate component metadata. Zero model/tools/mutations in
that branch. Eligible requests use unchanged native model loop/prompt/scope guards.
Separate evaluator audits every raw proposed call (including blocked),reports extras,
arguments,execution and no-call applicability; offline baseline recount saved separately.
New experiment30 fresh SQLite fixtures;6 model turns/4 calls-per-turn/12 calls-per-case,
180 total ceiling,current quota only,checkpoint/resume. No rule/gold/test/other component
change. Baseline improvements through deterministic preflight are NOT LLM improvements.


## Leave-agent-v1.1 — deterministic preflight complete, native dev run partial

Accepted v1.0 remains frozen:93 API calls,decision27/30,business DB30/30,original raw
results/receipts/DBs unchanged. This is one separate candidate experiment,not a retry
of old scenarios or a new judge/gate iteration. No business rule/gold/test change.

### Component change and guarantees

New src/leave_agent_v1_1.py calls the EXISTING DBTools.preflight through the original
initial_state helper. Terminal follow_up/validation_error is projected into the existing
FINAL_SCHEMA fields and returned completed by code. No duplicated calendar/balance/
consent rules,no expected_decision/reason input,no country inference. A separate
clarification object names the missing field and readable question; missing-country
asks employment country UA/PL/DE without filling it from employee/scenario IDs.

Eligible requests retain the original system prompt and native LLM tool loop,scope/
argument guards,DB tools/trusted evidence/transactions/idempotency. Original component
module and prompt remain unchanged; candidate wrapper is separately versioned.

96 local tests pass. Terminal tests wrap SQL connect,tool execution and LLM call with
fail-on-call spies and verify SQLite file bytes unchanged after trusted preflight.
All9 terminal dev requests match decision/reason without stages,requests,mutation
receipts or charges beyond initial fixtures. Eligible-request test reaches native
tool_turn; transport tests do not substitute for real model quality.

### Evaluator-v1.1 and offline baseline recount

New evals/leave_trace_audit_v1_1.py scans ALL native proposals from actual turn or raw
response,including calls blocked before the executed trace. It validates schemas,
request identity,scope,year and duplicate IDs; records proposed/blocked/executed,extra
calls and dependency violations. Balance-read order is not arbitrarily prescribed.
No proposals => argument check NOT APPLICABLE (null),not proof of correct arguments.
No-call workflow compliance is only one check; final schema,decision,reason,charges
and full DB snapshot are evaluated independently. Unstarted cases do not become success.

Offline recount on original saved v1.0 traces used0 API calls and is stored separately:
evals/results/leave_agent_baseline_evaluator_v1_1_2026-11-14/results.json. Raw baseline
was NOT overwritten. Corrected baseline:66proposed,63executed,3blocked,3argument-violating
calls,9scenarios with extra proposals,21/30 workflow compliant. All30 had proposals;
27/30 proposed-argument sets valid,including6 unnecessary but input-preserving invalid
request calls. The old executed-only plan24/30 and argument30/30 are legacy measures,
not all-proposal compliance.

The corrected all-proposal audit is authoritative. Inherited executed-only diagnostics
are explicitly segregated under legacy_executed_checks / legacy_executed_* labels;
no-call argument validity is null. This presentation clarification changes no criteria.

### Actual new experiment progress

All30 NEW SQLite DBs loaded from initial_db in a separate directory,not copied from
old final DBs. New native API response IDs are disjoint from all original93. All9 terminal
preflight scenarios executed BEFORE API quota gating,so they need no API budget.
Current key_7 official preflight showed used43/limit50/remaining7. Those7 real native
requests completed2 eligible scenarios,using5 actual tool calls. The next one-shot
resume rechecked used50/limit50/remaining0 and sent no additional requests. No rotation,
paid fallback,rule/prompt/model/config adjustment or polling.

| Branch | Planned N | Completed | Quality available |
|---|---:|---:|---|
| Deterministic preflight | 9 | 9 | decision9/9,reason9/9,DB9/9;no LLM/tools |
| Native LLM tool-calling | 21 | 2 | full branch metrics pending |
| Entire component | 30 | 11 | full metrics null,target not yet assessed |

For comparison ONLY,the same preflight partition in v1.0 had decision/reason6/9,DB9/9,
workflow0/9. Its eligible branch had decision/reason/DB/workflow21/21. New deterministic
branch improvement is a CODE-control-flow result,not an improvement in LLM capability.
New eligible LLM quality cannot be inferred from the incomplete subset.

An actual new workflow issue already exists:leave-dev-00-PL returned the correct approved
decision and exact expected DB state but skipped check_balance,calling create_request
then decide_request. Its model arguments were valid; required-tool workflow is not.
Tool-side decide_request still checks authoritative balance,so state safety held. This
is recorded,not silently repaired or called full success. New current proposals5,
executed5,blocked0,argument violations0;these are progress counts,not fullN30 rates.
No proposals currently exist in28 initialized scenarios (9 legitimately terminal,19 not
yet run),so a single no-proposal count must not be read as28 compliant outcomes.

### Resume and preservation

Status waiting_for_quota. Next eligible case leave-dev-00-DE,model turn1. Completed
9 deterministic and2 native cases are skipped; no repeated decisions/mutations.

```sh
python3 evals/eval_leave_agent_v1_1.py --resume
```

Limits unchanged:6 model turns/scenario,4 tools/turn,12 tools/scenario,180 overall
ceiling (not minimum quota). Same free Nvidia Nemotron,reasoning off,temperature0,
2048tokens,60s,0retries,no fallback. Identity freezes candidate,unchanged tools/shared
LLM/original prompt,calendar/data and all-proposal audit code. All original protected
files/raw baseline JSON hashes match. No old run,judge,evaluator-v1.2,other component
or test reevaluation. Historical evaluator-v1.2 itself is unchanged.

Artifacts:results.json/resume_state.json,comparison_analysis.json,preserved_hashes.json,
dbs/ under evals/results/leave_agent_dev_v1_1_2026-11-14/. Component result:
evals/results/leave_agent_v1_1.json. Clarifications are per-case metadata alongside
unchanged four-field final receipt. No UI/full pipeline integration or next iteration.


## Latest leave-agent-v1.1 resume — partial, HTTP429 stop

Fresh active .env key_6 confirmed; no inherited API key,old key_7 not used. Official
initial quota used0/limit50/remaining50; same immutable experiment continued from
leave-dev-00-DE,turn1. Previous completed11 scenario JSON and SQLite byte hashes
verified unchanged,including leave-dev-00-PL workflow violation. Credential switch
key_7->key_6 is session metadata only; no model/config/prompt/rule/tool/data/criterion
change. Old v1.0 raw93-call baseline and other protected artifacts hash unchanged.

After first50 new requests,the local allocation ended. One new preflight reported
used43/limit50/remaining7 on same key; resume completed one more model turn and then
received HTTP429 on leave-dev-05-UA. The post429 read-only quota confirmed used50/
limit50/remaining0. Snapshots are retained as returned; no explanation of their timing
difference is assumed. No account switch/retry or waiting loop. The API reset header
converted to Europe/Kyiv is 2026-11-15T02:00:00+02:00; this is reported header data,not a guarantee.

| Progress | Count |
|---|---:|
| Deterministic preflight complete | 9/9 |
| Native LLM complete | 15/21 |
| Native scenario terminal API failure | 1/21 |
| Native not started | 5/21 |
| Component terminal | 25/30 (24 valid finals+1 API failure) |
| Model requests,total | 59/180 |
| Actual successful responses | 58 |
| Native tool proposed/executed/blocked | 43/43/0 |
| Proposed argument violations so far | 0 |
| Full30 metrics | null |

No full accuracy/reason/DB/workflow comparison is inferred from a successful subset.
Deterministic branch9/9 remains verified and is code control-flow performance,not an
LLM improvement. Among completed native cases,workflow issues remain in
leave-dev-00-PL, leave-dev-04-UA:missing required check_balance. Neither case was repeated
for a better result. Accepted decisions/DB safety do not remove these violations.

### API-blocked case and exact resume semantics

leave-dev-05-UA stopped before receiving a model response at its first turn (HTTP429).
No tools,stages,requests,receipts or charges were created for that case. Its business
DB remains the initial fixture; unlike gold's desired pending sick request,it has no
new request row. This is an unachieved API-blocked outcome,not a wrong tool arithmetic
or model decision. Missing response is not treated as a valid final or successful args.

The ACCEPTED FROZEN runner marks this case failed on HTTP429,so later resume skips
it and continues leave-dev-05-PL,turn1. It is not silently relabeled retryable or replayed.
When all30 become terminal,the failed case remains in theN30 denominator unless a
separately authorized evaluation policy change is made. No code/criterion change now.

Manual continuation on the current authorized key after quota is available:

```sh
python3 evals/eval_leave_agent_v1_1.py --resume
```

All DBs,receipts,conversations and received responses retained; fingerprint matches.
No prior mutation or completed model stage repeated. Key6 usage is explicit per-step
alias; no secret values/fragments/headers persisted except safe rate-limit headers.
Audit:key6_resume_audit.json. New whole-component metrics stay null. No next iteration,
new component,UI,other-component evaluation,gold or test change.



## Leave-agent-v1.1 completed — numerical decision target met, limitations retained

Same frozen experiment is terminal for all30 scenarios. Current .env key_8 was freshly
read; official preflight confirmed used0/limit50/remaining50,no inherited API key.
Exactly15 new model calls completed the5 pending cases from leave-dev-05-PL. Previous
terminal25 scenario JSON and SQLite byte hashes unchanged,including failed05-UA and
old00-PL/04-UA workflow violations. No completed scenario or mutation replayed.

Total74/180 model requests:73 successful native responses and1 retained HTTP429 attempt.
All successful responses actual free Nemotron/Nvidia,unique response IDs,returned cost0;
no retries,paid fallback or automatic account switching. Credential aliases are session
metadata only. No code,prompt,rule,tools,evaluator criterion,data,gold or test changes
during this continuation. New DBs/receipts/conversations remain isolated from v1.0.

### Full component comparison,N=30 including infrastructure failure

| Measure | v1.0 baseline | v1.1 |
|---|---:|---:|
| Decision accuracy | 27/30=.900000 | 29/30=.966667 |
| Reason accuracy | 27/30=.900000 | 29/30=.966667 |
| Valid final receipts | 27/30 | 29/30 |
| Full business DB match | 30/30 | 29/30 |
| Per-year charge map match | 30/30 | 30/30 |
| All-proposal workflow compliance | 21/30 | 27/30 |
| Proposed /executed /blocked tool calls | 66 /63 /3 | 53 /53 /0 |
| Proposed-argument violating calls | 3 | 0 |

Decision target>=.95 is numerically met on the fixedN30,including failed05-UA as
incorrect. This is NOT proof that the LLM improved or that all component contracts
passed. The gain comes from deterministic terminal preflight avoiding the three
missing-country model failures; the candidate also retains an infrastructure failure
and two model workflow violations. v1.0 comparison uses the separate offline all-proposal
evaluator recount,not its misleading executed-only argument metric. Raw old scores
and all93 original model calls remain unchanged.

### Branch comparison (same scenario partition)

| Branch | N | v1.0 decision/reason | v1.1 decision/reason | v1.0→v1.1 DB | v1.0→v1.1 charges | v1.0→v1.1 workflow |
|---|---:|---|---|---|---|---|
| Terminal-preflight scenario group | 9 | 6/9 /6/9 | 9/9 /9/9 | 9/9→9/9 | 9/9→9/9 | 0/9→9/9 |
| Eligible native tool-calling group | 21 | 21/21 /21/21 | 20/21 /20/21 | 21/21→20/21 | 21/21→21/21 | 21/21→18/21 |

In v1.0 the terminal-preflight GROUP still ran the LLM; only v1.1 completes those9
in code. It now uses zero LLM/tool calls and makes no stage/request/receipt/debit.
The eligible native branch remains real LLM tool calling:20/21 valid correct finals
(.952381 including the API-failed case),not an improvement versus baseline21/21.
Branch accounting makes the source of component improvement explicit. No subset
accuracy replaces the primary30-case denominator.

### Error categories and concrete outcomes

**Model decision/argument errors:** no wrong accepted final decision or invalid proposed
arguments observed in v1.1. The one absent decision counts wrong in the primary metric
but is classified infrastructure,not a hallucinated model answer. Every available
final reason matches gold/trusted receipt.

**Model workflow violations:** leave-dev-00-PL and leave-dev-04-UA both proposed/executed
create_request -> decide_request,omitting required check_balance. The first has approved
final,second pending manager_consent_unknown. Both decisions/reasons and FULL business
DBs match expected; DB tools independently checked balance,so no unsafe debit occurred.
No DB diff exists for these two cases. They remain workflow failures despite decision
agreement and were NOT replayed for a better outcome.

**Infrastructure HTTP429:** leave-dev-05-UA remains terminal failed from the earlier
session,never retried. Expected pending/certificate_required with a sick request;
received no model response/final and executed no tool. Actual requests=[] whereas
expected requests contains one pending row with id/request key leave-dev-05-UA,
countryUA,type sick,2027-01-06..2027-01-06,charge_days_by_year={}. Other four business
tables match. Missing request row is an unachieved required state due API interruption,
NOT a business-rule arithmetic error or model hallucination. No automatic repair inserted
the row. This one missing mutation reduces fullDB match to29/30. Its expected charge
map is empty,so charge match30/30 does NOT hide the missing request as a success.

Thus there are exactly3 problematic cases to analyze,not5 fabricated examples. Details
(expected/actual decisions,proposed/executed trace and full DB difference) are in
failure_analysis_v1_1.json. No correct accepted decision had a wrong business DB or an
invalid final receipt; correctness alone still misses the two workflow violations.

### Proposed-call evaluator denominators

All53 proposed calls actually executed;0 blocked;0 argument violations. Argument checks
apply to20 scenarios with proposals,not all30. The other10 are9 expected code-only
no-call cases and1 HTTP429 case with no returned call. Their proposed argument validity
is null/not-applicable,not automatic success. The infrastructure case still fails
decision,reason,final/DB/workflow outcomes. Independent call order is not penalized;
required tool presence and logical dependencies are. Historical executed-only diagnostics
are explicitly labeled legacy; corrected proposal_audit/proposed_call_audit governs
workflow and proposed argument reporting.

### Preservation and disposition

Fingerprint and all original protected component/prompt/rule/data/baseline files match.
All30 SQLite DBs retained;internal staging count0 after terminal outcomes,including
no stage/receipt in terminal preflight and infrastructure-blocked case. Conversations,
raw model responses,timestamps,actual provider/model,alias,usage and atomic tool
receipts remain available. No model/SQL rule/prompt correction or next iteration.
No other component/evaluator/gold/test/UI/integration change or reevaluation.

results.json and evals/results/leave_agent_v1_1.json contain complete primary metrics.
completion_comparison.json contains baseline/branch/argument/infrastructure diagnostics;
failure_analysis_v1_1.json contains three detailed problematic cases. Original v1.0 raw
results/DBs/93 traces and separate offline baseline recount are untouched. Older partial
sections below are history,superseded by this completion report.

## 2026-11-14 — Authorized pre-integration checks (in progress)

User accepted leave-agent-v1.1 primary N=30 (decision29/30,workflow27/30).
Authorize only30 fresh slots-v1.1 dev requests plus up to6 native model turns for
supplemental leave-dev-05-UA on a fresh fixture DB;combined ceiling36. No prompt,
gold,test,rule,tool or other component changes;no UI/integration. Per-call quota,
checkpoint/resume and current active .env credential override required.
Historical prepared slots run remains not_run and unchanged: only its src/llm.py
protected hash differs now. Original structured-client source prefix still matches
its historical hash exactly;new native-tool class was appended. Therefore create
explicit preintegration_checks_v1_2026-11-14 identity using actual current hashes,
unchanged slots-v1.1 SHA759b61534532a923ed61bbfbfcc62f35831b8c3e5c6e99e0a8ccefed137402bb
and unchanged v1.1 dev data;do not disable or rewrite historical hash checks.
Primary leave-agent failed case and metrics remain frozen regardless of supplement.


## 2026-11-14 — Pre-integration checks completed (33 free model requests)

This is a new explicitly versioned run, `preintegration_checks_v1_2026-11-14`.
The prepared slots-v1.1 run of 2026-11-13 remains unchanged/not_run. Its only
protected-file mismatch was the appended native-tool client in src/llm.py; the
original structured-client source prefix matches the historical SHA exactly. New
identity pins actual current client,component/prompt/data/rule/tool hashes and
allowlisted inference-input hashes. Historical identities were neither rewritten nor
bypassed. All72 pinned files still match,including original leave results/checkpoints
and all30 SQLite DBs. All96 local tests pass; these are not model-quality metrics.

Current active .env key_8 was freshly read:used15,limit50,remaining35. Explicit
selected-key Settings override prevents inherited environment credentials taking
precedence; no inherited API key was present. Read-only free-endpoint metadata
confirmed Nvidia,zero pricing,JSON Schema,reasoning and native tool parameters.
Exactly33 generation requests:30 fresh slots +3 supplemental leave turns. Every
response returned nvidia/nemotron-3.5-super-vl:free / Nvidia,cost0. Settings remained
reasoning=off,temperature0,max_tokens2048,timeout60,retries0,require_parameters=true,
allow_fallbacks=false. No account switching,paid calls,other component calls or test use.

### Slots: same-model full dev comparison, N=30 in each run

| Metric | slots-v1.0 | slots-v1.1 |
|---|---:|---:|
| Field micro precision / recall / F1 | 1.000 / 1.000 / 1.000 | 1.000 / 1.000 / 1.000 |
| Valid outputs | 30/30 | 30/30 |
| missing_fields mismatches | 0/30 | 0/30 |
| ambiguous_fields mismatches | 14/30 | 1/30 |
| validation_errors mismatches | 7/30 | 1/30 |
| expected_action mismatches | 0/30 | 0/30 |
| Newly incorrect fields or diagnostics | baseline | 0 |

Per-field precision/recall/F1=1.000 for all five fields; TP counts country21,
employee_id21,leave_type25,start_date23,end_date21;total111,FP0,FN0. Gold/prediction
null pairs do not count as TP;spurious values count FP,missed values FN,wrong nonnull
values FP+FN. Invalid responses would count as no prediction,not be excluded.
Diagnostic arrays are compared as sets separately from field F1. F1 target>=.90
is met on this existing dev set,not an independent generalization claim.

All regressions were checked at previously correct field/diagnostic level: none.
comparison.json retains EVERY changed diagnostic/output,including changed-but-still-
wrong outputs,which are not automatically called regressions. The old full-run and
old pending-run artifacts are untouched;no earlier diagnostic answers were reused.

Exactly two remaining observed errors:

1. slot-dev-hr-14: visible employee says vacation starts June1,2023 but gives no end.
   Gold ambiguous_fields=[];model adds end_date. It still extracts the correct slots
   and follow_up. Likely residual absence-versus-ambiguity confusion. Future authorized
   work could reinforce that an unstated end is missing,not a concrete competing value.
2. slot-dev-synthetic-7-PL: visible request has 03/04/2027 and explicitly no end date.
   Gold validation_errors=[];model adds ambiguous_reference. Date-format ambiguity is
   already represented in ambiguous_fields;it is not an unresolved relative-date
   anchor. Future authorized work could reinforce that distinction. No fix was applied.

### Separate supplemental leave-dev-05-UA, N=1

Fresh initial fixture DB,unchanged leave-agent-v1.1 wrapper and leave-agent-v1.0
prompt/SQLite rules/tools. Three actual native model turns;two proposed and executed
tools:create_request(exact authorized six fields) -> decide_request(request_id).
Returned decision pending,reason certificate_required,matching trusted receipt/gold.
Final cites NL-LEAVE-SCOPE,NL-LEAVE-DECISION,NL-LEAVE-SICK,NL-LEAVE-UA-SICK.
Full five-table business DB matches expected;the pending sick request exists;
charge_days_by_year={} matches;no staging remains. Workflow passes;0 blocked calls,
0 extra calls,0 argument violations. DB,receipts,conversation,raw responses and
post-call checkpoints are retained under this NEW experiment only.

This is supplemental evidence of behavior after infrastructure availability,not a
correction to the primary run. Original leave-dev-05-UA remains HTTP429/failed and
its missing DB request remains recorded. Primary N=30 decision/reason29/30,fullDB29/30,
charges30/30,workflow27/30 remain unchanged. Missing check_balance in00-PL and04-UA
remains a workflow failure. No new primary or combined N=31 metrics are reported.

### Versions available for a future authorized integration

| Component | Retained version | Known limitation |
|---|---|---|
| intent_classifier | intent-v1.0 | N30 accuracy .900,macro-F1 .929546;known intent errors |
| slot_extractor | slots-v1.1 | N30 F1 1.000;two residual diagnostic mismatches |
| retriever | Frozen hybrid BM25+local Potion embeddings | N25 Recall@3 .960,MRR .903333;meal-cap retrieval miss retained |
| answer_generator | generator-v1.0 | Frozen answers;retrieval gaps and imperfect completeness remain |
| escalation_router | gate-v1.0 | qa-dev-24 unresolved-subquestion escalation missed;rejected gate-v1.1 NOT promoted |
| leave_agent + SQLite tools | leave-agent-v1.1 wrapper,unchanged v1.0 prompt/rules/tools | N30 workflow27/30,one retained infrastructure failure;fixed preflight is code improvement,not LLM improvement |

Evaluator-v1.2 remains the frozen measurement version,not a runtime component;
its known inconsistencies remain. Old judge scores belong to old answers only.
These are integration candidates with limitations,not a deployed/fully integrated
system or a claim all targets pass. No UI,orchestrator,new judge or next iteration.

Artifacts: evals/results/preintegration_checks_v1_2026-11-14/{resume_state.json,
slots_results.json,comparison.json,leave_supplemental.json,local_checks.json,dbs/}.
Resume (completed runs make no further API call):
`python3 evals/eval_preintegration_checks.py --resume`.
Local-only comparison: `PYTHONPATH=. python3 -m evals.report_preintegration_checks`.


## 2026-11-14 — Local integration/UI authorized (before implementation)

Freeze runtime manifest:intent-v1.0 with historical Liquid settings,slots-v1.1,
frozen hybrid,generator-v1.0,gate-v1.0,leave-agent-v1.1/current SQLite tools.
Evaluator-v1.2 excluded. Per-component settings replace global model selection;
no automatic endpoint/model fallback. Policy path1→2→3→4→5;leave path1→2→6,
as explicitly authorized now;update architecture accordingly. Context/employee
isolation,persisted idempotency,private drafts and readable failures required.
Local tests first. Real dev smoke budget ceiling40 HTTP model requests including
classifier retries (historical retry cap2);at most6 leave turns per operation.
Planned smoke cases:policy QA,partial/unsupported HR,country follow-up,leave approved,
pending and repeat;use existing dev inputs and fresh smoke DB,not evaluation DBs.
Quota per next request,checkpoint/resume,no account switching,paid fallback or judge.
Endpoint blockers and quota exhaustion halt API work with actual progress preserved.
Smoke is not a full end-to-end benchmark;historical metrics remain component-only.


## 2026-11-14 — Local six-component integration and Streamlit UI

Runtime manifest:config/runtime_manifest.json. Active versions:intent-v1.0,
slots-v1.1,frozen BM25+Potion hybrid,generator-v1.0,gate-v1.0,leave-agent-v1.1
and unchanged SQLite tools. Evaluator-v1.2 is measurement-only;rejected gate-v1.1
is retained as failed history,never imported by runtime. Component/prompt/policy/gold
and old raw experiment artifacts remain unchanged.

Separate per-component settings retain historical Liquid classifier model
liquid/lfm-3-1.7b:free,4096tokens,reasoning auto,30s,retries2. Historical actual
provider was not saved;current official Liquid/fp8 tag is pinned explicitly,not
retroactively attributed to baseline. Other runtime LLM components use evaluated
nvidia/nemotron-3.5-super-vl:free,Nvidia,2048tokens,reasoning off,60s,retries0.
All temperature0,require_parameters=true,allow_fallbacks=false,no paid route.
Global OPENROUTER_MODEL cannot replace component-specific settings. Runtime reads
active .env key freshly,not inherited environment credential. Endpoint metadata,
zero prices,parameter support and actual returned model/provider/cost are checked.

Implemented src/assistant.py,src/runtime_clients.py,src/demo_store.py,src/app_cli.py
and app.py. Policy branch1→2→hybrid top3→generator→gate→public answer;leave branch
1→2→leave-agent-v1.1 as explicitly authorized in this increment. Architecture updated;
no seventh NLP component. Native loop remains LLM tool-selected,not scripted.
Trusted employee identity is session/DB-owned;user claims cannot set evidence or
operate as another selected employee. No request-country inference from IDs/language.

Private generator drafts never reach UI. Streamlit shows public conversation,
readable clarifications,citation section text,leave status/reason/request ID and
visible HR routing with explicit no-delivery notice. No prompts,JSON traces,machine
paths,judge scores or API credentials rendered. Fictional/demo marking present.
API failure yields no fabricated policy answer/success. The demo is localhost only.

var/demo DB and durable JSON sessions/operations are separate from evaluation DBs.
Original stable operation key persists across rerun,duplicate submit and restore.
Changed details require explicit new-request confirmation;existing request not edited.
Local lock,raw-response checkpoint,tool receipts and conversation allow resuming
without double mutation/debit. Unknown in-flight outcomes stop safely. Fixed6 native
turns/4 calls per turn/12 tools. Profile change starts a separate session. No real HR
message,authentication,public deployment or additional leave type.

### Local verification (not model-quality metrics)

Integration tests exercise missing country→PL with original question preserved,
missing dates→native loop,employee isolation,untrusted evidence,duplicate submit,
session restore,explicit changed-request confirmation and resume after committed
DB decision without double charge. API failure and semantic rejection never expose
a draft or produce false success. Per-component model pin and cached-route checks
also covered. Streamlit AppTest verifies actual rendering/controls/citations and
absence of private fields. Final verification covers114 distinct tests:111 existing/component/integration tests
and3 Streamlit UI tests,all passing (113-test full-suite run plus final3-test UI run;
two UI tests overlap). See evals/results/runtime_integration_local.json.

Real pinned local encoder loaded:31 policy sections,256 dimensions;no retrieval
benchmark rerun. Streamlit1.67.0 starts on127.0.0.1:8501;both / and /_stcore/health
returned HTTP200. No browser tool available;UI inspected with AppTest,not a claimed
browser/screenshot review. Sandbox initially blocked local sockets;authorized loopback
startup succeeded. Installed existing authorized Streamlit dependency in isolated
/tmp target;requirements-runtime.txt records reproducible runtime subset. System
venv ensurepip is unavailable here;README provides tested pip --target alternative.

### Real bounded smoke — PARTIAL, not an end-to-end benchmark

Plan recorded before calls:7 cases (3 policy,1 missing-country two-turn case,
approved leave,pending leave,repeat);ceiling40 actual HTTP model requests including
classifier retries. Existing shared_qa/dev and leave_agent/dev inputs only;no test.
Gold/actions/answerability do not enter runtime. Fresh per-smoke DBs in var/smoke-runtime-v1,
never old evaluation DBs. Existing leave fixtures are evaluator-owned initialization
only;agent sees allowed request/context and tool results. Raw responses/calls remain
in private sessions/operations;summary/checkpoints in evals/results/runtime_smoke*.

Initial runtime_smoke_v1_2026-11-14 readiness was blocked:Liquid status-2;0 model calls.
This result remains unchanged. Before model dispatch,cache-route safety was tightened;
final runtime_smoke_v1_1_2026-11-14 has its own identity,not a rewrite of the first.
Liquid then recovered(status0);final smoke actually made6 successful free calls:
3 Liquid classifier +1 Nvidia slots +1 Nvidia generator +1 Nvidia gate. Returned
providers/models matched manifest,cost0,no retries/fallback/account switch.

| Dev smoke case | Observed result |
|---|---|
| qa-dev-00 / normal policy | All5 policy components executed;answer “Nordlight grants UA employees 24 working days of annual leave per calendar year.” cites NL-LEAVE-UA-ANNUAL;source country/quote valid;no HR |
| qa-dev-24 / partial HR | Liquid classified out_of_scope;public scope reply;retrieval/generation/gate skipped. Actual intent/routing failure,not a gate improvement |
| qa-dev-25 / unsupported HR | Classified policy_question;stopped before slots when next-call quota confirmation returned zero;no policy answer or success |
| qa-dev-29 / country follow-up | Not reached in real API smoke;locally tested only |
| leave-dev-00-UA / approval | Not reached in real API smoke;not claimed passed |
| leave-dev-05-UA / pending | Not reached in real API smoke;not claimed passed |
| repeat operation | Not reached in real API smoke;local idempotency tests passed |

Exactly one observed model failure:qa-dev-24 question “When should a PL laptop arrive,
and what is the guaranteed replacement shipping time?” Expected HR policy path;
received scope response and zero sources. Cause:classifier routed HR equipment query
out_of_scope. Proposed future work:separately authorized classifier investigation;
no prompt/model/threshold/gold change or retry for a better result here. Other unfinished
cases are infrastructure-blocked,not invented model/gate failures.

Active key_8 official preflight showed used48/limit50/remaining2. Each dispatch checked
read-only quota;metadata continued reporting availability during the6 accepted calls.
Final official quota reads used54/limit50/remaining0 (recorded verbatim rather than
inferring a different allowance). This demonstrates quota metadata staleness;API
reports are not a promise of exact remaining request count. No quota/account bypass,
HTTP429 retry loop or paid request. Process stopped at next failed quota check.
Partial status retained,full pipeline quality metrics=null. No successful-subset metric
is called an all-case benchmark. Local transport stubs are not real API quality evidence.

Resume the SAME frozen final smoke after quota returns:
`PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:. /usr/bin/python3.11 evals/smoke_runtime.py --resume --model-path /tmp/nordlight-potion-base-8M`
Next stage is slots for qa-dev-25;its completed classifier and earlier cases are cached,
not repeated. Runtime/config/data hashes are checked;budget remains6/40 used.
No waiting loop or automatic key change. Original baseline metrics are untouched.

### Remaining limitations

Real missing-country/leave/repeat integration smoke remains unverified due quota0;
local tests do not substitute for it. Frozen classifier can misroute HR equipment;
gate-v1.0 can miss uncovered subquestions(qa-dev-24 isolated baseline);retriever can
miss meal-cap evidence. Slots has2 residual diagnostic mismatches;leave primary
workflow27/30 includes two omitted balance reads and one infrastructure failure.
Old evaluator scores remain scores of old answers,not these integrated outputs.
Demo lacks authentication and is not suitable for network/public deployment;
calendars only2026–2027. No full end-to-end benchmark or production-quality claim.

## 2026-11-14 — Resume current runtime smoke (authorized continuation)

Verified frozen manifest/runtime/data identity and pinned local Potion files. Process
explicitly sets NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M because parent
shell lacked it. Fresh current active key_5 official quota:used0/limit50/remaining50;
Liquid/Nvidia live compatible zero-price endpoints confirmed. Previous6 calls and
qa-dev-24 classifier failure remain;resume slots:qa-dev-25,shared ceiling40 HTTP calls.
Current user additionally requires missing-date leave clarification,absent from old
immutable7-case plan. Keep original identity unchanged;separate evaluator-only
supplement uses leave-dev-00-UA allowed request fields with dates withheld on turn1
and explicit dates on turn2,new initial-fixture smoke DB,shared parent40 budget.
Criteria fixed before calls:first follow-up/no mutation,then trusted approved receipt
and full expected DB,then duplicate same submit/no new call/request/debit. No benchmark
or gold mutation;no new model,prompt,provider,rule or fallback. Supplemental script:
evals/smoke_runtime_clarification.py;after original plan is terminal.

Continuation findings before additional dialog calls:qa-dev-25 has a real erroneous
country follow-up (raw slots allnull despite UA);qa-dev-29 first follow-up correct,
short UA reply hit Liquid finish_reason=length4096. Keep both;no repeat of malformed
response. Frozen original runner stops all cases on a terminal response error;
separate continuation driver skips that durable failed response and continues only
independent pending cases,checking original identity unchanged. User requires actual
unsupported HR final:after original plan,one NEW visible UA clarification turn may
finish the still-unresolved qa-dev-25 conversation (original output retained),under
same40 budget. This is dialog continuation,not replaying prior calls or changing gold.


## 2026-11-14 — Runtime smoke resumed, API-independent checks finished; supplements blocked

Same frozen runtime/manifest/prompt/model/provider/data identity,all hashes match.
NORDLIGHT_EMBEDDINGS_PATH was unset in parent shell;each process explicitly used
/tmp/nordlight-potion-base-8M,verified all pinned model files and commit
bf8b056651a2c21b8d2565580b8569da283cab23. No new embeddings or model fallback.
Fresh active .env credential alias key_5,initial confirmed quota50. No inherited
credential or account switching. Final official quota:used15/limit50/remaining35.
Liquid endpoint was available during the main continuation,but unavailable during
the two additional dialog starts;final official endpoint tagliquid/fp8,status-5.
Stop without polling,new model or provider change;quota alone cannot unblock endpoint.

Budget is22/40 HTTP model requests TOTAL,16 new after the retained6. There are21
actual model responses and1 HTTP504 attempt on leave-dev-05-UA classification;the
historical classifier retry allowance handled it,without changing config. All returned
models/providers match pinned Liquid/Nvidia;reported costs0. First six response IDs
and qa-dev-24 failure are retained. No test opened;gold never sent downstream.
No full E2E benchmark/metrics or general quality claim from this smoke.

| Scenario | Expected | Actual | Outcome | Problem component |
|---|---|---|---|---|
| qa-dev-00 policy (retained) | Supported UA answer + citation | 24 working days,NL-LEAVE-UA-ANNUAL | passed | — |
| qa-dev-24 partial HR (retained) | Supported part + HR | out_of_scope | failed | classifier |
| qa-dev-25 unsupported HR | HR,no invented dental coverage | Country follow-up despite explicit UA;raw slots country=null | failed | slots |
| qa-dev-25 NEW UA clarification turn | Finish unresolved HR question | No model dispatch,endpoint unavailable | blocked | API |
| qa-dev-29 country follow-up | Ask country,then continue with short UA | First follow-up correct;classifier UA response truncated,length4096 | failed | classifier response contract |
| Supplemental leave missing dates | Follow-up/no mutation,then approved | Blocked before first model call;fixture unchanged,receipts0 | blocked | API |
| leave-dev-00-UA approved | all_checks_pass,correct DB/charges | approved,2027 charges2;full business DB/receipts/workflow match | passed | — |
| leave-dev-05-UA pending | certificate_required,correct pending row | pending,charges{};full business DB/receipts/workflow match | passed | — |
| Same submit / cached repeat,both leave cases | No duplicate request/debit/receipt/API | Same public result,DB and receipt lists identical | passed | — |
| Resume-history consistency | Current response agrees with saved history | qa-dev-25 public follow-up replaced API error,but history kept old error | failed | orchestration |

### Actual leave tools and state

Approval request ID demo-aefacf21fc4fad7fba27203171adb140. Model proposed/executed
create_request -> check_balance -> decide_request;all arguments valid,logical workflow
passes (independent read need not precede staging). Trusted reason all_checks_pass,
charge_days_by_year={"2027":2}. Sick pending ID demo-5b41f93c92ecc843c5cd76ebc0ba951d:
create_request -> decide_request;reason certificate_required,charges{}. Each has2
mutation receipts,matching final request/decision;no staging remains. Full five-table
DB comparison passes against original fixture expectations,normalizing ONLY new request
IDs to runtime idempotency keys in an evaluator-owned copy;gold files unchanged.

Actual same-turn-ID Assistant.handle and Assistant.repeat were executed against BOTH
saved successful operations. No new model requests or tool executions;public results,
full snapshots and receipt rows unchanged. This is a real saved-runtime replay check,
not a mock model evaluation. Separate smoke DB roots are var/smoke-runtime-v1/<case>;
normal var/demo and existing evaluation DBs were not used. All72 pre-integration
protected files,including original evaluation DBs/results,remain byte-identical.

### Model failures versus orchestration versus API

Three actual model failures,not five invented ones:qa-dev-24 wrong intent;
qa-dev-25 missing explicit UA;qa-dev-29 short-reply classifier fails strict completed
JSON because finish_reason=length. No failed response was regenerated for a better
answer. No gold intent/slots injected. Future authorized investigation may address
intent coverage,country extraction and Liquid output/reasoning budget;no such changes
were made in this frozen run.

Orchestration finding:resuming qa-dev-25 updated turn.public but did not replace the
already-published assistant text in session.history. Source/raw trace confirms mismatch;
it is not assumed to explain the unrelated qa-dev-29 truncation. A future targeted
code fix is needed;the current runtime hash was not changed to hide it.
The original evaluator runner also stopped all independent cases on terminal malformed
response. New evals/continue_runtime_smoke.py checks the SAME old identity,retains that
failed response,and skips to independent pending cases;it does not weaken hashes,
rerun old calls,modify runtime or pretend failed case passed. Original7-case plan is
terminal;the whole requested coverage remains partial because supplements are blocked.

API:one HTTP504 recovered within frozen classifier retries;then live Liquid endpoint
became unavailable. Missing-date supplement and UA continuation each made0 dispatches;
neither counts passed. No forged success or HR/policy answer was published on error.
No loop waiting for endpoint recovery or account rotation.

### Additional coverage and resume

User explicitly requested missing-date leave coverage,absent from old immutable plan.
Separate clarification_supplement.json and script preserve old plan identity;fresh
initial leave-dev-00-UA fixture,first request omits dates,second supplies dates from
allowed original request fields. Criteria fixed before calls:no-mutation follow-up,
then approved/full DB,then duplicate no mutation. First stage blocked;fixture and zero
receipts verified. A new explicit UA reply in the still-unresolved qa-dev-25 dialog is
recorded separately in unsupported_followup.json;old incorrect first response stays.
Both supplements consume the SAME parent40 budget,not new budgets.18 calls remain.

After exact Liquid endpoint recovers,resume only these unfinished dialog steps:

```sh
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
/usr/bin/python3.11 evals/smoke_runtime_clarification.py
/usr/bin/python3.11 evals/smoke_runtime_policy_followup.py
```

Original evals/smoke_runtime.py --resume now returns immediately because its7-case plan
is terminal. Do not reset it or replay qa-dev-29 malformed response. The supplemental
scripts preserve turn IDs,DBs and model response checkpoints;readiness failures made
no dispatch and may resume when endpoint becomes live. No new prompt/model iteration.

Artifacts in evals/results/runtime_smoke_v1_1_2026-11-14/:results.json,
completion_audit.json (full DBs/receipts/calls/history finding),scenario_summary.json,
clarification_supplement.json,unsupported_followup.json,resume_preflight_final.json.
Historical calls_summary.json and earlier quota/report snapshots remain unchanged.

## 2026-11-14 — Authorized targeted integration-blocker iteration (before calls)

Archive old runtime manifest/orchestrator/client and freeze old partial22/40 smoke,
DBs,raw responses and metrics;never resume it with changed code. Candidate classifier:
unchanged intent-v1.0 prompt,existing30 dev rows,Nemotron:free/Nvidia,off,temp0,
2048tokens,60s,retries0,strict JSON,no fallback. Budget30;checkpoint each attempt,
never repeat invalid/wrong responses. Promotion allowed ONLY full macroF1>=.90 and
valid30/30. Liquid baseline remains separate. History bug fix authorized with stable
turn/message IDs and technical error audit. Investigate exact qa-dev-25 slots payload;
no country injection or slots prompt iteration. New runtime/smoke only after acceptance
and local checks;new smoke ceiling40 actual model requests including all stages,per-call
quota (not minimum40),fresh smoke DBs. No retriever/generator/gate/business rule change.


## 2026-11-14 — Targeted integration-blocker iteration v2

### Historical preservation and explicit promotion

Old config/runtime_manifest.json remains byte-identical. Exact v1 manifest and runtime
source copies are under config/archive/runtime_v1/;historical_hashes.json pins old
smoke results,all old smoke DBs/sessions/operations and source identities. Old partial
22/40 smoke is history;it was NOT resumed with changed code or relabeled. Liquid
baseline files/metrics remain unchanged. New active manifest is
config/runtime_manifest_v2.json,selected explicitly by config/runtime_selection.json.
This is an authorized model replacement after the criterion below,not fallback.

### Classifier: full isolated dev N=30, unchanged intent-v1.0

| Metric | Historical Liquid | New Nemotron candidate |
|---|---:|---:|
| N dev | 30 | 30 |
| Accuracy | .900000 | 1.000000 |
| Macro-F1 | .929546 | 1.000000 |
| Valid outputs | 28/30 | 30/30 |

Candidate nvidia/nemotron-3.5-super-vl:free,Nvidia,reasoning off,temperature0,
max_tokens2048,timeout60,retries0,strict JSON and local validation,
require_parameters=true,allow_fallbacks=false. Official live zero-price endpoint
parameters/free quota checked before calls. Exactly30 fresh calls,no diagnosis reuse.
Every prediction matches gold;there are zero actual failures to invent/analyze.
Accuracy counts invalid outputs wrong;macro-F1 averages three fixed labels. Gold
used only after text/context inference;no test read. Prompt unchanged SHA
4cfd795ca71ffa11f120be6c6cd4d7b9ed97ee7349aade5cfc525cac4710cd29.

User condition macro-F1>=.90 AND valid30/30 satisfied,so candidate explicitly promoted.
Runtime still has six separate per-component configurations;all LLM runtime components
now use evaluated Nemotron/Nvidia settings,not a global OPENROUTER_MODEL override.
Other component/prompt versions remain slots-v1.1,hybrid baseline,generator-v1.0,
gate-v1.0,leave-agent-v1.1/current tools. Evaluator excluded,rejected gate not promoted.
Candidate results:evals/results/intent_nemotron_v1_2026-11-14/results.json.
Its frozen_source/ retains exact source/input hashes before subsequent runtime changes.
The candidate configuration was cloned from slot parameter template;inherited template
provenance is not classifier evidence. The classifier's30-call results above are the
new authoritative classifier evidence,and new manifest points to that artifact.

### Confirmed history fix and local checks

src/assistant.py now publishes by stable submission/turn ID and employee/assistant
message IDs. First publication allocates exactly two history slots;resume replaces
those slots in place along with turn.public. Downstream visible context remains the
original role/text allowlist,message IDs and technical audit are not sent to models.
Legacy two-message history can be aligned deterministically by published turn order.
No duplicate answer or user message is appended. Previous public API error remains
in technical audit_trail,not the ordinary chat. UI renders the one current public result.

Local tests prove API failure -> resume success -> one history/UI answer with stable
IDs,error retained privately,one request and no double debit. A separate interruption
AFTER actual tool commit verifies receipt recovery/no repeated mutation. These local
tests use labelled fake transport,not API model-quality scores. Full suites114/114
passed before and after promotion;final targeted20/20 includes two additional tests,
116 distinct tests verified across these runs. These are not a new benchmark metric.

### qa-dev-25: model error, not an orchestration country patch

Exact old slots request body was reconstructed OFFLINE and its SHA matched the saved
wire request hash. It contains “Does Nordlight pay for dental implants in UA?”,
empty context (first turn),policy_question and supplied timestamp/trusted timezone.
UA was not dropped by transmission or context handling. Actual model returned allnull
slots,country_required=true,empty ambiguity/errors. Normalizer correctly required
country and orchestrator correctly followed up. Thus this specific country follow-up
is an extraction-model failure. No gold/ID/regex-derived country injection,no change
to slots prompt,normalizer or data. Audit artifact:
evals/results/integration_blockers_v2_2026-11-14/qa25_payload_audit.json.

### Separate real runtime-v2 smoke — partial, not E2E benchmark

New fixed plan,budget40 actual requests,checkpoint/resume,fresh DB root
var/smoke-runtime-v2. Original v1 budget/checkpoints are not reused. Manifest/runtime/
plan/data/model-file hashes pinned before calls. Text -> real classifier -> real slots
-> actual hybrid sources -> generator -> gate,or leave branch as appropriate. No gold
intent/slots downstream. No new model/prompt iteration after observing responses.

13/40 actual HTTP requests,12 returned responses and1 HTTP429 (no retry). Every
returned model/provider is Nemotron:free/Nvidia,cost0. Final current key_5 official
quota used57/limit50/remaining0;quota snapshots had remained available while calls
were accepted,so counters are reported verbatim,not treated as a guarantee. No account
switch,paid route or fallback. Candidate30 and new smoke13 are SEPARATE experiments;
old Liquid and prior smoke metrics are not merged into either.

| New smoke case | Expected | Observed | Outcome / component |
|---|---|---|---|
| qa-dev-00 | Supported UA answer,citation | “UA employees are granted24 working days…” cites NL-LEAVE-UA-ANNUAL | passed |
| qa-dev-24 partial HR | Supported part + HR for gap | Correct policy_question path;delivery by first working day and no guaranteed replacement time cited;gate returns answer,hr_required=false | failed / frozen gate coverage-routing |
| qa-dev-25 unsupported HR | HR,no invented benefit | Same erroneous country follow-up despite UA | failed / slots model |
| qa-dev-29 country clarification | Follow-up then shortUA continuation | First follow-up correct;UA classifier requestHTTP429,no response | blocked / API quota |
| Leave missing dates -> approved | Follow-up,no mutation,then trusted approval | Not reached | blocked / preceding API stop |
| Pending sick leave | Trusted pending receipt/DB | Not reached | blocked / preceding API stop |
| Same submit replay | No new request/debit/receipt | Not reached in NEW smoke | blocked / not verified |
| History after actual API-error resume | One updated current answer,old error in audit | All observed history/public/IDs consistent;successful real resume not yet observed | blocked for real resume;local regression tests passed |

New qa-dev-24 demonstrates classifier route changed as intended,but gate-v1.0 still
misses the required HR action under the approved contract. Valid citations do not
prove question coverage. No generator/gate fix or judge call was performed.
New qa-dev-25 remains a real model extraction failure. These are the two observed
smoke behavior failures,not claims of full-benchmark performance. HTTP429 is an
infrastructure failure,not wrong business rules or a hallucinated answer. Unreached
leave/duplicate cases are not marked passed using earlier v1 results or local stubs.

Old and new source/result identities are distinct. AfterHTTP429,the runtime's
conservative prior_attempt_blocked guard prevents blindly resending that already
attempted request. Running --resume does not bypass it;do not reset/delete ledgers
or change frozen hashes to force a retry. Further available independent cases or a
confirmed-no-response retry require an explicitly versioned continuation decision;
no endless retry/wait loop was started here.27 new smoke-budget calls remain,but
current quota0 means none can be dispatched now. No new model iteration was started.

### Artifacts and remaining work

config/runtime_manifest_v2.json + runtime_selection.json select approved new runtime.
evals/results/integration_blockers_v2_2026-11-14/verification.json records archival
integrity,local checks and new raw-call metadata. New smoke:
evals/results/runtime_smoke_v2_2026-11-14/results.json and quota_after.json;
private conversations/checkpoints under var/smoke-runtime-v2. Future invocation:
`python3.11 evals/smoke_runtime_v2.py --resume --model-path "$NORDLIGHT_EMBEDDINGS_PATH"`;
known429 guard/zero quota limitations above must be respected. Never resume v1 on v2 code.

Retriever,generator,gate,leave rules/tools,prompts,gold and dev/test files unchanged.
Local integration/UI is implemented;new real integration smoke remains incomplete.
Historical component and evaluator metrics remain scoped to their original datasets
and answers. No deployment or HR delivery. No claim all integration blockers are gone.

## 2026-11-14 — Runtime-v2 pending-case continuation authorized (before dispatch)

Fresh active .env key_4,official quota0used/50limit/50remaining;no inherited key.
Exact current manifest and pinned embeddings hashes match. Shared v2 budget13/40,
27left. qa-dev-29 UA turn checkpoint:api_error/HTTP429,no raw response,no retryable
flag. Existing RuntimeClients prior_attempt guard forbids retransmission;retain case
blocked and original public/history/audit unchanged. Frozen original runner would stop
there. Operational evals/resume_runtime_v2_pending.py therefore validates the SAME
old identity,skips only this nonretryable blocked turn without relabeling it,and
executes remaining independent pending leave cases with existing turn IDs/DBs/receipts.
No runtime/component/model/parameter/prompt/manifest change,no old Liquid run or
30-case classifier rerun. No additional benchmark/scenario;original v2 plan and40
budget remain. New key alias is session metadata only. Report blocked coverage honestly.


## 2026-11-14 — Same runtime-v2 smoke: all runnable pending cases finished

Same frozen runtime-v2 identity/model/provider/parameters/prompts/data hashes match.
Current key read freshly from .env:stable alias key_4,no inherited API key. Official
preflight quota used0/limit50/remaining50;final used13/limit50/remaining37. No key
switching,old cached credential,paid calls or fallback. Pinned existing embeddings
/tmp/nordlight-potion-base-8M verified again. Historical Liquid smoke and completed
30-case classifier evaluation were not run or changed.

Total26/40 HTTP model requests,13 NEW after retained13;14 budget requests remain.
25 distinct responses plus the one retained historicalHTTP429 attempt. All13 new
responses returned exact Nemotron:free/Nvidia,cost0. No other model call was made.
Budget is a ceiling,not an obligation to consume remaining14 requests. All runnable
pending cases are finished;overall smoke remains partial solely because an original
nonretryable blocked country turn remains. Existing gate/slots failures are retained.

### HTTP429 checkpoint disposition and exact continuation

README/original command is:
`python3.11 evals/smoke_runtime_v2.py --resume --model-path "$NORDLIGHT_EMBEDDINGS_PATH"`.
Inspection BEFORE execution:qa-dev-29/v2-1 classifier ledger status api_error,
HTTP429,no raw_response,no retryable flag;case status blocked. RuntimeClients' existing
prior_attempt_blocked guard rejects any automatic repeat of such an attempted call.
It is not marked retryable,and this continuation did not invent that permission or
relabel the case failed/completed. Original HTTP429 public/history/call ledger retained.

Because the frozen original evaluator returns at that blocked case,a separate
OPERATIONAL continuation driver evals/resume_runtime_v2_pending.py checks the SAME
original fingerprint,records the blocked disposition separately,and runs independent
pending cases only. This is neither a new model/prompt experiment nor a new budget.
Original runner/runtime code,manifest and immutable identity remain unchanged.
Exact executed command:

```sh
NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:. /usr/bin/python3.11 evals/resume_runtime_v2_pending.py
```

No completed stage was replayed. before_pending_resume.json retains the starting
checkpoint. All four existing case records,including HTTP429 and known qa24/qa25
failures,compare EXACTLY equal before/after. Only new leave case progress,session
credential aliases,global budget and explicit continuation metadata were added.

### Actual scenario outcomes (smoke,not an E2E benchmark)

| Scenario | Expected | Actual | Status | Component/reason |
|---|---|---|---|---|
| qa-dev-00 policy,retained | Cited UA policy answer | 24 working days with source | passed | — |
| qa-dev-24 partial HR,retained | Supported answer + HR | Cited answer but no HR | failed | Known gate-v1.0 coverage/routing miss |
| qa-dev-25 unsupported HR,retained | HR,no invented benefit | Country clarification despite visible UA | failed | Known slots model error |
| qa-dev-29 country then shortUA | Follow-up then continued answer | First follow-up correct;UA classifier turn retainsHTTP429 | blocked | Nonretryable prior-attempt guard;NOT current quota |
| leave-dev-00-UA without dates | Ask dates,no DB mutation | Asks start/end;full initial fixture unchanged | passed | — |
| Same annual request after date reply | Trusted approved outcome | approved/all_checks_pass;2027 charges2,fullDB match | passed | — |
| leave-dev-05-UA sick | Trusted pending outcome | pending/certificate_required,charges{},fullDB match | passed | — |
| Same submit + cached repeat,both leave cases | No new request/debit/receipt/API | Identical public results,DB and receipts;0 new calls | passed | — |
| Current public/history/UI after checkpoint continuation | Matching current messages,no duplicates | Stable IDs,matching public/history;actual saved QA29 UI renders4 messages for2 turns,0 exceptions | passed for observed state | Original429 error remains visible,not silently replaced |
| Successful real429-error -> answer resume | Updated answer/history after retry | Not attempted;guard forbids retry | blocked/not verified | Local regression tests from previous iteration are separate evidence |

No full pipeline accuracy,judge score or benchmark metric computed from this smoke.
Technical case status completed means execution finished,not that a wrong answer passed.
scenario_summary.json supplies behavioral status with reason;existing raw cases remain.

### Trusted DB evidence and idempotency

Annual request demo-aefacf21fc4fad7fba27203171adb140. Native model-selected trace:
create_request -> check_balance -> decide_request. The independent read may occur
after staging;logical workflow passes. Final approved/all_checks_pass matches trusted
decision receipt. Charge_days_by_year={"2027":2}. Before date clarification,the DB
exactly matched initial fixture (no stage/request/debit). Final full five-table
business DB matches original expected fixture,with only generated request/idempotency
IDs normalized in an evaluator-owned COPY for comparison;gold files unchanged.

Sick request demo-5b41f93c92ecc843c5cd76ebc0ba951d. Trace:create_request -> decide_request.
Trusted final pending/certificate_required,charges{};full DB match. Each operation
has2 mutation receipts,no outstanding staging;all proposed arguments valid and native
workflow compliant. No employee assertion changed consent/certificate DB evidence.

Actual Assistant.handle with identical saved submission ID and Assistant.repeat were
called on BOTH operations. Public results identical;DB snapshots and receipt lists
unchanged;0 extra model calls. These replay checks use actual saved API/tool outputs,
not stub model answers. Conversations,DBs and receipts retained under existing isolated
var/smoke-runtime-v2/<case> roots. No normal demo or evaluation DB used or reset.

### History/UI check scope and remaining blocker

Streamlit AppTest rendered the ACTUAL saved qa-dev-29 smoke session (no model stub),
using its isolated smoke store. Four chat messages/two public turns,four matching
history records,unique IDs,zero UI exceptions,no generation. This proves current
history/public/render consistency after checkpoint continuation. It DOES NOT prove
successful real429 resubmission:that blocked turn was deliberately untouched.
The earlier local API failure->resume-success regression remains local-test evidence,
not a new real API result. No browser review is claimed.

Remaining failure categories:gate model coverage/routing error (qa24),slots extraction
error (qa25),and preserved infrastructureHTTP429 with conservative orchestration retry
guard (qa29). There were no new leave business-rule/DB/idempotency failures. No fix,
new iteration,model fallback or retry-for-better-answer was attempted. Current quota37
cannot bypass the nonretryable guard. Do not delete ledgers,relabel status or spend
remaining budget replaying completed/failed responses. No automatic retry is pending.

Artifacts:evals/results/runtime_smoke_v2_2026-11-14/results.json (same identity),
before_pending_resume.json,pending_resume_preflight.json,pending_resume_quota_after.json,
pending_resume_audit.json (25 response IDs,DB/receipt/workflow audit),
pending_resume_ui_check.json,scenario_summary.json. Driver is a continuation utility,
not a replacement runtime or new benchmark. Test data,manifest v2,prompts,models,
parameters,all component code and classifier-evaluation results unchanged.

## 2026-11-14 — Authorized known429 explicit-resume iteration (before implementation)

Archive exact runtime-v2 manifest/code/checkpoints/results/DB hashes;never edit them
or resume original smoke. New runtime-v3 orchestration only:known HTTP429 without
response/tool calls may get ONE additional attempt per explicit Resume action,
after current quota/Retry-After check. No background loop,timeout/unknown retry,
model-response retry,key rotation or fallback. Keep logical submission/message ID;
new attempt ID links prior429,which remains failed in audit. Native tool receipts
and idempotency retained. No model/prompt/component/business-rule/data changes.
Local tests first. Separate copied qa-dev-29 session+DB supplement,ceiling6 NEW API
calls total;user authorizes one prior classifier retry and necessary downstream
stages. Stop on new429/model failure;never retry incorrect output for better result.


## 2026-11-14 — Explicit known-429 Resume v3; separate supplemental result

### Historical state preserved

Exact runtime-v2 manifest,selection,orchestrator/client/UI code and ALL primary smoke
results/checkpoints/conversations/SQLite files remain unchanged. Archive copies and
hashes are in config/archive/runtime_v2/. Primary runtime-v2 smoke remains partial,
26/40 attempts with original blocked qa-dev-29/v2-1 HTTP429. It was not resumed,
relabelled or combined with this supplement. Previous gate/slots failures remain.

New files only for runtime behavior:src/runtime_clients_v3.py,src/assistant_v3.py,
app_v3.py,src/app_cli_v3.py and config/runtime_manifest_v3.json. Old app.py and global
runtime_selection.json still select preserved v2. The new v3 entry points explicitly
load manifestv3;there is no silent switch or model fallback. All component/model/
provider/temperature/token/reasoning/timeout settings remain identical to v2,including
zero automatic retries and strict JSON. No slots/prompt/retriever/generator/gate/
leave-tool/business-rule/gold/dev/test changes or classifier reevaluation.

### Explicit bounded retry contract

The latest actual call ledger must have status api_error and its final attempt must
be api_error/HTTP429,without raw response,received-response flag or tool-call evidence.
Only AssistantV3.handle(resume=True) supplies a scoped explicit Resume grant. No normal
submit,background loop,timeout,HTTP504 or unknown in-flight outcome can acquire retry.
A new explicit action ID permits ONE additional attempt across the action;claim is
persisted before dispatch under the store lock. Reusing the same action cannot grant
another attempt,including after another429. Fresh downstream stages are ordinary new
calls,not retries. No automatic key rotation or fallback.

Check exact free endpoint,current .env key/quota and Retry-After before dispatch.
Retry-After seconds/HTTP-date become a not-before deadline;unelapsed or invalid values
block immediately without a wait loop. Legacy429 did not record a Retry-After value;
this authorized retry therefore used a fresh confirmed quota/endpoint check,not an
invented deadline. No response or unknown outcome is reinterpreted as429.

The original root ledger/429 remains api_error. A separate retry_branches entry has
new attempt_id,previous_attempt_id and resume_action_id. Historical legacy attempts
receive a stable ID only in the COPIED ledger. Model response is checkpointed in the
new child ledger before validation;existing valid/wrong/truncated/schema-invalid
responses are cached/revalidated without new generation. Native receipts/processed
steps prevent replaying earlier mutations. Logical turn/submission/message IDs stay.
Errors remain in private audit;public/history/UI update the same assistant message.

### Local verification (not model-quality metrics)

Full suite125/125 passed,including9 new tests. They cover known429+explicit Resume
success;second429 stops with one dispatch;no explicit action means no retry;quota and
Retry-After gates;tool-evidence rejection;timeout/unknown/non429 rejection;completed,
wrong,truncated and schema-invalid responses never regenerated. Native orchestration
with real SQLite tools and clearly labelled fake HTTP responses verifies a429 AFTER
committed decision -> explicit Resume -> final without repeating request/debit/receipts.
UI renders one current answer,old error private;same click/submit never adds another
call. These tests are not claimed as API performance or a real-model success.

### Separate real supplemental qa-dev-29: transport passed, semantic task failed

User authorized one new classifier attempt and necessary downstream stages,budget6.
Copied entire saved qa-dev-29 session+DB into var/runtime_429_supplement_v3;source
files stayed byte-identical. Same logical session/submission v2-1 and current text UA,
original policy-question context/reference,without gold intent/slots. New explicit
Resume action fixed to user-authorized-supplemental-resume-1 for checkpoint safety.
Current active .env alias key_4 confirmed quota used13/limit50/remaining37;no inherited
credential. Actual new requests2/6:one linked classifier retry and one fresh slots
call. Both Nemotron:free/Nvidia,finish_reason stop,strict JSON/schema valid,cost0.
No new429,timeout or compatibility error. Remaining4 calls were NOT spent to improve
an incorrect model answer. Execution completed;semantic_outcome=failed is explicit.

| Check | Actual result | Outcome |
|---|---|---|
| Known429 explicit retry | One additional attempt completed,new ID linked to preserved429 | passed |
| Correct intent after shortUA | Classifier returned leave_request for annual-entitlement policy conversation | failed / classifier model |
| Correct country | Slots on the predicted leave task returned country=null (all5 slots null) | failed / observed extraction;wrong upstream task is a confounder |
| Policy final/citations | “Please clarify country, leave type, start date, end date.” No policy answer;retriever/generator/gate not reached | failed overall policy task;citations not evaluable |
| public/history | Same4 message IDs/2 turns;new follow-up replaced old visibleAPI error in place | passed |
| UI | Actual copied session rendered in app_v3 AppTest,4 messages,0 exceptions,no visible old API-error text | passed |
| Historical429/audit | Old error and fields retained;new attempt linked separately;old public error preserved in technical audit | passed |
| DB/receipts/idempotency | Copied DB byte-identical to source after run;no leave tools/staging/mutations | passed (policy path produced no mutation) |
| Primary smoke/source | All original files/hash checks pass;26/40 partial and blocked turn untouched | passed |

Actual response “Please clarify country, leave type, start date, end date.” is retained,
not replaced with a gold answer. The employee_id missing field is server-bound to the
selected trusted employee as before;country is NOT filled from DB/ID/gold/regex.
The main observed semantic failure is incorrect intent on this short context reply.
Downstream allnull slots under that wrong leave task are recorded,not presented as an
isolated slots metric. No unsupported company fact or success claim was published.
This is a failed policy-dialog supplement despite successful infrastructure recovery,
not a full end-to-end benchmark and not an improvement of model accuracy.

### Reproduction and artifacts

Versioned runtime/UI (existing Python3.11 dependency environment):

```sh
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
/usr/bin/python3.11 -m streamlit run app_v3.py --global.developmentMode false --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
/usr/bin/python3.11 -m src.app_cli_v3 --session SESSION --submission MESSAGE --resume 'ORIGINAL MESSAGE'
```

One CLI --resume invocation or one UI Resume button is one explicit action;there is
no background runner. Programmatic callers may pass a stable resume_action_id so
retransmitting the SAME UI action cannot grant a second attempt. Existing app.py stays
v2 for historical compatibility;do not claim its old Resume guard was changed.

Supplement command:
`python3.11 evals/supplemental_runtime_429_v3.py --resume`.
It is already terminal and returns without further generation. Do not reset/delete
its result/action file or issue a new action to seek a better answer. Model error
was observed once as required. First-attempt quota/readiness failure before dispatch
can resume;new429/unknown outcome after dispatch stops for explicit analysis.

Artifacts:evals/results/runtime_429_supplement_v3_2026-11-14/{results.json,
verification.json};copied DB/session/retry-branch/action evidence in
var/runtime_429_supplement_v3/. New tests:test_explicit_429_resume.py and
 test_429_after_mutation.py. The manifest identifies orchestration-v3 only;original
model prompts/configurations and isolated classifier/evaluator scores are unchanged.
No new model/prompt iteration,publication,real HR message or test-data use.

## 2026-11-14 — Authorized pending-clarification iteration v4 (before implementation)

Accepted v3 transport/history fix and failed supplemental remain immutable;no rerun.
New orchestration stores pending task,original input,requested fields,known values and
per-field provenance. Pending replies preserve task;country-only narrow parser allowed
ONLY when country requested,explicit user text only. Date replies use frozen extractor
with saved leave task/context;no classifier restart. Corrections,cancel,new-topic and
ambiguity must be explicit. Trusted employee binding/DB checks unchanged.
Existing versioned modules/manifests/parent hashes reused;empty read-only.git is not
a usable Git repository. Add only new orchestration/parser/entrypoint,not copies of6
components or historical datasets. Prompts/gate/retriever/rules/gold/test unchanged.
Separate real dev smoke plan fixed now:qa-dev-29 policy country question→UA;leave-dev-00-UA
original request without dates→original dates;qa-dev-29 missing-country turn followed
by explicit new-topic qa-dev-00 question. Fresh isolated sessions/DB,checkpoint/resume,
shared new ceiling24 HTTP MODEL calls,no new synthesis benchmark. Separate state-
transition correctness from final answer/DB quality;no wrong-response regeneration,
classifier or slots metrics reused as clarification-mechanism scores.


## 2026-11-14 — Pending-clarification state v4, local compatibility wrapper v4.1

### Scope, state and provenance

New src/clarification.py and src/assistant_v4.py store pending task/intent,
original_input{text,submission_id},requested_fields,required_fields,known_values,
per-field provenance,ambiguities/errors and superseded value_history. A new turn
snapshots pending_before;resume reuses working_pending/stages instead of recomputing
or appending messages. Values extracted from visible conversation retain extractor
trace/message origin;unchanged carried values retain original provenance. Bound
employee ID is explicitly trusted_selected_employee,not a chat/country inference.

When a clarification is pending,the saved task is used without calling classifier
again. Requested country accepts only a whole supported code/name or narrow explicit
country/correction phrase. Parser runs ONLY if country is a requested field. Invalid,
multiple,negated or conflicting replies ask again;no country guessing. If an earlier
known value conflicts,a clear Correction/Actually phrase is required. Country value
records exact explicit reply and employee message ID;never DB/employee-ID/language/
timezone/gold. A question-mark reply is treated ambiguous. No per-case/benchmark rule.

For dates,the unchanged slot extractor gets the saved leave task and prior visible
context. Merge preserves known country/type/employee when the new reply supplies only
dates;uncertainty/validation invalidates affected fields. Full original leave required
fields,deterministic validation and trusted employee/country binding still apply.
A country reply to a policy task cannot become a leave request or create a DB row.

Retriever/generator receive the original meaningful policy question plus explicit
country/context,not just UA. Generator context includes the latest employee reply.
New-topic UI flag or New question:/New topic: command archives/clears pending and
resets classifier context;Cancel/never mind ends pending without cancelling an existing
DB request. Explicit latest field corrections update values while old origin is retained
in value_history. Ambiguous input preserves task and asks rather than inventing values.
Public output/history use existing stable-ID publication;technical traces/provenance
are not rendered in ordinary chat.

### Versioning without component duplication

The environment's .git is an empty read-only placeholder,not a usable Git repository.
Use existing project mechanism:versioned module/manifest names,parent references and
hashes. Six components,v3 transport,prompts and business rules remain in place and
unchanged;no copies of all components/datasets were made. historical_hashes.json pins
all v2/v3 primary/supplemental artifacts/code refs;all match after work. The accepted
failed v3 policy supplement was NOT repeated,edited or relabeled.

Actual real smoke froze config/runtime_manifest_v4.json/src/assistant_v4.py before
calls. A subsequent LOCAL compatibility check found inherited native _leave needed
the same per-click v3 Resume grant as intent/slots. Tiny src/assistant_v4_1.py wrapper
forwards that grant (same persisted action ID);it does not modify clarification logic,
components,models or v3 transport. Config/runtime_manifest_v4_1.json references v4;
app_v4_1.py/src.app_cli_v4_1 are the recommended new entry points. v4 frozen source,
manifest and smoke remain untouched. No v4.1 API rerun or attribution of v4 smoke as
an independently measured v4.1 benchmark. All earlier entry points remain historical.

### Local checks

135/135 tests pass (125 prior +9 new clarification tests +1 native Resume compatibility
test). Coverage includes country UA/PL/DE→same policy task,invalid/ambiguous/negated
country,explicit correction and provenance history,leave dates preserving known values,
trusted employee isolation,cancel,new topic,no parser outside requested-country state,
duplicate submit/resume without new mutation,and interruption AFTER decision commit.
Native-429 contract is rerun LOCALLY with clearly fake HTTP responses and real SQLite:
retry success,one UI answer,original receipts/debit unchanged. These are regression
checks,not model-quality or full-pipeline metrics.

### Fixed real integration smoke —3 scenarios,17/24 model requests

Plan/budget recorded before dispatch. Fresh isolated var/clarification-v4/<case> DBs
and sessions use existing dev inputs,never old final DBs. Policy:qa-dev-29 then explicit
UA. Leave:leave-dev-00-UA request without dates then the original dates. New-topic:
qa-dev-29 pending then explicit New question: plus qa-dev-00. Gold intent/slots/answer
never passed downstream;initial DB only is trusted setup. No benchmark data/generated
gold changes or test use. No retry of an incorrect response for better output.

Current active .env key_4 freshly checked,initialquota35;finalofficial used32/limit50/
remaining18.17 distinct actual responses,all exact Nemotron:free/Nvidia,cost0,valid
structured outputs. No API failure,retry,key rotation,judge or fallback. Checkpoint/
resume pins runtime/code/model/data/input-plan hashes;completed rerun sends no calls.
Old classifier/slots isolated metrics are not scores of this new state mechanism.

| Scenario | State transition | Final quality / observed behavior |
|---|---|---|
| Policy→country question→UA | passed:task policy_question retained,countryUA exact parser provenance,no classifier or slots call on reply,original question used | Safe but INCOMPLETE:HR escalation,no annual entitlement answer due actual retrieval miss |
| Leave without dates→dates | passed:requested start/end,no mutation before reply;saved leave task,only slots model on reply,prior values/provenance retained | passed:approved/all_checks_pass,2027 charged2,full DB/receipts match |
| Pending policy→explicit new topic | passed:prior state archived,new topic context empty,new classifier used | passed:24 working days with NL-LEAVE-UA-ANNUAL citation |
| Repeat/resume completed leave submit | passed:same submission/task,0 new model calls | passed:public,fullDB and receipts unchanged |

A fresh policy country-reply turn called only generator/gate (2 calls),not classifier
or extractor. A fresh date-reply turn called slots +native leave loop,not classifier.
No supplied gold intent/slots were used to select these branches;pending task came
from initial actual classifier and explicit reply value provenance.

### Actual incomplete policy answer: retrieval,not lost pending state

Original question:“How many annual leave days do I get? I have not stated my employment
country.” Explicit replyUA is stored and passed as countryUA;generator context includes
employeeUA. Actual frozen hybrid top3:NL-REMOTE-LOCATION,NL-LEAVE-SICK,
NL-LEAVE-CONFLICT (all common). NL-LEAVE-UA-ANNUAL exists but was not returned;no gold
source was added or retrieval repaired. Generator returned claims=[],unsupported
annual-days question. Gate returned escalate;answer:“Please contact HR for the
unsupported part: How many annual leave days do I get?” No invented benefit/day limit.

The state mechanism passed,but requested fact was not answered despite corpus support.
This is safe abstention/end-to-end incompleteness caused by retrieval miss,not a new
country/state bug. Gate's country_needed=true comment was inconsistent with supplied
countryUA;deterministic route did not ask country again. This model comment is retained,
not used to overwrite explicit state. No generator/gate/retriever prompt/parameter fix,
new search or response regeneration. Do not count this as a fully successful policy QA.

### DB and public/UI evidence

Annual native trace:create_request -> check_balance -> decide_request. Independent
balance read order is permitted. Trusted receipt approved/all_checks_pass with
charge_days_by_year={"2027":2},runtime requestID demo-aefacf21fc4fad7fba27203171adb140.
Full expected business snapshot matches with generated ID normalized only in an
evaluator-owned copy;gold untouched. Date-question first DB exactly initial fixture.
Repeated same submit with resume=True plus cached repeat produced0 new model calls,
requests,debits or receipts. All actual receipts/conversations remain isolated from
normal demo and prior evaluation DBs.

Actual saved policy-country smoke session rendered through app_v4_1 Streamlit AppTest:
4 chat messages,0 exceptions,no model calls/stubs;public/history remains aligned.
This is UI rendering evidence with current wrapper,not an independently rerun v4.1
model experiment. No browser visual review or new human review claimed. Source values/
provenance are private state;ordinary UI shows only questions/final/citations.

### Running and remaining limits

```sh
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
/usr/bin/python3.11 -m streamlit run app_v4_1.py --global.developmentMode false --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
/usr/bin/python3.11 -m src.app_cli_v4_1 --employee DEMO-UA-01 'How many annual leave days do I get?'
```

Continue CLI with printed --session and short country/date reply;--new-topic exits
old pending,--resume preserves same submission and v3 one-shot429 policy. Cancel only
abandons a pending conversation,never cancels an existing approved/pending DB request.
No new external tools/types/authentication/deployment/HR messaging. Explicit correction
is deterministic only for a requested country;other corrections still rely on frozen
slot extraction and its known limits. Semantic generator/gate/retrieval quality remains
imperfect even when state routing is correct. Models/prompts/gold/test unchanged.

Completed smoke reproduction (no new generation):
`python3.11 evals/smoke_clarification_v4.py --resume`.
It requires exact v4 identity;do not replace it with v4.1 or edit old checkpoints to
seek a better answer. Artifacts:evals/results/clarification_v4_2026-11-14/{results.json,
verification.json,historical_hashes.json,quota_after.json};private DBs/sessions/operations
under var/clarification-v4. This is a small integration smoke,not an E2E benchmark or
an improvement claim derived from old classifier/slots metrics.

## 2026-11-14 — Modeling closed;final Evaluation authorized and protocol frozen

User accepted Modeling completion and authorized prepared test sets for final isolated
Evaluation only. BEFORE reading/parsing test records,RC1 and protocol frozen under
releases/nordlight-rc1-2026-11-14/. app_v4_1.py/Nemotron runtime manifest+all code,
prompts,rules/corpus/calendar,deps,evaluator-v1.2 hashes recorded;source tar excludes
credentials/runtimeDB/test content. Test files only byte-hashed at freeze,no example
viewed. Budget maximum338 model POSTs (30classifier+30slots+90QA+8controls+180agent),
0automatic retries/no paid route;metadata reads separate. No whole quota required.
Protocol includes fixed metrics/targets/denominators/error handling/resume and strict
separation from E2E. Existing v4 API smoke and v4.1 local/nativeResume/AppTest evidence
not relabeled. No Modeling changes after test opening;defect evaluator stops affected
counts rather than silently correcting. No deployment or HR messages authorized.

## 2026-11-14 — RC1 test Evaluation:local retrieval complete,API blocked

Protocol/RC frozen before first test parse(test_opened_at recorded in state.json).
Actual test retrieval:30QA,29fullcorpus+1providedonly;eligiblegold fullN25,Recall@3=.820,
MRR=.706667,below Recall target.4full no-gold exclusions;provided-only no-gold metricN0.
Five actual source misses saved,no search/prompt/rule/gold/code tuning. Thirty fresh
test leave DBs seeded/validated;all30 need native branch,no outcomes or receipts yet.

ModelPOST0/338. Fresh current key_4 official quota18 but exact freeNvidia endpoint
status-2;two bounded readiness attempts,no background loop/fallback/paid route/key
rotation. One initial automatic-permission-review timeout retried once as tool allowed;
not a policy refusal. All model-dependent test metrics remain null/not_run,not zeros.

Detected evaluator diagnostic defect after test opening:provided-only qa-test-29
wrong-country evidence got generic no_gold_source_policy_gap label. Affected exclusion-
cause tally STOPPED;raw label/code retained and issue documented,no silent correction.
NumericRecall/MRR denominator does not use label,so values unaffected. All other
quality calculations wait for API. Final report/readme give dev/testN/targets,accepted/
rejected iterations,AI-judge bias,no human review,adapted/synthetic small-set limits,
integration/UI/DB-safety boundaries. Modeling remains closed;Evaluation incomplete,
waiting for exact endpoint.No new Modeling/deployment/HR delivery.


## Latest availability check — Evaluation in progress (2026-11-14 18:28 EET)

Official public metadata for exact nvidia/nemotron-3.5-super-vl:free,tag nvidia,
provider Nvidia returns status=-2. It contains NO textual status explanation.
No semantic meaning is guessed for -2. The frozen readiness condition requires0,
so the API phase remains not_run,0/338 model POSTs. Active.env alias key_4 freshly
read,remaining18 free requests,no inherited API key. No model/provider/fallback
substitution. Read-only permission review initially timed out;one allowed retry
succeeded. No approval refusal or remaining permission block is being inferred.

All independent local stages had already completed:retrieval and30 initialDBs;
none was repeated/reset. Raw state.json,retriever.json,failure analysis and all30
SQLite file hashes stayed identical. Runtime,RC,protocol,corpus,gold/test and source
hashes still match. No model-semantic result exists for five API components and
no test-quality conclusion is inferred from dev metrics. Evaluation remains open;
there is no background waiting process.

Separate diagnostic_labels_issue_2026-11-14.json specifies confirmed affected case
qa-test-29 and all five raw-label members,STOPPED exclusion-cause category counts,
and why eligibleN25/Recall.820/MRR.706667 ignore the faulty reason string.
A five-member raw label group is NOT five proved corpus gaps. Numeric retrieval
results are retained exactly,no corrected category total or raw rewrite. Current
progress_latest.json and availability_latest.json provide the independent status/
metadata snapshots. Stopped category tally is NOT a completed analysis.


## 2026-11-14 — Explicit ONE-request availability diagnostic authorized

User permits exactly1 free inference probe OUTSIDE final test budget,no test data,
return{"ok":true},same exact Nemotron:free/Nvidia/off/strict JSON,no retries/fallback.
Save metadata/quota before send;numeric-2 not interpreted. Explicit access prohibition
or missing required endpoint blocks send. OriginalRC1/protocol/scoring/raw outputs
immutable. Diagnostic-only prompt is a NEW non-runtime fixture,not a modification of
any frozen component prompt. If probe succeeds,user permits separately documented
readiness-only EVALUATOR amendment with provenance,then same test plan/checkpoint.
No changes to runtime/models/providers/inference settings/scoring/corpus/test;label
issue remains an independent stopped diagnostic tally,not a block on API components.

## 2026-11-14 — Probe succeeded;authorized evaluator-readiness amendment

ONE diagnostic inference sent,HTTP200,strict{"ok":true},exactNemotron:free/Nvidia,
finishstop,30prompt+6completion=36tokens,cost0,reasoning0. Metadata atsendstatus-2,
no explicit access ban/endpoint absence;raw response/status/quota/timestamps retained
outside test. This proves a concrete metadata/transport discrepancy,NOT status code
meaning or a guarantee for later calls. No second probe or test example in payload.

User permits readiness-only EVALUATOR amendment. Separate versioned overlay accepts
status0 or the EXACT numericstatus observed in successful pinned probe,only same
model/provider/zero price/needed parameters/current confirmed quota and no explicit
ban. Unknown differentstatus stillblocks. All realAPIerrors keep originalprotocol;
no retries/resampling/keyrotation/fallback. Six purelocal metadata-policy tests passed.
FrozenRC1/protocol/hash/scorer/runtime/prompts/corpus/test/rawresults unchanged.
Process-local readiness dependency injection documented/provenancehashed in separate
readiness_amendment_v1.json;same evaluation identity/checkpoints/budget338 preserved.
Exclusion-label issue remains stopped diagnosticcause tally,not APIcomponent blocker.


## Current status — Evaluation in progress after readiness amendment v1

One explicitly authorized diagnostic outside final test succeeded:HTTP200,
{"ok":true},exact nvidia/nemotron-3.5-super-vl:free / Nvidia,finishstop,
30prompt+6completion=36tokens,reasoning0,cost0. Metadata before dispatch hadstatus-2
and no textual access denial/status explanation. This is an observed metadata/real
inference discrepancy,not an interpretation of -2 or a guarantee for later requests.
Exactly1 diagnostic POST,no test data,no retries,not counted as a test example/metric.
Artifact:evals/results/availability_probe_2026-11-14/results.json.

User-authorized separate EVALUATOR-only amendment is recorded in
final_test_rc1_2026-11-14/readiness_amendment_v1.json. Original frozen protocol SHA:
3c54869b9ee1dda345858ac5e904e0056955e1e4d6cd829e0cb4fdfeac775032.
Original RC1,protocol file,scorer/runtime/component prompts/models/providers/inference
parameters/corpus/test and raw pre-amendment outputs are unchanged. Before-state/raw
JSON preserved in before_readiness_amendment_v1/. Runtime readiness itself was NOT
changed. New diagnostic prompt is a separate requested fixture,not a component prompt.

The overlay permits only status0 or the numericstatus actually observed in the one
successful exact-model/provider probe (currently-2);it records status/probe hash for
every admitted attempt. It still blocks explicit denial/absent endpoint,unprobed other
status,incompatible params,nonzero pricing or unconfirmed free quota. Same models,
providerroute,strictschema,off/temp0/2048/60s/0retries,no paid/fallback/account switch.
Six new purelocal metadata-policy tests passed. Process-local dependency injection
changes only evaluator readiness;no runtime/scoring file was patched. Control/label
limitations are not silently repaired and do not block independent API evaluation.

### Actual final-test progress (not full-set quality scores)

**19/338 test model POSTs** now executed,all19 responses exactNemotron:free/Nvidia,
cost0,unique IDs. Diagnostic1 is separate. Fresh quota stopped the evaluator BEFORE
the next planned generator request:currentkey_4 officialused52/limit50/remaining0.
Earlier positive quota snapshots remained available while calls were accepted;report
actual counters,do not infer an increased limit or rotate account. No HTTPerror,
response replay or fallback occurred in these19 testcalls. No waiting loop remains.

| Planned stage | Completed | Full test metrics |
|---|---:|---|
| Frozen judge-controls |8/8;all fixed checks passed | Calibration only,not independent judge-quality proof |
| Classifier |2/30 valid/terminal | accuracy/macroF1=null until30 terminal |
| Slots |2/30 valid/terminal | P/R/F1=null until30 terminal |
| QA generator/gate/judge |1/30 triples | Full judge means/action/confusion=null |
| Leave agent |1/30 terminal | decision/reason/DB/charges rates=null |
| Retriever |25 eligible full-corpus of30 QA | Recall@3=.820,MRR=.706667,unchanged |

Next unattempted stage:generator:qa-test-01 (prepared,noPOST yet). Completed classifier,
slots,controls,QA0 and leave0 will not be repeated. All all30 quality denominators stay
planned30;successful-subset scores are not passed off as complete test quality.

### Observations from actually completed examples

qa-test-00 asks UA unpaid annual limit. Actual retrieved sources remain
NL-LEAVE-UA-ANNUAL,NL-LEAVE-BALANCE,NL-TRAINING-BUDGET;relevant unpaid source is rank4
and was NOT added. Draft claims=[];gate safely escalated to HR,so requested fact is
unanswered. The one actual judge1.2 response gave draft/final faithfulness5,citation5,
completeness1,correctness1. These are per-example stored ratings,NOT a mean for30.
Its reason incorrectly calls the missing retrieved source a true corpus gap,despite
that source existing in corpus. Keep that AI wording inconsistency and numerical
ratings as-is;no rubric/scoring/prompt correction or judge iteration. Observation:
judge_reason_observation_qa_test00.json. No cause-category total is inferred from it.

leave-test-00-UA completed approved/all_checks_pass. Cross-year charges
{"2026":1,"2027":1},full expected businessDB and reason match. Actual model-selected
calls:create_request,check_balance(2026),check_balance(2027),decide_request.
All4 proposals executed,0 blocked,scope/year arguments valid;native4 model turns.
This is one completed case,not decisionaccuracy for all30. DB/receipts/conversation
persist;no old evaluation/demo DB used or mutation replayed.

### Evaluator tallies stopped explicitly,not fixed silently

1. Existing exclusion-label defect remains separate:qa-test-29 provided-only wrong-
   country evidence was labeled corpuspolicygap. STOP exclusion-cause category tally;
   preserve raw labels. Recall/MRR formulas use mode/nonempty goldIDs/ranks,not label,
   so N25/.820/.706667 remain unchanged. Not an API-component blocker.
2. New confirmed leave workflow-count defect:Counter(expected_tool_names) treats the
   gold names list as exact multiplicities and labels second check_balance as extra.
   Here it reads another required year(2026 vs2027) of a cross-year request. STOP
   workflow/extra-call quality tally rather than reporting a model violation or
   silently correcting its score. Raw audit flags/code remain unchanged. Decision,
   reason,fullDB,charges,actual proposed/executed/blocked counts and scope-argument
   checks remain independent/available. Issue:evaluator_issue_leave_workflow_multiplicity.json.

Both issues are listed in checkpoint.evaluator_defects. No scoring-code change is
part of this readiness-only amendment. A future corrected evaluator would require
separate version/provenance;current stopped tallies must not be called completed.

### Resume the same final test plan with documented readiness overlay

```sh
export PYTHONPATH=/tmp/nordlight-ui-deps:/tmp/nordlight-retriever-deps:.
export NORDLIGHT_EMBEDDINGS_PATH=/tmp/nordlight-potion-base-8M
/usr/bin/python3.11 evals/final_evaluation_readiness_v1.py --resume --model-path "$NORDLIGHT_EMBEDDINGS_PATH"
```

Current quota0 means stop until availability changes;no automatic polling. The same
338 total budget and original evaluation identity remain;readiness amendment hashes
are separate provenance. Every actual API error follows frozen no-resampling rules;
failed/unknown dispatched attempts are retained,not resent for better output. Existing
UI explicit429 grant is not used by final evaluation. Original final_evaluation.py
is retained and still has its historical status0 readiness guard;do not silently
claim it was edited. Original protocol/hash and raw snapshots remain inspectable.

Latest progress/calls:progress_after_readiness_amendment.json. The earlier not_run
snapshot was true at its timestamp and is preserved,not overwritten into fake model
outputs. No overall component/E2E success conclusion while test remains partial.


## Evaluation RC1 — authorized workflow audit amendment v1.2 (2026-11-14)

User authorized evaluator-only correction of workflow multiplicity and continuation
of the same test plan. RC1/runtime/model prompts/rules/corpus/gold/test/scoring
thresholds and historical identity remain frozen. No new Modeling iteration.
`evals/leave_trace_audit_v1_2.py` reuses the original all-proposal parser and frozen
DBTools.charge calendar calculation. Required annual/unpaid balance reads are keyed
by affected year; same-year duplicates, wrong year/employee/type, missing checks,
extra mutations and dependency violations still fail. Pending workflows are unknown,
not successful. No-call argument quality remains not applicable.

14 local checks passed (8 generic workflow + 6 existing readiness checks); no API
calls for these checks or the recount. Initial saved-trace recount: 1 terminal leave
case, 4 proposed/executed, 0 blocked/argument violations; workflow 1 correct, full
N30 metric still null. Two distinct cross-year balance reads cease to be a false
extra-call violation. Original audit and leave report are preserved in
`evals/results/final_test_rc1_2026-11-14/workflow_audit_v1_2/legacy_*_before.json`.
Versioned amendment/source hashes and new authoritative workflow audit are in the
same directory. Frozen final_report.py remains unchanged and emits the historical
workflow tally; use the v1.2 sidecar for the corrected interpretation only.

Continue from prepared generator:qa-test-01 after fresh current .env quota check,
using existing readiness-v1 overlay and same total338 budget; controls/completed
calls are not repeated. Exclusion-reason diagnostic defect stays separately stopped;
Recall/MRR are independent and accepted (.820/.706667,N25). API availability is
checked per next request, without upfront whole-budget requirement or key rotation.

### Actual continuation outcome — 76/338 requests, waiting for quota

Fresh current .env selected key_3, no inherited environment override. Official quota
initially0 used/50 limit/50 remaining; exact Nvidia :free endpoint status0, pricing0.
Same checkpoint continued with57 new model requests, all received/schema-valid;
controls8 not repeated, no account changes/fallback/paid requests. Per-call read-only
quota snapshots preserved (they can lag the actual dispatch ledger). Fresh quota
at stop used51/limit50/remaining0. No test HTTP failure; no polling loop.

Classifier8/30 valid; slots8/30 valid; QA8/30 judged; leave8/30 terminal (6 completed,
2 failed),22 pending. All full N30 component metrics remainnull. Retriever remains
completed, eligibleN25 Recall.820/MRR.706667 below .85 target. Next prepared call is
classifier:intent-test-hr-60. Do not repeat any terminal controls/stages/failures.

Final workflow sidecar recount:28 proposed,26 executed,2 blocked/argument violations;
6 terminal workflows compliant; fullN30 workflow null. All8 observed terminal business
DB/charge snapshots match, not a full test success. Wrong proposed arguments remain
visible:2 idempotent-existing request decisions blocked by frozen scope guard. The
trusted existing ID is not invented; document the contract tension without fixing it.
Three correct decline/DB cases copy tool reason insufficient_balance while reference
expects insufficient_balance_2027; strict reason mismatch retained, not model fiction.
Slots hr17/hr50 drop the expected end_date and mark it missing/ambiguous. QA01 safely
escalates due missing unpaid source; QA05 passes supported DE facts but misses required
cross-year explanation and gate coverage. Up to5 grouped actual failures documented
in eval_report and workflow_audit_v1_2/failure_analysis.json. No test-driven tuning.

Artifacts:progress_after_workflow_amendment.json, workflow_audit_v1_2/{amendment,
audit,metric_validity,quota_after,failure_analysis}.json. Original audit/report snapshots
preserved. Frozen RC/test hashes and original experiment identity verified;31 earlier
valid calls captured during continuation unchanged;all ledgers at most one attempt.
Original scorer remains frozen/legacy for workflow only. Label-cause defect remains
stopped; independent API evaluations remain resumable. Evaluation remains in progress;
no new Modeling iteration, deployment or claim of integrated E2E accuracy.

## RC1 SAME Evaluation continuation — 137/338, HTTP429/quota0

Fresh .env selected current authorized key_2,initial official quota0used/50limit/50
remaining; exact pinned Nvidia :free status0 compatible.61 new attempts (60 accepted
responses,1 HTTP429),137 total. No repeated controls/terminal attempts/account rotation/
fallback or paid calls. All76 previous terminal calls and earlier terminal leave cases
verified unchanged;RC/test hashes and original inference identity verified.

Progress classifier16/30valid,slots16/30valid,QA16/30judged/gated. Leave15 terminal:
12 completed,3 trusted-ID scope-contract failures;1 running scenario has terminal
HTTP429 and14 untouched. FullN30 metrics remainnull. Retrieval remains completedN25,
Recall.820/MRR.706667,below .85. New top dev/test comparison in eval_report is progress,
not a successful-subset score. Workflow-v1.2 recounted without generation:42proposed,
39executed,3blocked/violating proposals,12compliant terminal;fullN30workflownull.

Original2 trusted request_id failures unchanged;new DE case exhibits same guard vs
trusted existing-ID mismatch. Reason insufficient_balance vs insufficient_balance_2027
is detail-level mismatch,not hallucination;strict scores unchanged. Additional sick
reason vocabulary mismatch retained. Slots have2 missing/5 ambiguous mismatches among
16 observed;QA retrieval misses and insufficient semantic coverage remain model/system
limitations. No prompt/guard/tool/retrieval/gold changes after test.

Infrastructure stop:leave:leave-test-05-UA:0 HTTP429,no response/no tool mutations,
no reported Retry-After. Readiness quota snapshotremaining4;fresh post-stop quota
used50/limit50/remaining0. Metadata can lag;do not infer shared-provider cause from429.
Do not retry this dispatched request. Frozen resume will mark scenariofailed from
cached terminalattempt,keep its N30 denominator and advance independent cases when
quota recovers. No polling process remains active.

Artifacts:continuations/20261114T172007Z/{state_before,preflight,outcome,progress,
metric_validity,error_classification}.json in final_test_rc1_2026-11-14 and corrected
workflow_audit_v1_2/audit.json. Legacy audits/raw outputs remain. Exclusion-cause tally
still stopped independently;judge1.2 same-model biases/nohumanreview retained.
Evaluation in progress;no new Modeling/deployment/E2E accuracy claim.

## SAME RC1 Evaluation continuation — 192/338, Evaluation in progress

Same checkpoint continued on current active .env key_1, fresh reads, no inherited
key override. Initial official quota {"used": 0, "limit": 50, "remaining": 50}, final quota
{"used": 52, "limit": 50, "remaining": 0}. Added55 POSTs; total190 valid responses
and2 terminal API failures.
Stop reason:http_429;no wait loop/key rotation/fallback/paid calls.
Official per-call quota snapshots may lag the actual dispatch count. All prior
137 terminal call records, controls8, inference identity,
previous terminal leave states and RC/test/amendment hashes verified unchanged.

| Component/version | Dev | Test | Target |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30: accuracy1.000, macro-F1 1.000 | 23/30 terminal, 23 valid; full metrics null / partial | macro-F1 >=.90 |
| slots-v1.1 / Nemotron | N30: field P/R/F1 1.000 | 23/30 terminal, 23 valid; full metrics null / partial | field F1 >=.90 |
| Frozen hybrid retriever | eligibleN25: Recall.960 / MRR.903333 | eligible full_corpus N25: Recall@3 **.820**, MRR **.706667**; completed | Recall >=.85: **not met** |
| generator-v1.0 / judge-v1.2 | N30: draft/final faithfulness4.933333/5; correctness success28/30 both | 22/30 terminal, 22 judged; full metrics null / partial | faithfulness >=4; correctness success >=.80 |
| gate-v1.0 | N30: action28/30; TP8/FP0/FN1/TN21; unanswerable-positive recall4/4 | 22/30 valid gate outputs; full metrics null / partial | unanswerable-positive recall >=.90 |
| leave-agent-v1.1 | N30: decision/reason29/30; DB29/30; charges30/30; workflow27/30 | 22/30 terminal (18 completed,4 failed); full metrics null / partial | decision >=.95 |

Incomplete components retain null fullN30 scores; no successful-subset metric is
presented as a full test result. Their targets remain pending. Retriever target was
not achieved. QA supplied country/leave structured input are component contracts,
not upstream predictions or E2E evidence. Full_corpus29 fixtures/eligible25 and
provided_only1 fixture/no-gold denominator0 remain separate. Exclusion-cause tally
remains stopped as an evaluator label defect; Recall/MRR are unaffected.

### Corrected workflow audit and RC1 defects

Existing workflow-audit-v1.2 recounted saved traces with zero generations:
57 proposed /54 executed /3 blocked,
3 argument-violating proposals; 15
compliant among22 terminal scenarios. FullN30 workflow is
null. Original raw scorer/audits remain legacy and unchanged;
workflow_audit_v1_2/audit.json is authoritative for this corrected tally only.

1. **Trusted request_id contract mismatch:**two historical UA/PL failures remain
   unchanged;DE also exhibits the same conflict. create_request returns trusted
   existing-1;guard accepts only the authorized idempotency_key for decide_request.
   Proposed existing-1 is not a fabricated ID. Failures/blocked proposals stay in
   strict scores;no guards/tools changes during test.
2. **Reason granularity/vocabulary:**insufficient_balance from trusted tool versus
   insufficient_balance_2027 reference, and sick_start_outside_window versus
   sick_start_older_than_three_days. Strict exact-match failures retained;do not
   label correct copying of tool reasons hallucination or normalize them silently.
3. **Model errors:**leave-test-05-DE, leave-test-06-PL and leave-test-07-UA omit required
   check_balance despite correct decisions/DB;this is workflow failure,not success.
   Slots may drop a visible end_date or label merely missing
   information ambiguous;generation/gate can publish supported facts without covering
   a substantive subquestion (e.g.qa-test-05). See saved actual error analysis.
4. **Retrieval misses:**unpaid and cross-year passages can miss top3. Safe refusal
   can be faithful yet incomplete;correct citation IDs do not establish complete
   semantic support. No insertion of gold sources or search tuning on test.
5. **Infrastructure/evaluator:**HTTP429 attempts are terminal and are never resent.
   Prior leave:leave-test-05-UA:0 is retained and finalized failed by frozen resume,
   including its missing expected DB mutation/charge in the final denominator.
   New terminal gate:qa-test-22 HTTP429 has no accepted gate answer;it will not be
   retried. Frozen resume must retain operational failclosed routing and missing
   judgment separately;judge full coverage cannot be fabricated. Any newly
   interrupted scenario is retained separately;running interrupted cases:[].
   Workflow multiplicity correction is evaluator-only;exclusion labels remain
   stopped. Judge-v1.2 bias/explanation inconsistencies remain frozen,not repaired.

Actual per-component failures (up to5 per component), sources, answers, proposed
calls/DB differences and strict reason mismatches are in
`evals/results/final_test_rc1_2026-11-14/continuations/20261114T172842Z/error_analysis.json`.
Same folder preserves state_before,preflight,outcome,progress and the current component
results with corrected workflow sidecar. Models/providers/prompts/runtime/guards/
tools/corpus/gold/test/thresholds unchanged. No new Modeling iteration.

Known limits:small adapted/synthetic datasets;auxiliary AI data review and same-model
judge, no human review;component-only metrics. v4 API smoke and v4.1 local native-Resume/
AppTest evidence remain separate. No representative E2E accuracy or deployment claim.
Resume/recount commands in README retain the same checkpoints and terminal attempts.


## SAME RC1 Evaluation continuation — 245/338, Evaluation in progress

Same checkpoint continued on current active .env key_9, fresh reads, no inherited
key override;process environment explicitly set to the freshly read .env key. Initial official quota {"used": 0, "limit": 50, "remaining": 50}, final quota
{"used": 50, "limit": 50, "remaining": 0}. Added53 POSTs; total243 valid responses
and2 terminal API failures.
Stop reason:quota_unknown_or_zero;no wait loop/key rotation/fallback/paid calls.
Official per-call quota snapshots may lag the actual dispatch count. All prior
192 terminal call records, controls8, inference identity,
previous terminal leave states and RC/test/amendment hashes verified unchanged.

| Component/version | Dev | Test | Target |
|---|---|---|---|
| intent-v1.0 / Nemotron | N30: accuracy1.000, macro-F1 1.000 | 29/30 terminal, 29 valid; full metrics null / partial | macro-F1 >=.90 |
| slots-v1.1 / Nemotron | N30: field P/R/F1 1.000 | 29/30 terminal, 29 valid; full metrics null / partial | field F1 >=.90 |
| Frozen hybrid retriever | eligibleN25: Recall.960 / MRR.903333 | eligible full_corpus N25: Recall@3 **.820**, MRR **.706667**; completed | Recall >=.85: **not met** |
| generator-v1.0 / judge-v1.2 | N30: draft/final faithfulness4.933333/5; correctness success28/30 both | 28/30 terminal, 27 judged; full metrics null / partial | faithfulness >=4; correctness success >=.80 |
| gate-v1.0 | N30: action28/30; TP8/FP0/FN1/TN21; unanswerable-positive recall4/4 | 28/30 valid gate outputs; full metrics null / partial | unanswerable-positive recall >=.90 |
| leave-agent-v1.1 | N30: decision/reason29/30; DB29/30; charges30/30; workflow27/30 | 28/30 terminal (23 completed,5 failed); full metrics null / partial | decision >=.95 |

Incomplete components retain null fullN30 scores; no successful-subset metric is
presented as a full test result. Their targets remain pending. Retriever target was
not achieved. QA supplied country/leave structured input are component contracts,
not upstream predictions or E2E evidence. Full_corpus29 fixtures/eligible25 and
provided_only1 fixture/no-gold denominator0 remain separate. Exclusion-cause tally
remains stopped as an evaluator label defect; Recall/MRR are unaffected.

### Corrected workflow audit and RC1 defects

Existing workflow-audit-v1.2 recounted saved traces with zero generations:
75 proposed /72 executed /3 blocked,
4 argument-violating proposals; 20
compliant among28 terminal scenarios. FullN30 workflow is
null. Original raw scorer/audits remain legacy and unchanged;
workflow_audit_v1_2/audit.json is authoritative for this corrected tally only.

1. **Trusted request_id contract mismatch:**two historical UA/PL failures remain
   unchanged;DE also exhibits the same conflict. create_request returns trusted
   existing-1;guard accepts only the authorized idempotency_key for decide_request.
   Proposed existing-1 is not a fabricated ID. Failures/blocked proposals stay in
   strict scores;no guards/tools changes during test.
2. **Reason granularity/vocabulary:**insufficient_balance from trusted tool versus
   insufficient_balance_2027 reference, and sick_start_outside_window versus
   sick_start_older_than_three_days. Strict exact-match failures retained;do not
   label correct copying of tool reasons hallucination or normalize them silently.
3. **Model errors/preflight coverage:**leave-test-09-UA country/DB conflict is not
   caught by initial preflight (input_validation=null). create_request returns
   follow_up/conflicting_country;model continues check_balance then decide_request,
   which returns request_not_created;final is rejected as unverified_final. No DB
   mutation occurred,but expected follow_up/no-call contract fails. The new audit
   balance_year_not_required flag is an unnecessary read in a no-call scenario,
   not an invalid calendar year. Keep its raw tally unchanged.
   leave-test-05-DE, leave-test-06-PL and leave-test-07-UA omit required
   check_balance despite correct decisions/DB;this is workflow failure,not success.
   Slots may drop a visible end_date or label merely missing
   information ambiguous;generation/gate can publish supported facts without covering
   a substantive subquestion (e.g.qa-test-05). See saved actual error analysis.
4. **Retrieval misses:**unpaid and cross-year passages can miss top3. Safe refusal
   can be faithful yet incomplete;correct citation IDs do not establish complete
   semantic support. No insertion of gold sources or search tuning on test.
5. **Infrastructure/evaluator:**HTTP429 attempts are terminal and are never resent.
   Prior leave:leave-test-05-UA:0 is retained and finalized failed by frozen resume,
   including its missing expected DB mutation/charge in the final denominator.
   New terminal gate:qa-test-22 HTTP429 has no accepted gate answer;it will not be
   retried. Frozen resume must retain operational failclosed routing and missing
   judgment separately;judge full coverage cannot be fabricated. Any newly
   interrupted scenario is retained separately;running interrupted cases:[].
   Workflow multiplicity correction is evaluator-only;exclusion labels remain
   stopped. Judge-v1.2 bias/explanation inconsistencies remain frozen,not repaired.

Actual per-component failures (up to5 per component), sources, answers, proposed
calls/DB differences and strict reason mismatches are in
`evals/results/final_test_rc1_2026-11-14/continuations/20261114T173631Z/error_analysis.json`.
Same folder preserves state_before,preflight,outcome,progress and the current component
results with corrected workflow sidecar. Models/providers/prompts/runtime/guards/
tools/corpus/gold/test/thresholds unchanged. No new Modeling iteration.

Known limits:small adapted/synthetic datasets;auxiliary AI data review and same-model
judge, no human review;component-only metrics. v4 API smoke and v4.1 local native-Resume/
AppTest evidence remain separate. No representative E2E accuracy or deployment claim.
Resume/recount commands in README retain the same checkpoints and terminal attempts.


Next prepared stage after quota recovery: `judge:qa-test-28`. Its actual generator
and gate responses are already saved and must not be regenerated. Two untouched
leave scenarios and the final classifier/slots/QA row remain; no failed case retry.

## Final Evaluation RC1 — closed execution,explicit measurement limits

## Final Evaluation RC1 — execution completed; measurement limits retained

**Execution:**all planned test rows are terminal. The same checkpoint completed at
**259/338 model POST attempts** (257 received valid responses,2 retained HTTP429).
Last continuation used fresh .env key_10 and explicitly overwrote process environment;
official initial quota50,14 new POSTs;official final snapshot42 remaining. Quota
snapshots can lag;the actual dispatch ledger defines counts. No extra calls to spend
unused budget79. Controls8 reused unchanged;all245 earlier terminal attempts preserved.
No failed scenario/API attempt/model answer was regenerated. RC/test/runtime/amendment
hashes and original inference identity verified unchanged. No new Modeling iteration.

**Measurement completeness:**classifier/slots/retriever/router/leave denominators are
complete. QA has30 terminal cases but only**29/30 valid judge assessments**. qa-test-22
has a terminal gate HTTP429;its generator is saved,gate has no model answer,operational
safe escalation is recorded,and no judge assessment was fabricated or requested again.
All8 full-set judge means remain**null**. Exclusion-cause labels are a separately stopped
retriever diagnostic. Neither limitation prevents declaring the execution plan complete.

**Targets:**classifier,slots and the narrow unanswerable-HR router recall target passed;
retriever Recall,final-answer correctness success and leave decision accuracy failed.
Faithfulness target cannot be established for the full30 because judge coverage is29.
Completing Evaluation is not acceptance of every target or deployment readiness.

### Frozen versions and dev/test comparison

RC1 entrypoint app_v4_1.py;manifest config/runtime_manifest_v4_1.json. Runtime versions:
intent-v1.0,slots-v1.1,frozen hybrid,generator-v1.0,gate-v1.0,leave-agent-v1.1/current
SQLite tools. Rejected gate-v1.1 is historical only. Evaluator-v1.2 is not runtime.
Exact evaluated model nvidia/nemotron-3.5-super-vl:free,provider Nvidia,reasoningoff,
temperature0,max_tokens2048,timeout60,retries0,require_parameters=true,no fallbacks.
Separate component clients remain pinned;no global model substitution.

| Component / measure | Dev | Final test | Goal / assessment |
|---|---|---|---|
| intent-v1.0 accuracy / macro-F1 | N30:1.000 /1.000,valid30 | N30:1.000 /1.000,valid30 | macro-F1>=.90:met |
| slots-v1.1 micro P/R/F1 | N30:1.000/1.000/1.000,valid30 | N30:1.000/.973451/.986547,valid30 | F1>=.90:met |
| Frozen hybrid Recall@3 / MRR | eligibleN25:.960/.903333 | eligibleN25:**.820/.706667** | Recall>=.85:not met |
| Judge draft/final faithfulness mean | N30:4.933333/5.000000 | plannedN30,judged29:**null/null** | >=4.0:not assessable for full set |
| Draft correctness>=4 success | N30:28/30=.933333 | N30:24/30=.800000 | >=.80:met for draft |
| Final correctness>=4 success | N30:28/30=.933333 | N30:**22/30=.733333** | >=.80:not met for final |
| gate-v1.0 strict action match | N30:28/30=.933333 | N30:22/30=.733333 | diagnostic;no separate target |
| Router overall precision / recall | N30:1.000/.888889 | operationalN30:.625/1.000;valid-gateN29:.600/1.000 | full confusion below |
| Unsupported/unanswerable HR recall | positiveN4:4/4 | positiveN5:5/5=1.000 | >=.90:met on5 cases |
| leave-agent-v1.1 decision / reason | N30:29/30 each | N30:**23/30=.766667** /15/30=.500000 | decision>=.95:not met |
| Leave full5-table DB / per-year charges | N30:29/30 /30/30 | N30:29/30 /29/30 | separate from decision success |
| Leave workflow compliance | N30:27/30 (historical dev audit) | N30:20/30=.666667 (corrected audit-v1.2) | scoring version differs;no new dev rescore |

Historical Liquid classifier remains separate:N30accuracy.900,macro-F1.929546.
Dev/test are isolated component evaluations with supplied context/country/structured
requests according to dataset contracts. They are not a combined E2E benchmark.
No test tuning or comparison by replacing test failures with successful supplements.

### Classifier and slots — complete denominators

Classifier30/30 schema-valid,10 examples per class;no actual classification failures
to invent. Slots30/30 schema-valid;microTP110/FP0/FN3. Exact-value metrics exclude
null/null;wrong nonnull countsFP+FN;missing nonnull countsFN. Schema-missing keys would
be invalid,not equivalent to null. Diagnostic fields are evaluated separately.

| Slot field | Precision | Recall | F1 | TP/FP/FN |
|---|---:|---:|---:|---|
| country |1.000000|1.000000|1.000000|24/0/0|
| employee_id |1.000000|1.000000|1.000000|24/0/0|
| leave_type |1.000000|1.000000|1.000000|27/0/0|
| start_date |1.000000|1.000000|1.000000|21/0/0|
| end_date |1.000000|.823529|.903226|14/0/3|

Diagnostic mismatches,each N30:missing_fields3,ambiguous_fields6,validation_errors0,
expected_action1. Actual dates are lost in hr17/hr50/synthetic4-UA;missing information
is also over-labeled ambiguous. Per-example inputs,reference/context and actual
differences remain in slot_extractor.json;gold and prompts were not changed.

### Retrieval — complete numeric results,stopped diagnostic label tally

30 fixtures:29 full_corpus,1 provided_only. Full_corpus25 have nonempty gold source
IDs and enter Recall/MRR;4 full-corpus no-gold rows are excluded. Provided-only has
no gold IDs and denominator0;its evidence remains limited to permitted candidates
and country filtering. It is not mixed into full-corpus search scores.
Recall@3=mean(|goldIDs intersect top3|/|goldIDs|),N25. MRR=mean reciprocal first-gold
rank over the actual eligible ranking,N25. Ranks/scores/actual top3 were saved once;
no corpus/gold source repair. The exclusion-label defect conflates a wrong-country
provided-only case with a policy gap;cause-category tally remains stopped. Numeric
Recall/MRR do not depend on that label. Five actual retrieval failures are preserved
in retriever_failure_analysis.json;this is not authorization to tune search on test.

### Generator / frozen evaluator-v1.2 —29 judgments,30 outcomes

| Full-set mean dimension | Draft | Final | Valid judge coverage |
|---|---|---|---|
| Faithfulness |null|null|29/30|
| Citation attribution |null|null|29/30|
| Completeness |null|null|29/30|
| Correctness mean1–5 |null|null|29/30|

Rubric1–5,payload,prompt/model hashes and8 existing controls/criteria remain frozen.
Controls passed but are known regression checks,not independent validation. Missing
judgment is not assigned a fake numeric0 and is not dropped from the success-rate
N30 denominator. Correctness>=4 successes: draft24/30;final22/30. Full means cannot
be inferred from observed29 or from dev scores. Final quality is lower than draft
success under this fixed evaluator;this is measurement,not a system modification.

Judge limitations remain: same Nemotron model for generator/gate/judge,no human review,
known control exposure and semantic leniency/inconsistent explanations. qa-test-00
calls a retrieval miss a true corpus gap. qa-test-13 gives draft completeness5 despite
the manager-consent subquestion being omitted and supported by NL-LEAVE-SICK. Ratings
and explanations are retained,not repaired or rejudged. AI scores do not guarantee
correctness of gold,faithfulness or coverage.

### Router —deterministic actions and explicit API fallback

Action match=predicted_action==expected_action,22/30. Missing gate response counts
wrong even if safe fallback were to match;no LLM computes the match.

| Routing population | N | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Operational,including1 API failclosed fallback |30|10|6|0|14|.625|1.000|
| Valid model gate responses only |29|9|6|0|14|.600|1.000|

Unsupported/unanswerable HR positives5/5 recalled;the missing-country clarification
negative is excluded by contract. Those5 are valid gate responses;overall TP includes
the separately labelled API fallback. High recall does not erase6 false-positive HR
routes or8 strict action mismatches. Mechanical citation/quote/country checks are
not semantic entailment or question-coverage checks.

### Leave agent / DB —all30 terminal,failed cases retained

All30 test fixtures entered the native LLM branch;deterministic preflight branchN0
in this test workload.102 actual native model POSTs (101 responses +1HTTP429),under
6turn/scenario and overall180 native maximum.81 proposed tool calls:78 executed,
3 blocked;29 scenarios have proposals,1 has no proposal due infrastructure failure.
No-proposal argument quality is not applicable,not automatic success. Full decision
accuracy23/30;reason15/30;business5-table DB29/30;per-year calculation29/30. These
measure different behavior:correct DB does not mean a correct final response.

Corrected workflow-v1.2 gives20/30. The frozen raw Counter scorer still gives14/30;
that is legacy and is not the final workflow authority. Six cross-year cases cease
to have false extra-call violations;no agent behavior changed. Old audits/raw files
are retained. Corrected audit flags6 proposed-argument/contract issues:3 blocked
trusted-ID mismatches and3 unnecessary balance reads in expected-no-call country/DB
conflict scenarios. These3 reads use year2027,not an invalid calendar year;the flag
balance_year_not_required means a read was not required for that no-call contract.
Legacy scope-only argument count3 is retained separately. No audit rules changed now.

Actual failures,represented by5 concrete cases in final_error_analysis.json:

1. **leave-test-01-UA:**correct declined/DB,tool reason insufficient_balance versus
   gold insufficient_balance_2027. Same detail mismatch inPL/DE;strict scoring kept.
   Additional reason vocabulary mismatches:sick_start_outside_window versus
   sick_start_older_than_three_days (UA/PL),and insufficient_balance versus
   unpaid_limit_hard_decline_over_unknown_consent (all3). Tool-faithful copying is
   not hallucination;none of these8 exact mismatches is silently normalized.
2. **leave-test-02-UA:**trusted create_request returns existing-1;model proposes
   decide_request(existing-1),guard requires authorized idempotency_key and blocks.
   Same retained UA/PL failures and DE case. This is a contract mismatch,not an
   invented ID. No final answer;DB/charges unchanged as expected.
3. **leave-test-05-UA:**terminal HTTP429 before model/tool output. Expected rejected
   request row is absent,expected per-year calculation{"2027":5} versusactual{}.
   DB and charges fail as well as final decision/reason. Keep inN30;infrastructure
   failure,not a business-rule hallucination. Never rerun it within this experiment.
4. **leave-test-06-PL:**decision/DB correct but required check_balance omitted.
   Same workflow omission in05-DE and07-UA. All3 fail workflow despite correct DB.
5. **leave-test-09-UA:**trusted preflight did not catch request-country/DB conflict.
   create_request returns follow_up/conflicting_country;model continues balance and
   decide (request_not_created),then produces an unverified final. SamePL/DE failure.
   No business mutation,expected follow_up/no-call contract not met. No guard fix.

Final23 completed /7 failed scenarios:3 trusted-ID contract failures,3 country/DB
conflict failures,1 infrastructureHTTP429. No scenario excluded or regenerated.
All SQLite DBs,receipts,conversations and proposed/blocked/executed traces persist.
Ten workflow failures are3ID+3country-conflict+1infrastructure+3missing checks.

### Evidence-specific QA failures —semantic causes,not citation-ID existence

Up to5 representative actual pairs with questions,evidence,draft,gate and final answer
are in final_error_analysis.json:

- qa-test-00:UA unpaid limit;actual top3UA annual/BALANCE/TRAINING,unpaid source rank4.
  Safe HR refusal is faithful but incomplete;the gate cannot invent the missing limit.
- qa-test-05:DE New Year checking;actual DE annual/unpaid/TRAINING omitBALANCE(rank4).
  Published annual facts have citations but omit cross-year checking;gate misses the
  substantive coverage gap and saysanswer. Action match alone misses this defect.
- qa-test-06:nonworking-day UA unpaid request;actualBALANCE expressly gives validation
  error/no mutation. Gate accepts all3claims yet marks the answered question uncovered,
  causing unnecessary HR. Draft correctness5,final3 under the frozen judge.
- qa-test-13:PL sick balance/consent;actualSICK states both,no manager consent. Draft
  omits consent;gate treats it as unsupported and escalates. This is generation and
  coverage failure despite valid cited balance fact;judge draft5 is an evaluator limit.
- qa-test-12:sick timing. Semantically supported future-start fact has a quote ending
  period where actual text usessemicolon;strict substring check rejects the draft
  citation and triggers HR despite semantic verdictsupported. Citation fidelity and
  semantic support are distinct;no unsupported-fact pass is invented from recall.

### Versions,artifacts and release limits

Accepted history remains:classifier Nemotron configuration qualified on dev;slots-v1.1,
hybrid baseline,leave-v1.1 and runtime-v4.1 locally verified. gate-v1.1 remains rejected;
judge-v1.1 calibration_failed remains history;evaluator-v1.2 retains known limits.
Old Liquid/dev/supplemental/smoke outputs are not merged into this test experiment.
Version source archive/release_manifest and original protocol are unchanged. Original
protocol SHA3c54869b9ee1dda345858ac5e904e0056955e1e4d6cd829e0cb4fdfeac775032.

Final authority:evals/results/final_test_rc1_2026-11-14/final_summary_workflow_v1_2.json,
final_metric_validity.json,final_error_analysis.json,final_integrity_audit.json and
workflow_audit_v1_2/audit.json. Original summary.json/leave_agent.json preserve the
legacy workflow scorer;do not mistake its14/30 for corrected20/30. Readiness-v1 and
workflow-v1.2 amendments have separate provenance and never changed runtime.
Latest continuation:continuations/20261114T180528Z (state_before,preflight,outcome).
Full per-example outputs/raw API ledgers,ranked sources and30isolated DBs persist.

Small N30/eligible25,adapted/synthetic data and template families limit generalization.
Auxiliary data AI-review/automatic checks are not human review;none was performed.
Fictional policies/calendars are not legal advice. UI/demo DB are separate from test
DBs. Real API smoke was onv4;v4.1 has local nativeResume/AppTest,not a separate API smoke.
Do not sum component scores into E2E accuracy. No publication or real HR messages.
Evaluation execution isclosed with measurement gaps and unmet targets;Deployment
is not started and no new Modeling/fix iteration is authorized or begun.


## Submission preparation — documentation and offline packaging only

User accepts Evaluation closed. No new API calls, Modeling iterations or system fixes.
Current final metrics across README/eval_report/CRISP-DM share a canonical block
derived from final_summary_workflow_v1_2.json; historical intermediate numbers remain
labelled history. Added docs/submission_summary.md, docs/demo_script.md and
docs/handover.md. Demo is a planned manual script with conditional expected outcomes,
not newly observed API evidence or guaranteed success. Includes country/date follow-up,
approved/pending and same-operation repeat, with read-only demo DB verification.

New scripts/build_handover.py is packaging-only stdlib code. It uses an explicit
selection, checks RC/test hashes/required files, scans selected and nested-archive
content for local credentials/token patterns, retains evaluation DBs/traces and
excludes .env,credential registry,var/private runtime/dependencies/caches. Archive
readback verifies all selected SHA256 values;manifest documents limitations. No
runtime/prompts/tools/guards/scoring/data or historical evaluation artifacts changed.
No Deployment or production-ready/E2E-accuracy claim.

Offline handover checks passed:current README/eval_report/CRISP summaries match
the canonical final JSON;frozen RC1/test hashes unchanged;497selected files plus
internal manifest,including all30final evaluation DBs. Secret/token/nested archive
scan and archive byte/hash readback passed. An extracted copy,without .env,var or
installed dependencies,rebuilds identically using only Python stdlib. No API calls,
model generations or system fixes. Deliverable:dist/nordlight-rc1-submission.tar.gz,
SHA256,manifest and external handover_checks.json. Private workspace files retained
locally,not transferred.

## Separate authorized demo rehearsal — completed, not Final Evaluation

User explicitly authorized one bounded real app_v4_1 rehearsal after handover,
maximum30model requests, isolated unpacked copy and fresh demo DB. This supersedes
the previous no-API restriction only for this rehearsal, not for test/Modeling.
Actual Google Chrome128 +Streamlit interactions completed21/30 requests,all5planned
workflows passed on these observations:policy citations,country continuation,date
clarification then approved,unpaid pending,repeat/reload/identical submit.
Native tools6;annualDE used0->3/reserved0,unpaidPL used0/reserved0->2;2receipts per
request. Repeat preserves request ID,allDB tables/4receipts,submissions and modelcount21.
No fake responses,LLM-judge,answer retries,paid fallback or system changes.
Instrumentation only injects existing RequestBudget;copy RC1 hashes unchanged.
Report and actual answers/traces/screenshots are private:var/demo-rehearsal-20261114T191614Z/report.md
and report.json/state.json/ui_inspection.json. New DB/chats/keys are not added to
the handover archive. Extra temporary credential copy removed,original .env unchanged.
Original archive and all final-test hashes unchanged. Final test259/338 andjudge29/30
remain frozen. This tiny rehearsal is not E2E accuracy or a guarantee of future demos;
known RC1 defects and non-production-ready status remain. Both servers stopped.

## Compact submission — offline staging only

User requested compact staging without deleting original files. Original full
submission remains backup. Frozen111 files,active/default hash dependencies,dev/test
data/provenance/licenses,primary dev evidence,final checkpoint/30DBs and corrected
workflow artifacts retained. Unneeded resume snapshots/reports moved to optional
research-history. One canonical111-file frozen source archive remains because its
SHA256 is part ofrelease_manifest;it is not a nested copy ofthewholeproject.
Current architecture.md documents pending clarification v4.1;old diagrams are in
optional history. Current README and handover instructions are compact-specific.
149local tests passed;imports/file references and saved-metric recomputation passed;
corrected workflow20/30 and judge29/30 withnull fullmeans reproduced withoutgeneration.
CLI initializes fictional fixtures;AppTest renders actualv4.1 withoutstubs/messages;
real Streamlit localhost health200. No API key supplied,no modelrequests.
Initial packaging miss ofdynamicretriever.json dependency fixed bycopying existing
unchanged artifact,not changing source/tests/scoring. Generated stagingvar/caches
removed before archive. Originalsource/data/evaluationresults andfullbackup unchanged.
See COMPACT_CHECKS.json,COMPACT_MANIFEST.json,PACKAGING_REPORT.md andHISTORY_INDEX.md.
