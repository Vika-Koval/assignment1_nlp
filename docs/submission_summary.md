# Nordlight RC1 — підсумок для здачі

Реалізовано локальний HR Assistant для **вигаданої** Nordlight (UA/PL/DE):
intent classifier, slot extractor, hybrid BM25 + локальні embeddings,
генератор відповідей із citations, evidence gate/HR routing і справжній LLM
leave agent з SQLite tools. Доступні Streamlit `app_v4_1.py`, CLI,
багатокрокові уточнення, окрема demo DB, receipts та idempotency.
HR routing показує потребу звернення до HR; реальних повідомлень немає.

Final Evaluation виконано: **259/338 спроб**, два HTTP429 збережено,
неправильні відповіді й failed-сценарії не перегенеровувалися.
Цілі classifier (macro-F1=1.000), slots (F1=.986547) і router recall
для unsupported HR (5/5) виконані. Не досягнуто Recall@3 retriever
(.820<.85, N25), final correctness success (22/30<.80) та leave decision
accuracy (23/30<.95). Решта основних знаменників N30.

Coverage judge **29/30**: усі вісім повних середніх залишено `null`.
Повнота вимірювання й виконання плану — різні речі. Дані малі,
адаптовані/синтетичні; перевірка AI допоміжна, human review не проводився.
Same-model judge та відомі суперечності його пояснень обмежують висновки.
Exclusion-label diagnostic зупинено окремо від коректних Recall/MRR.

Відомі дефекти: retrieval misses; неповне покриття підпитань/зайві
ескалації; втрата дат та зайва ambiguity; trusted request ID/guard conflict;
деталізація reason при strict scoring; пропущені balance checks;
country/DB conflict, який preflight не перехоплює до LLM.
DB match29/30 не означає успіх агента: reason15/30, workflow20/30.
Legacy workflow14/30 збережено; остаточне джерело — corrected audit-v1.2.

Це **не production-ready** система й не репрезентативний E2E benchmark.
API-smoke був на v4; v4.1 має локальну перевірку native Resume/AppTest,
окремого API-smoke v4.1 не було. Deployment не розпочато.

- [Підсумковий звіт і dev/test](eval_report.md).
- [Сценарій майбутньої демонстрації](demo_script.md).
- [Комплект передачі та перевірка](handover.md).
- Фінальні машинні результати: `evals/results/final_test_rc1_2026-11-14/final_summary_workflow_v1_2.json`.

Підготовка до здачі не виконує API-прогонів і не змінює RC1 або scoring.

Для цієї компактної поставки: актуальна схема — architecture.md (pending v4.1),
історичні схеми — optional history. Згадка вище про межі v4.1 API-доказів стосується
моменту фіксації Final Evaluation. Пізніша окрема v4.1 rehearsal виконала21/30calls
і5 сценаріїв у Chrome; вона не benchmark і не змінює test-метрик. Її приватні
чати, DB і screenshots не включені. Повний submission збережено резервом.
