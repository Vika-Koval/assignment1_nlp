# Компактна поставка RC1

Рекомендований архів: **nordlight-rc1-compact.tar.gz**. Optional history не
потрібна для запуску v4.1 або головних metric checks. Повний submission збережено
резервом,оригінальна робоча папка не чистилася. Точні counts/sizes — зовнішній
compact_comparison.json;цей звіт не включає власний архів у payload.

Залишено111 frozen files,manifest hash/import/dynamic file dependencies,all4skills,
configs/prompts,policies/calendars/demo fixture code,8dev/test files,raworigin
provenance/licenses,primary dev/test results,30final DBs/receipts і old/new workflow
audits. Деякі versioned модулі/historical scripts обов'язкові для frozen hashes.
Єдиний frozen_source.tar.gz містить111 зафіксованих файлів і перевіряється за
release SHA256;це не повна вкладена копія проєкту. Малий classifier-source subset
потрібен для provenance,не active entrypoint.

В optional history:зайві проміжні resume snapshots,quota diagnostics,старіsmoke,
reports іпопередня architecture.md. Посилання зісторичного журналу відновлюються
заHISTORY_INDEX.md. Жодного manifest не переписано для скорочення.

Перевірки:149/149local tests;13runtime/evaluator imports;65local import edges;
поточніdocumentlinks;frozen RC1/test/amendment hashes;offline metrics match;
workflow20/30;judge29/30/meansnull. UI:CLIinitDB3profiles,0requests/receipts,
actual v4.1 AppTest без stubs і real Streamlit health200,0model/API calls.
Згенеровані stagingvar/cache файли видалені лише знової staging-копії.

Excluded:.env/credentialregistry/privatevar/sessions/browserprofiles/demoDBs,
cache/pyc/localdependencies/modelweights/tempfiles,full submission duplicate та
вкладені копії всьогопроєкту. Новийdemo DB не передається;UI створить свою.
Evaluation SQLite files — isolated fictional metric evidence.

RC1 не production-ready;component scores не E2E accuracy. Runtime,prompts,data,
rules,scoring іevaluationresults незмінні. NoAPI іnewModeling iteration.
