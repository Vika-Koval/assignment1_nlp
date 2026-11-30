# Демонстрація app_v4_1.py — очікування, не гарантія

Це сценарій **майбутнього ручного показу**, не новий smoke/E2E test і не
звіт про вже виконані запити. Під час підготовки цього документа API не викликали.
LLM може помилитися; pinned endpoint/квота можуть бути недоступними.
Якщо результат відрізняється, покажіть фактичний результат і відомий дефект;
не приховуйте невдалий крок повторними генераціями або підстановкою gold.

## Підготовка

1. Скористайтеся точними командами встановлення й запуску з [README](../README.md).
   Рекомендований entrypoint — лише `app_v4_1.py`. Використовуйте власний
   дозволений ключ у локальному `.env`, не демонструйте редактор цього файла.
2. `python3.11 -m src.app_cli_v4_1 --init-db` створює demo DB, але **не скидає**
   вже створені заявки. Для чистого показу використовуйте нову розпаковану копію
   архіву з порожнім `var/`. Не видаляйте чужу/поточну DB і не відкривайте test DB.
3. Браузер: `http://127.0.0.1:8501`. Для кожного незалежного кроку оберіть
   профіль і натисніть **Start separate employee session**. Самого вибору в selectbox
   недостатньо. Для продовження уточнення зберігайте ту саму сесію.
4. Дати нижче придатні, якщо показ відбувається **до 2027-06-14** на чистій DB.
   Інакше оберіть майбутні робочі дні у компанійних календарях 2026–2027,
   перевіривши свята/баланси/перетини. Поза цим діапазоном календарів очікуйте
   блокер/уточнення; не змінюйте дату машини чи заморожені правила заради показу.

## Кроки

| Крок | Профіль і введення | Очікувана поведінка та що показати |
|---|---|---|
| Policy question | Нова DE-сесія: `How many annual leave days does Nordlight provide in DE?` | Відповідь про30 working days, citations та текст відповідних секцій. Draft не видно. При retrieval/API проблемі може бути HR/error замість повної відповіді. |
| Уточнення країни | **Ще одна нова DE-сесія**, без попереднього контексту: `How many annual leave days do I get?`; якщо запитано країну: `DE` | Очікується запит країни, потім продовження початкового policy question; коротке `DE` не має ставати новою leave task. Країна походить із відповіді користувача, не профілю/ID. Фінальна policy-відповідь не гарантована через retrieval/model defects. |
| Leave з відсутніми датами | Нова DE-сесія: `Please request annual leave in DE for me.`; після уточнення: `2027-06-14 through 2027-06-16` | Очікується уточнення дат, та сама заявка, trusted employee binding. За чистої DB і правильних викликів — approved, reason, request ID,3 робочі дні у2027; used annual+3, reserved без змін. Саме заповнення slots не означає approval. |
| Повтор тієї самої операції | **У цій самій DE-сесії**: натисніть **Show the same leave result again**, потім оновіть сторінку, зберігши URL/session. Для повторного submit використайте точно останній незмінений текст, не нову заявку. | Очікується той самий request ID/status, одна business request і незмінний used/reserved порівняно зі станом після першого завершення. Кнопка repeat використовує збережений результат. Не натискайте Confirm a new leave request і не створюйте нову сесію для перевірки repeat. |
| Pending | Нова PL-сесія: `Please request unpaid leave in PL from 2027-07-12 to 2027-07-13 for me.` | За чистої DB немає trusted manager consent: очікується pending / manager_consent_unknown, request ID, reserved unpaid+2, used без змін. Видно HR follow-up, але повідомлення HR не надсилається. Текст «менеджер погодив» не є DB evidence. |

Фіксуйте фактичні результати як observed/not verified, а не автоматичні passed.
Не продовжуйте live-показ на платній/іншій моделі як fallback. При API error
покажіть чесний blocker; не повідомляйте про створення заявки без receipt.

## Перевірка repeat без додаткових генерацій

UI показує request ID, але не весь баланс. До й після repeat можна прочитати
**власну demo DB** у read-only режимі. Ця команда не викликає LLM, не пише SQL
і не відкриває evaluation DB; її вивід — технічна перевірка поза звичайним чатом.

```sh
python3.11 - <<'PY'
from pathlib import Path
import sqlite3
path = Path('var/demo/nordlight-demo.sqlite').resolve()
with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as db:
    print('Requests:', db.execute('SELECT employee_id,request_id,status FROM requests ORDER BY employee_id,request_id').fetchall())
    print('2027 balances:', db.execute("SELECT employee_id,leave_type,used,reserved FROM balances WHERE year='2027' ORDER BY employee_id,leave_type").fetchall())
PY
```

Порівняйте request ID, кількість рядків та used/reserved. Не називайте repeat
перевіреним лише тому, що в чаті повторився однаковий текст. Не передавайте
створені `var/` і `.env` разом із матеріалами для здачі.
