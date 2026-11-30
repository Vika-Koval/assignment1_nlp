# Передача компактного RC1

Передайте **один рекомендований архів** `nordlight-rc1-compact.tar.gz` і SHA256.
Розпакуйте його; головна інструкція — README, UI — app_v4_1.py.
`COMPACT_MANIFEST.json` містить файли, hashes і причини збереження; результат
офлайн-перевірок — `COMPACT_CHECKS.json`. Повний submission збережений як резерв,
optional research-history окремий, не вкладений у compact. Див. HISTORY_INDEX.md.

Немає `.env`, ключів, `var/`, приватних сесій/demo DB, кешів, dependencies або
model weights. Evaluation SQLite fixtures/receipts — окремі вигадані докази метрик,
а не runtime-дані UI. Модель і залежності встановлюються за pinned README командами.
Для UI на новій машині створіть власний `.env` з порожнього `.env.example`.

Після розпакування перевірте без API:

```sh
python3.11 scripts/verify_compact_submission.py
```

Після встановлення залежностей можна виконати локальні unit tests за README.
Evaluation закрите; не видаляйте checkpoints і не запускайте нові API/test прогони
для покращення цифр. Scoring, prompts, runtime і дані незмінні. RC1 не production-ready;
component metrics не E2E accuracy. Поточна схема — docs/architecture.md; стара — optional history.
