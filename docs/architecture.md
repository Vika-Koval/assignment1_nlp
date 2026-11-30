# Nordlight RC1 — поточна архітектура pending clarification v4.1

Рекомендований UI: `app_v4_1.py`; CLI: `python3.11 -m src.app_cli_v4_1`.
`AssistantV4_1` використовує explicit `config/runtime_manifest_v4_1.json` і наслідує
pending-state orchestration з `AssistantV4`. V4.1 передає explicit Resume grant також
до native leave loop. Manifest, runtime, prompts і бізнес-правила не змінені.

Це шість погоджених компонентів. Pending task, транспортування й публікація —
стан orchestration, не нові NLP-компоненти. Поточна схема нижче відрізняється від
старих схем, де будь-яка відповідь на уточнення знову йшла до classifier.

## Потік поточного запиту

```mermaid
flowchart TD
    U[Повідомлення + стабільний submission ID] --> C{Cancel або new topic?}
    C -->|Cancel| X[Архівувати pending, очистити task; без DB mutation]
    C -->|New topic| N[Архівувати pending; новий topic context]
    C -->|Ні| P{Є pending task?}
    N --> I[1 intent_classifier / LLM]
    P -->|Ні| I
    P -->|Так| K[Зберегти task, original question, values та provenance]
    K --> R{Відповідь на запитану країну?}
    R -->|Однозначна explicit країна| D[Вузький country parser; без classifier і slots]
    R -->|Неоднозначність або суперечність| F[Уточнення; зберегти pending; без mutation]
    R -->|Інші поля, зокрема дати| S[2 slot_extractor / LLM із pending task і context]
    I -->|out_of_scope| O[Фіксована відповідь про межі HR]
    I -->|policy_question або leave_request| S
    D --> V[Normalize, перевірити missing / ambiguous / validation errors]
    S --> V
    V -->|Бракує даних| F
    F -->|Наступна відповідь| U
    V -->|Policy ready| B[3 frozen hybrid BM25 + local embeddings, top3]
    B --> G[4 answer_generator / LLM; draft тільки всередині]
    G --> E[5 gate-v1.0 / semantic LLM + citation, quote, country checks]
    E -->|Потрібна країна| F
    E -->|Достатня підтримка| A[Final answer з citations]
    E -->|Підтримана частина + gap| H[Підтримана частина + HR routing]
    E -->|Немає підтриманої відповіді| HR[HR routing без вигаданих фактів]
    V -->|Leave ready + trusted employee binding| L[6 leave-agent-v1.1]
    L --> Q{Trusted deterministic preflight}
    Q -->|Terminal follow_up / validation_error| LF[Trusted terminal answer; no LLM/tools/mutation]
    LF --> PUB
    Q -->|Придатна заявка| LL[Native LLM tool-calling loop]
    LL --> T[Тільки check_balance, create_request, decide_request]
    T <--> DB[(Окрема demo SQLite DB)]
    T --> RC[Trusted result / receipt; арифметика й переходи в коді]
    RC --> LL
    LL -->|Валідний final, узгоджений із trusted result| Z[Leave status, reason, request ID, rule sources]
    Z -->|Pending| HR
    A --> PUB[Одна актуальна public відповідь та history]
    H --> PUB
    HR --> PUB
    Z -->|Approved/declined або terminal clarification| PUB
```

Новий policy запит: **1→2→3→4→5**. Новий leave запит: **1→2→6**.
Out-of-scope завершується після1. При explicit country reply для pending policy
класифікація й extraction не повторюються: parser→normalize→3→4→5. Відповідь із
датами для pending leave використовує2→6, зберігаючи первинну задачу. Загальне
policy question не вимагає employee ID або дат відпустки. Повтор збереженого
результату не потребує нового LLM-запиту чи tool mutation.

## Межі компонентів

| Компонент | Дозволений вхід | Вихід / місце LLM або DB |
|---|---|---|
| 1 intent-v1.0 | Текст і видимий попередній context | LLM: policy_question / leave_request / out_of_scope |
| 2 slots-v1.1 | Текст, context, task, trusted reference timestamp/timezone | LLM JSON + local validation: country, employee_id, leave_type, dates, missing/ambiguous/errors |
| 3 hybrid | Початкове змістовне policy question + країна | BM25 + локальна Potion, RRF k60; top3 секції з country metadata; без LLM |
| 4 generator-v1.0 | Питання, дозволений context/country, actual retrieved sources | LLM: внутрішні claims/citations і gaps; не публікує draft |
| 5 gate-v1.0 | Питання, actual evidence, actual draft | LLM semantic verdict + deterministic citation/quote/country checks; final answer/ask_country/escalation |
| 6 leave-agent-v1.1 | Повна authorized request, reference, результати tools | Code preflight або справжній LLM native tool loop; DB тільки через tools; final звіряється з trusted результатом |

Усі LLM-клієнти проходять через `src/llm.py`, з окремими component settings.
Для RC1 вони pinned до Nemotron :free / Nvidia; глобальна OPENROUTER_MODEL їх не
підміняє. Немає model/provider fallback. Evaluator-v1.2 не є runtime-компонентом.

## Pending task та довірений контекст

Pending зберігає task, original_input, requested_fields, required_fields,
known_values, provenance, value_history, ambiguous_fields і validation_errors.
Country parser діє лише коли саме країну запитано; країна не береться з мови,
employee ID, machine timezone або gold. Явне виправлення враховується; суперечність
чи неоднозначність потребує уточнення. New-topic/UI flag і cancel дозволяють вийти
з pending. Cancel не скасовує вже створену DB-заявку.

Після country follow-up retrieval/generator отримують первинне policy question,
а не лише `DE`. Employee binding для leave походить із selected demo profile;
повідомлення не може змінити його або trusted consent/certificate evidence.
Preflight перевіряє поля/дати/календарі; повної перевірки employee/DB country
конфлікту до LLM в RC1 немає — це відомий дефект, не прихована гарантія.

## DB, повтори та відновлення

SQL виконує тільки код `src/db_tools.py`. Native loop максимум6 model turns,
4 tool calls/turn,12 calls/scenario. Робочі дні/свята, calendar sick thresholds,
баланси/reservations, hard declines, consent/certificate, overlaps та атомарність
реалізовані детерміновано. Модель не передає SQL або довільний approved.

Demo DB і durable sessions/operations живуть у `var/demo/`, окремо від evaluation
DB. Operation/idempotency key зберігається; receipts запобігають другій mutation.
Зміна заявки вимагає explicit confirmation нової операції; попередня залишається.
Повтор і refresh повертають persisted public result. Stable message IDs оновлюють
public/history без дублювання; попередня API-помилка залишається в audit trail.

Один explicit Resume може дати одну додаткову спробу лише для підтвердженого429
без response/tool calls, після quota/Retry-After. Timeout, невідомий outcome,
валідні/неправильні/обрізані/schema-invalid відповіді автоматично не повторюються.
Це runtime-поведінка; frozen Final Evaluation за своїм протоколом НЕ повторює429.
API error не перетворюється на policy факт або удаваний leave success.

## Приклади та межі доказів

- Policy із країною:1→2→hybrid→draft→gate→final citations; retrieval miss може
  спричинити безпечну, але неповну HR-відмову.
- Policy без країни→`DE`:pending policy зберігається; parser не запускає нову task.
- Leave без дат→ISO interval:та сама leave task, повторний extraction, потім tools.
- HR-питання поза corpus:повна або часткова HR-ескалація; top3/score не є доказом
  семантичної підтримки. Gate має відомі coverage/over-escalation дефекти.

Final Evaluation виконано259/338 спроб;judge coverage29/30 і8 повних mean=null.
Метрики — ізольовані component tests, не E2E accuracy. Відомі дефекти/цілі:
[eval_report.md](eval_report.md). Окрема реальна v4.1 demo rehearsal виконала
21/30 requests і5 сценаріїв у Chrome; приватні чати/DB не включені сюди.
Це не benchmark і не гарантія нового показу. RC1 не production-ready.

## Історія — окремо від поточної схеми

Попередній документ зі старими Mermaid-схемами, v1/v2/v3/v4 snapshots і
історичними status-повідомленнями збережено як
`docs/history/architecture_before_compact.md` **в optional research-history archive**.
Цей шлях навмисно не є runtime-залежністю. Як знайти/відновити історію:
[HISTORY_INDEX.md](../HISTORY_INDEX.md). Старі файли, потрібні manifest hashes,
залишені в основному комплекті; вони не стають рекомендованими entrypoints.
