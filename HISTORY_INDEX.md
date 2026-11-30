# Optional research history

**Рекомендований для здачі:** `nordlight-rc1-compact.tar.gz`.
**Необов’язкова історія:** `nordlight-rc1-research-history.tar.gz` поруч із ним.
Оригінальний повний `nordlight-rc1-submission.tar.gz` збережений як резерв,
SHA256 `78dcd47863ba50da71033e43be03333f3fc09acd9c2ebecf872f70a7c8cda10d`.
Його не вкладено в компактний архів або history archive.

Історія містить проміжні resume snapshots/quotas, старі smoke та діагностику,
відхилений gate replay, попередні reports/README й стару architecture.md.
Вона не потрібна для запуску app_v4_1 або перевірки основних фінальних метрик.
Головні dev-докази, evaluator controls/ancestry, baseline trace, потрібний unit tests,
та повний final checkpoint з30 DB залишені в compact.

Деякі історичні `.py`, prompts, старі app/CLI й manifests також залишені в compact:
111 файлів фіксує RC1 release; активний manifest має додаткові hash references.
Не видаляйте їх лише за назвою версії. Єдиний canonical frozen_source.tar.gz
(111 зафіксованих файлів, не весь проєкт) залишено для перевірки його SHA256 із
release_manifest. Немає вкладеної копії всього проєкту. Невеликий classifier
frozen_source subset також потрібен як provenance оціненої конфігурації.

## Перегляд і відновлення історичних посилань

```sh
tar -xzf nordlight-rc1-research-history.tar.gz
```

Отримаєте `nordlight-rc1-research-history/` зі збереженими оригінальними
відносними шляхами. Повний перелік — `HISTORY_MANIFEST.json` в архіві та поруч.
Наприклад, стара схема: `docs/history/architecture_before_compact.md` у history root.

Якщо потрібен точний старий шлях для історичного offline script, можна відновити
лише відсутні файли, **не перезаписуючи поточні**:

```sh
cp -an nordlight-rc1-research-history/. nordlight-rc1/
```

Історичні scripts/results не слід поновлювати через API чи використовувати для
заміни невдалих test-кейсів. Посилання на проміжні snapshots у CRISP-DM/eval_report
є історичними; їх відсутність у compact явно задокументована цим індексом.
Private `var/`, ключі, чати та demo DB не передаються в жодному архіві.
