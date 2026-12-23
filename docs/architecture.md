# Архитектура

Сервис — один процесс FastAPI (`API:app`), запускаемый через `uvicorn`. Внутри два независимых модуля-интеграции: `parse_lk.py` (ЛК Росреестра) и `nspd.py` (НСПД). Хранилища нет: каждый запрос обслуживается запросами к внешним API.

## Компоненты

- **`API.py`** — точка входа, объявляет 5 роутов, оборачивает результат в `{"content": ...}`.
- **`parse_lk.py`** — работа с `lk.rosreestr.ru`:
  - `captcha_solve()` — скачивает `captcha.png` и распознаёт её моделью `models/pred.keras` (без промежуточного OpenCV-препроцессинга);
  - `work(cad_num)` — выбирает случайный User-Agent, решает капчу, применяет нормализацию номера (см. [Кадастровый номер](guides/cadastral-number.md)), отправляет `POST /account-back/on`, возвращает `(uuid, raw_json)`;
  - `get_info(response_data)` — парсит ответ ЛК и превращает в структуру `{"elements": [...]}`;
  - `main(file)` — читает CSV, прогоняет все `cadastral_number` через `work` + `get_info`;
  - `search_one_cad(cad_num)` — то же для одного номера;
  - `search_cadastr_by_address(address)` — `GET /account-back/address/search`.
- **`nspd.py`** — работа с `nspd.gov.ru`: `get_info(cadastral)` (`search/cadastralPrice`) и `get_pom(object_id)` (`tab-group-data`).

## Поток данных

```mermaidflowchart TD
    client[Клиент] -->|POST /file/| api[FastAPI API:app]
    client -->|GET /getInfoForOneCad/{cad_num}| api
    client -->|GET /searchObjectCadastrByAddress/{address}| api
    client -->|GET /getInfoNspd/{cadastral}| api
    client -->|GET /getPomNspd/{object_id}| api

    api -->|main / search_one_cad| parse_lk[parse_lk.py]
    api -->|search_cadastr_by_address| parse_lk
    api -->|get_info / get_pom| nspd[nspd.py]

    parse_lk -->|load_model на импорте| model[(models/pred.keras)]
    parse_lk -->|captcha_solve: GET /account-back/captcha.png| lk[lk.rosreestr.ru]
    parse_lk -->|work: POST /account-back/on| lk
    parse_lk -->|search_cadastr_by_address: GET /account-back/address/search| lk

    nspd -->|GET search/cadastralPrice| nspdgov[nspd.gov.ru]
    nspd -->|GET tab-group-data| nspdgov
```

## Что происходит при `POST /file/`

1. `API.py` принимает `UploadFile`, передаёт в `main()`.
2. `main()` читает CSV через `pandas.read_csv(file.file, sep=';')`, берёт колонку `cadastral_number`.
3. Для каждой строки последовательно:
   1. `work(cad_num)` — генерирует `uuid4`, выбирает случайный User-Agent, решает капчу, нормализует номер, отправляет `POST /account-back/on`.
   2. `get_info(raw_json)` — парсит ответ и собирает `elements[]`.
4. Результат — список кортежей `(uuid, filename, cad_num, rr_info)`; каждый кортеж превращается в словарь `{uuid, filename, cadastral_number, rr_info}`.
5. Отдаётся `{"content": [...]}`.

Ограничения по конкурентности, ретраям и ошибкам — в [FAQ](faq.md).