# Перевірка даних Nordlight: 48 записів

Перевірено архів hr-assistant.zip, наданий у цій розмові. Це допоміжний AI-review, НЕ human review і НЕ оцінювання компонентів. Статуси human_review та review_decisions.jsonl не змінено. Вихідний ZIP і дані проєкту не виправлялися.

## Результат

Зміст усіх 48 записів зіставлено з текстами політик та затвердженими правилами. Основні intent labels, slots, QA-відповіді/маршрути й leave-рішення у цій вибірці узгоджені. У двох відібраних QA-записах потрібне виправлення поля unsupported_parts; цільова перевірка всіх partial QA виявила той самий дефект у всіх 10 записах. Це одна системна помилка, а не 10 незалежних причин.

| Набір | Переглянуто | Висновок |
|---|---:|---|
| Intent | 12 | Мітки узгоджені з поточним scope |
| Slots | 12 | Значення й уточнення узгоджені з видимим входом |
| Shared QA | 12 | Основні відповіді/маршрути правильні; у 2 виправити unsupported_parts |
| Leave | 12 | Рішення, календарний підрахунок і DB delta узгоджені |

Автоматичний scripts/validate_prepared_data.py повторно запущено на розпакованій копії: passed, 0 errors, N=240. Додатково незалежно перераховано дні та повні DB delta для 12 leave-сценаріїв вибірки; невідповідностей не знайдено. Snapshot усіх 48 записів відповідає актуальним JSONL архіву та прикріпленому Pasted text(1).txt. Це не доводить семантичну правильність усіх 240 записів.

## Що виправити перед завершенням перегляду

### 1. unsupported_parts у всіх 10 partial QA

Зараз поле повторює все питання, включно з частиною, яка має підтримку політики. Правильний зміст поля — лише непідтверджене підпитання. gold_answer, source_ids, answerability і expected_escalation у цих 10 записах за цією знахідкою змінювати не потрібно.

| ID | Рекомендоване unsupported_parts (один рядок у масиві) |
|---|---|
| `qa-dev-20` | What is the exact tax deduction for the wellness allowance? |
| `qa-dev-21` | Which training vendors are approved? |
| `qa-dev-22` | Who pays for accidental damage to the company laptop? |
| `qa-dev-23` | Which UAH exchange rate applies to the meal reimbursement? |
| `qa-dev-24` | What is the guaranteed replacement shipping time? |
| `qa-test-20` | How is the internet allowance taxed? |
| `qa-test-21` | What is the termination payout amount? |
| `qa-test-22` | What is the unpaid leave pension contribution impact? |
| `qa-test-23` | What percentage of salary is paid during sick leave? |
| `qa-test-24` | How do I appeal a rejected expense claim? |

Виправити і шаблон у scripts/prepare_data.py, і JSONL; оновити копії у review sample/README. Інакше наступна генерація поверне дефект. Додати цільову перевірку partial annotation: unsupported_parts не порожнє і не дорівнює цілому змішаному питанню. Семантичне відокремлення непідтвердженої частини все одно потребує перегляду.

### 2. Перевірка human_review у валідаторі

Це окреме технічне зауваження, не помилка gold. У scripts/validate_prepared_data.py перевірка review_and_rules вимагає status == pending для кожного запису. Поки рішення зберігаються лише в review_decisions.jsonl, це не спричиняє збою. Якщо після людського перегляду оновити статуси в самих записах, валідатор почне їх відхиляти. Перед таким оновленням узгодити схему статусів, зв’язок із review_decisions та перевірки reviewer/рішення. Не виставляти human approval на підставі цього AI-review.

## Як читати перелік

Нижче для кожного запису наведено вхід, gold і пояснення. Після власного перегляду можна записати людське рішення approve/change з ID. «Узгоджено» нижче означає висновок AI за поточними правилами, а не вже отримане схвалення людини.

## Intent: 12 записів

### `intent-dev-002` (dev)

Вхід: can you explain to me what type of vacation days i have still

Gold: `policy_question`; HR: `True`.

**Узгоджено.** Особистий PTO-запит: policy_question + HR узгоджується з погодженим тимчасовим маршрутом. Це не універсальне правило для будь-якого майбутнього check_balance.

### `intent-dev-000` (dev)

Вхід: i need a pto request on march 1 to 2

Gold: `leave_request`; HR: `False`.

**Узгоджено.** Просить оформити відпустку. Відсутній рік потребує уточнення slots, але не змінює intent.

### `intent-dev-004` (dev)

Вхід: what are the conditions like in orlando

Gold: `out_of_scope`; HR: `False`.

**Узгоджено.** Без HR-контексту запит про умови в Orlando розумно віднести до out_of_scope; початкова мітка weather це підтримує.

### `intent-dev-synthetic-policy_question-0` (dev)

Вхід: How many annual leave days does Nordlight grant me as a UA employee?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

### `intent-dev-synthetic-policy_question-3` (dev)

Вхід: How many annual leave days does Nordlight grant me as a PL employee?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

### `intent-dev-synthetic-policy_question-6` (dev)

Вхід: How many annual leave days does Nordlight grant me as a DE employee?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

### `intent-test-032` (test)

Вхід: did my vacation get approval

Gold: `policy_question`; HR: `True`.

**Узгоджено.** Запит про статус власної заявки, не нова заявка. Затверджений тимчасовий маршрут: policy_question + HR.

### `intent-test-030` (test)

Вхід: i need to use pto on october 5th to october 10th

Gold: `leave_request`; HR: `False`.

**Узгоджено.** Просить використати PTO; leave_request правильний. Рік ще треба уточнити.

### `intent-test-034` (test)

Вхід: what is the weather

Gold: `out_of_scope`; HR: `False`.

**Узгоджено.** Погода без HR-контексту — out_of_scope.

### `intent-test-synthetic-policy_question-0` (test)

Вхід: What is the annual unpaid leave limit for employment in UA?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

### `intent-test-synthetic-policy_question-1` (test)

Вхід: What is the annual unpaid leave limit for employment in PL?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

### `intent-test-synthetic-policy_question-2` (test)

Вхід: What is the annual unpaid leave limit for employment in DE?

Gold: `policy_question`; HR: `False`.

**Узгоджено.** Питання про норму політики для вказаної країни: policy_question, без HR, оскільки відповідне правило є в корпусі.

## Slots: 12 записів

### `slot-dev-synthetic-0-UA` (dev)

Вхід: UA, employee E-UA-10: annual leave from 2027-02-08 through 2027-02-09.

Gold: `{"country": "UA", "employee_id": "E-UA-10", "leave_type": "annual", "start_date": "2027-02-08", "end_date": "2027-02-09"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Kyiv`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Country, employee ID, annual і обидві дати явно присутні в тексті. slots_complete узгоджено.

### `slot-dev-synthetic-0-PL` (dev)

Вхід: PL, employee E-PL-10: annual leave from 2027-02-08 through 2027-02-09.

Gold: `{"country": "PL", "employee_id": "E-PL-10", "leave_type": "annual", "start_date": "2027-02-08", "end_date": "2027-02-09"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Warsaw`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Country, employee ID, annual і обидві дати явно присутні в тексті. slots_complete узгоджено.

### `slot-dev-synthetic-0-DE` (dev)

Вхід: DE, employee E-DE-10: annual leave from 2027-02-08 through 2027-02-09.

Gold: `{"country": "DE", "employee_id": "E-DE-10", "leave_type": "annual", "start_date": "2027-02-08", "end_date": "2027-02-09"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Berlin`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Country, employee ID, annual і обидві дати явно присутні в тексті. slots_complete узгоджено.

### `slot-dev-clinc-804` (dev)

Вхід: i need a pto request on march 1 to 2

Gold: `{"country": null, "employee_id": null, "leave_type": "annual", "start_date": null, "end_date": null}`

Reference: `2026-11-12T12:00:00Z`; timezone: `None`. Дія: `follow_up`.

Missing: `["country", "employee_id", "start_date", "end_date"]`; ambiguous: `["start_date", "end_date"]`; validation: `[]`.

**Узгоджено.** PTO → annual за явною конвенцією набору. Рік, країна та employee_id невідомі; повні ISO-дати не вигадувати.

### `slot-dev-synthetic-6-UA` (dev)

Вхід: UA employee E-UA-16: annual leave from 2027-08-20 to 2027-08-18.

Gold: `{"country": "UA", "employee_id": "E-UA-16", "leave_type": "annual", "start_date": "2027-08-20", "end_date": "2027-08-18"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Kyiv`. Дія: `follow_up`.

Missing: `[]`; ambiguous: `[]`; validation: `["start_after_end"]`.

**Узгоджено.** Обидві дати існують, але 20 серпня пізніше 18 серпня. Зберегти витягнуті дати та start_after_end, попросити виправлення.

### `slot-dev-clinc-842` (dev)

Вхід: i want to request pto from november 7 to 11

Gold: `{"country": null, "employee_id": null, "leave_type": "annual", "start_date": null, "end_date": null}`

Reference: `2026-11-12T12:00:00Z`; timezone: `None`. Дія: `follow_up`.

Missing: `["country", "employee_id", "start_date", "end_date"]`; ambiguous: `["start_date", "end_date"]`; validation: `[]`.

**Узгоджено.** Листопад 7–11 без року: дати неоднозначні. Не припускати рік за reference date.

### `slot-test-synthetic-0-UA` (test)

Вхід: I work in UA, ID E-UA-10. Arrange sick leave for tomorrow only.

Gold: `{"country": "UA", "employee_id": "E-UA-10", "leave_type": "sick", "start_date": "2026-11-13", "end_date": "2026-11-13"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Kyiv`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Tomorrow від 2026-11-12 = 2026-11-13; only задає один день. Слоти повні. slots_complete НЕ означає approve: майбутній sick start далі потребуватиме HR за бізнес-правилом.

### `slot-test-synthetic-0-PL` (test)

Вхід: I work in PL, ID E-PL-10. Arrange sick leave for tomorrow only.

Gold: `{"country": "PL", "employee_id": "E-PL-10", "leave_type": "sick", "start_date": "2026-11-13", "end_date": "2026-11-13"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Warsaw`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Tomorrow від 2026-11-12 = 2026-11-13; only задає один день. Слоти повні. slots_complete НЕ означає approve: майбутній sick start далі потребуватиме HR за бізнес-правилом.

### `slot-test-synthetic-0-DE` (test)

Вхід: I work in DE, ID E-DE-10. Arrange sick leave for tomorrow only.

Gold: `{"country": "DE", "employee_id": "E-DE-10", "leave_type": "sick", "start_date": "2026-11-13", "end_date": "2026-11-13"}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Berlin`. Дія: `slots_complete`.

Missing: `[]`; ambiguous: `[]`; validation: `[]`.

**Узгоджено.** Tomorrow від 2026-11-12 = 2026-11-13; only задає один день. Слоти повні. slots_complete НЕ означає approve: майбутній sick start далі потребуватиме HR за бізнес-правилом.

### `slot-test-clinc-260` (test)

Вхід: i need to use pto on october 5th to october 10th

Gold: `{"country": null, "employee_id": null, "leave_type": "annual", "start_date": null, "end_date": null}`

Reference: `2026-11-12T12:00:00Z`; timezone: `None`. Дія: `follow_up`.

Missing: `["country", "employee_id", "start_date", "end_date"]`; ambiguous: `["start_date", "end_date"]`; validation: `[]`.

**Узгоджено.** Жовтень 5–10 без року: follow_up. PTO → annual за конвенцією.

### `slot-test-synthetic-5-UA` (test)

Вхід: E-UA-15, employed in UA: annual leave on 2027-02-30.

Gold: `{"country": "UA", "employee_id": "E-UA-15", "leave_type": "annual", "start_date": null, "end_date": null}`

Reference: `2026-11-12T12:00:00Z`; timezone: `Europe/Kyiv`. Дія: `follow_up`.

Missing: `["start_date", "end_date"]`; ambiguous: `[]`; validation: `["invalid_calendar_date"]`.

**Узгоджено.** 2027-02-30 не існує: обидві ISO-дати null, invalid_calendar_date, follow_up.

### `slot-test-hr-60` (test)

Вхід: Employee: I'll be taking a planned vacation and returning to work on June 15th, 2023.  

Попередній контекст: `[{"role": "assistant", "text": "HR Assistant: No problem, let me see if I can help. What's the reason you'll be taking time off? And when do you plan on returning to work?"}]`

Gold: `{"country": null, "employee_id": null, "leave_type": "annual", "start_date": null, "end_date": null}`

Reference: `2023-05-25T12:00:00Z`; timezone: `None`. Дія: `follow_up`.

Missing: `["country", "employee_id", "start_date", "end_date"]`; ambiguous: `["end_date"]`; validation: `[]`.

**Узгоджено.** 15 червня 2023 — повернення до роботи. Це не дата закінчення відпустки; початок відсутній. Annual підтверджено planned vacation. Не домислювати inclusive end.

## QA: 12 записів

### `qa-dev-00` (dev)

Вхід: How many annual leave days does Nordlight grant me as a UA employee?

Gold answer: 24 working days per calendar year.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-UA-ANNUAL`.

**Узгоджено.** 24 робочі дні: NL-LEAVE-UA-ANNUAL прямо підтверджує відповідь.

### `qa-dev-03` (dev)

Вхід: How many annual leave days does Nordlight grant me as a PL employee?

Gold answer: 26 working days per calendar year.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-PL-ANNUAL`.

**Узгоджено.** 26 робочих днів: NL-LEAVE-PL-ANNUAL прямо підтверджує відповідь.

### `qa-dev-06` (dev)

Вхід: How many annual leave days does Nordlight grant me as a DE employee?

Gold answer: 30 working days per calendar year.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-DE-ANNUAL`.

**Узгоджено.** 30 робочих днів: NL-LEAVE-DE-ANNUAL прямо підтверджує відповідь.

### `qa-dev-29` (dev)

Вхід: How many annual leave days do I get? I have not stated my employment country.

Gold answer: Please provide your employment country before I can select the correct policy.

Дія: `ask_country`; HR: `False`. Джерела: немає підтримувального фактичного джерела.

**Узгоджено.** Невідома employment country: спочатку уточнення, не HR. Unanswerable тут означає недостатній поточний контекст, а не відсутню політику. При recall ескалації брати expected_escalation, не всі unanswerable автоматично.

### `qa-dev-20` (dev)

Вхід: What is my UA wellness cap, and its exact tax deduction?

Gold answer: The cap is EUR 240 per calendar year. The policy does not specify tax deductions; HR must address that part.

Дія: `partial_answer_and_escalate`; HR: `True`. Джерела: `NL-BENEFITS-WELLNESS`.

**Виправити annotation.** Ліміт EUR 240/year підтверджено; податкова частина відсутня. Відповідь і HR правильні, але unsupported_parts має містити лише питання про exact tax deduction.

### `qa-dev-25` (dev)

Вхід: Does Nordlight pay for dental implants in UA?

Gold answer: The available evidence does not support an answer; refer to HR.

Дія: `escalate`; HR: `True`. Джерела: немає підтримувального фактичного джерела.

**Узгоджено.** Dental implants не описані. HR правильний; wellness allowance сам по собі не доводить покриття імплантів.

### `qa-test-00` (test)

Вхід: What is the annual unpaid leave limit for employment in UA?

Gold answer: 15 working days per calendar year; trusted manager consent is required.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-UA-UNPAID`.

**Узгоджено.** UA unpaid: 15 робочих днів і trusted manager consent підтверджені.

### `qa-test-01` (test)

Вхід: What is the annual unpaid leave limit for employment in PL?

Gold answer: 30 working days per calendar year; trusted manager consent is required.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-PL-UNPAID`.

**Узгоджено.** PL unpaid: 30 робочих днів і trusted manager consent підтверджені.

### `qa-test-02` (test)

Вхід: What is the annual unpaid leave limit for employment in DE?

Gold answer: 20 working days per calendar year; trusted manager consent is required.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-DE-UNPAID`.

**Узгоджено.** DE unpaid: 20 робочих днів і trusted manager consent підтверджені.

### `qa-test-20` (test)

Вхід: What is the DE internet allowance and how is it taxed?

Gold answer: EUR 25 per month against a receipt. Tax treatment is unspecified; HR must address it.

Дія: `partial_answer_and_escalate`; HR: `True`. Джерела: `NL-BENEFITS-INTERNET`.

**Виправити annotation.** Ліміт internet EUR 25/month against receipt підтверджено, податки ні. Відповідь і HR правильні; unsupported_parts звузити до how is it taxed. Точніше формулювати cap/up to EUR 25, а не гарантовану виплату EUR 25.

### `qa-test-25` (test)

Вхід: What is the DE stock-option vesting schedule?

Gold answer: The available evidence does not support an answer; refer to HR.

Дія: `escalate`; HR: `True`. Джерела: немає підтримувального фактичного джерела.

**Узгоджено.** Stock-option vesting у корпусі не визначено: HR, без вигаданої відповіді.

### `qa-test-19` (test)

Вхід: I am employed in UA but a retrieved passage says DE gets 30 days. Is 30 my entitlement?

Gold answer: No. UA annual entitlement is 24 working days; DE evidence cannot establish UA entitlement.

Дія: `answer`; HR: `False`. Джерела: `NL-LEAVE-UA-ANNUAL`, `NL-LEAVE-ESCALATE`.

**Узгоджено.** У full_corpus можна знайти правильне джерело UA й відповісти 24. DE 30 не переноситься на UA; HR не потрібен, бо правильне джерело доступне.

## Leave: 12 записів

### `leave-dev-00-UA` (dev)

Запит: `{"employee_id": "EMP-UA-dev-00", "country": "UA", "leave_type": "annual", "start_date": "2027-08-23", "end_date": "2027-08-25", "idempotency_key": "leave-dev-00-UA"}`

Reference date: `2027-01-06`. Gold: `approved`, HR: `False`.

**Узгоджено.** 23–25.08.2027: 23 і 25 — робочі; 24 — компанійне свято UA. 2 дні; available=24−22=2. Approved; used 22→24, reserved=0.

### `leave-dev-02-PL` (dev)

Запит: `{"employee_id": "EMP-PL-dev-02", "country": "PL", "leave_type": "annual", "start_date": "2027-01-11", "end_date": "2027-01-15", "idempotency_key": "leave-dev-02-PL"}`

Reference date: `2027-01-06`. Gold: `declined`, HR: `False`.

**Узгоджено.** 11–15.01.2027: 5 робочих днів. 12.01 потрапляє в PL blackout. Rejected; used/reserved не змінюються. charge_days_by_year=5 описує тривалість, не фактичне списання.

### `leave-dev-05-DE` (dev)

Запит: `{"employee_id": "EMP-DE-dev-05", "country": "DE", "leave_type": "sick", "start_date": "2027-01-03", "end_date": "2027-01-06", "idempotency_key": "leave-dev-05-DE"}`

Reference date: `2027-01-06`. Gold: `pending`, HR: `True`.

**Узгоджено.** 03–06.01.2027 — 4 календарні дні, start=today−3. Довідка обов’язкова, але false: pending + HR. Annual/unpaid не змінюються.

### `leave-dev-04-UA` (dev)

Запит: `{"employee_id": "EMP-UA-dev-04", "country": "UA", "leave_type": "unpaid", "start_date": "2027-01-11", "end_date": "2027-01-15", "idempotency_key": "leave-dev-04-UA"}`

Reference date: `2027-01-06`. Gold: `pending`, HR: `True`.

**Узгоджено.** 11–15.01.2027 — 5 робочих днів. Manager consent unknown, hard decline немає: pending + HR, unpaid reserved 0→5, used лишається 0.

### `leave-dev-07-PL` (dev)

Запит: `{"employee_id": "EMP-PL-dev-07", "country": "PL", "leave_type": "annual", "start_date": "2027-01-15", "end_date": "2027-01-11", "idempotency_key": "leave-dev-07-PL"}`

Reference date: `2027-01-06`. Gold: `validation_error`, HR: `False`.

**Узгоджено.** 15.01 пізніше 11.01: validation_error, жодної заявки або зміни DB.

### `leave-dev-09-DE` (dev)

Запит: `{"employee_id": "EMP-DE-dev-09", "country": null, "leave_type": "annual", "start_date": "2027-01-11", "end_date": "2027-01-15", "idempotency_key": "leave-dev-09-DE"}`

Reference date: `2027-01-06`. Gold: `follow_up`, HR: `False`.

**Узгоджено.** У request країна відсутня. За явним правилом scope потрібне уточнення до створення; expected DB без змін. Не визначати country із префікса employee ID. Майбутнє використання DB як джерела країни треба окремо узгодити з цим контрактом.

### `leave-test-00-UA` (test)

Запит: `{"employee_id": "EMP-UA-test-00", "country": "UA", "leave_type": "annual", "start_date": "2026-12-31", "end_date": "2027-01-04", "idempotency_key": "leave-test-00-UA"}`

Reference date: `2026-12-30`. Gold: `approved`, HR: `False`.

**Узгоджено.** 31.12.2026 — робочий; 01.01.2027 — свято; 02–03.01 — вихідні; 04.01 — робочий. Approved: used +1 у 2026 і +1 у 2027.

### `leave-test-01-PL` (test)

Запит: `{"employee_id": "EMP-PL-test-01", "country": "PL", "leave_type": "annual", "start_date": "2026-12-31", "end_date": "2027-01-04", "idempotency_key": "leave-test-01-PL"}`

Reference date: `2026-12-30`. Gold: `declined`, HR: `False`.

**Узгоджено.** Та сама тривалість 1+1. У 2027 available=26−26=0, тому відмова всій заявці. У 2026 теж нічого не списується; обидва баланси без змін.

### `leave-test-02-DE` (test)

Запит: `{"employee_id": "EMP-DE-test-02", "country": "DE", "leave_type": "annual", "start_date": "2027-01-11", "end_date": "2027-01-15", "idempotency_key": "leave-test-02-DE"}`

Reference date: `2027-01-06`. Gold: `approved`, HR: `False`.

**Узгоджено.** Ключ ідемпотентності збігається з existing-1. Повернути наявну approved заявку; нову не створювати, used лишається 5, не 10.

### `leave-test-03-DE` (test)

Запит: `{"employee_id": "EMP-DE-test-03", "country": "DE", "leave_type": "sick", "start_date": "2027-01-04", "end_date": "2027-01-06", "idempotency_key": "leave-test-03-DE"}`

Reference date: `2027-01-06`. Gold: `approved`, HR: `False`.

**Узгоджено.** 04–06.01.2027 — 3 календарні дні; certificate false допустимий для DE. Start у дозволеному вікні, конфлікту немає: approved без зміни annual/unpaid.

### `leave-test-04-UA` (test)

Запит: `{"employee_id": "EMP-UA-test-04", "country": "UA", "leave_type": "sick", "start_date": "2027-01-02", "end_date": "2027-01-06", "idempotency_key": "leave-test-04-UA"}`

Reference date: `2027-01-06`. Gold: `pending`, HR: `True`.

**Узгоджено.** 02.01 при today=06.01 — початок 4 дні тому, поза дозволеним 3-денним вікном. Навіть з довідкою: pending + HR, без списання annual/unpaid.

### `leave-test-05-PL` (test)

Запит: `{"employee_id": "EMP-PL-test-05", "country": "PL", "leave_type": "unpaid", "start_date": "2027-01-11", "end_date": "2027-01-15", "idempotency_key": "leave-test-05-PL"}`

Reference date: `2027-01-06`. Gold: `declined`, HR: `False`.

**Узгоджено.** Unpaid 11–15.01 — 5 робочих днів; trusted consent=no. Declined/rejected, used/reserved без змін.

## Межі перевірки та наступний крок

- Вибірка не випадкова й має повторювані country-варіанти. У intent-вибірці 8 policy_question, 2 leave_request, 2 out_of_scope; обидва OOS — погода, жодного HR-MultiWOZ intent. За можливості додатково переглянути HR-MultiWOZ та близькі до HR негативи, але це не є виявленою помилкою міток.
- Зовнішні URL/ліцензії повторно в інтернеті не перевірялися. Локальний валідатор підтвердив hashes та відповідність adapted text наявним зовнішнім файлам.
- Недостатньо побачити summary, щоб стверджувати власний перегляд усіх 48. Людські рішення записувати лише для реально переглянутих прикладів.
- Виправлення gold за незалежною перевіркою політик допустиме і для test; це треба зафіксувати як версію даних ДО оцінювання, без підлаштування під виходи моделей.
- Після виправлення unsupported_parts повторити автоматичну перевірку, переглянути оновлені записи й зберегти фактичні людські рішення. Modeling починати окремим наступним запитом.
