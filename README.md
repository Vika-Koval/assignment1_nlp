# Nordlight HR Assistant — compact RC1

Локальний демо HR-асистент для вигаданої компанії Nordlight (UA/PL/DE):
відповіді про політики з джерелами та обробка заявок на відпустку через SQLite.

## Запуск — Python 3.11

```sh
python3.11 -m pip install --target .local/runtime -r releases/nordlight-rc1-2026-11-14/requirements-installed.txt
export PYTHONPATH="$PWD/.local/runtime:$PWD"
python3.11 scripts/download_retriever_model.py --output .local/models/potion-base-8M
export NORDLIGHT_EMBEDDINGS_PATH="$PWD/.local/models/potion-base-8M"
```

Створіть `.env` за `.env.example` і вкажіть власний `OPENROUTER_API_KEY`.

```sh
python3.11 -m src.app_cli_v4_1 --init-db
python3.11 -m streamlit run app_v4_1.py --global.developmentMode false --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
```

Відкрийте http://127.0.0.1:8501. Оберіть demo-профіль і натисніть
**Start separate employee session**.

## Документація

[Архітектура](docs/architecture.md) · [Результати dev/test](docs/eval_report.md) ·
[Демо-сценарій](docs/demo_script.md) · [Підсумок проєкту](docs/submission_summary.md)

