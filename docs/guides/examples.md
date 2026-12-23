# Примеры

Все примеры рассчитаны на локальный запуск (`http://localhost:5005`).

## cURL

### `POST /file/`

```bash
cat > objects.csv <<'EOF'
cadastral_number
77:01:0001001:100
50:20:0010203:45
EOF

curl -X POST "http://localhost:5005/file/" \
  -F "file=@objects.csv"
```

### `GET /getInfoForOneCad/{cad_num}`

```bash
curl "http://localhost:5005/getInfoForOneCad/77:01:0001001:100"
```

### `GET /searchObjectCadastrByAddress/{address}`

Адрес нужно закодировать в URL. Пример для `Москва Тверская 1`:

```bash
curl "http://localhost:5005/searchObjectCadastrByAddress/%D0%9C%D0%BE%D1%81%D0%BA%D0%B2%D0%B0%20%D0%A2%D0%B2%D0%B5%D1%80%D1%81%D0%BA%D0%B0%D1%8F%201"
```

### `GET /getInfoNspd/{cadastral}`

```bash
curl "http://localhost:5005/getInfoNspd/77:01:0001001:100"
```

### `GET /getPomNspd/{object_id}`

```bash
curl "http://localhost:5005/getPomNspd/1234567"
```

## Python (`requests`)

```python
from urllib.parse import quote

import requests

BASE = "http://localhost:5005"

# POST /file/
with open("objects.csv", "rb") as f:
    r = requests.post(f"{BASE}/file/", files={"file": f})
r.raise_for_status()
for item in r.json()["content"]:
    print(item["uuid"], item["cadastral_number"], item["filename"])

# GET /getInfoForOneCad/{cad_num}
r = requests.get(f"{BASE}/getInfoForOneCad/77:01:0001001:100")
print(r.json()["content"][0]["rr_info"])

# GET /searchObjectCadastrByAddress/{address}  (сырой JSON)
address = quote("Москва Тверская 1")
r = requests.get(f"{BASE}/searchObjectCadastrByAddress/{address}")
print(r.json())

# GET /getInfoNspd/{cadastral}
r = requests.get(f"{BASE}/getInfoNspd/77:01:0001001:100")
print(r.json()["content"])

# GET /getPomNspd/{object_id}
r = requests.get(f"{BASE}/getPomNspd/1234567")
print(r.json()["content"])
```

## Java (`RestTemplate`)

Интеграция «как есть» из оригинального Java-клиента:

```java
public void ApiwithFile(String filepath) {
    initMapReasonsToStop();
    RestTemplate restTemplate = new RestTemplate();
    FileSystemResource file = new FileSystemResource(filepath);
    HttpHeaders headers = new HttpHeaders();
    headers.setContentType(MediaType.MULTIPART_FORM_DATA);
    MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
    body.add("file", file);
    HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

    ResponseEntity<String> response = null;
    try {
        log.info("Start API getting ownership");
        response = restTemplate.postForEntity("http://0.0.0.0:5005/file/", requestEntity, String.class);
        parseData(response.getBody());
        log.info("End API getting ownership");
    } catch (Exception e) {
        log.error("API ownership ERROR: ", e.getMessage());
        mapReasonsToStop.put(ReasonToStop.EXCEPTION, true);
        throw new RestClientException(e.getMessage());
    }
}
```

**Обратите внимание**: в Java-клиенте тело ответа читается как `String`, а дальше парсится `parseData`. Это сырая JSON-строка `{"content": [...]}` — её нужно парсить как JSON, а не как строку `content`.

## Что проверить при `500`

См. раздел [FAQ](../faq.md). Быстрая проверка:

1. Существуют ли `models/pred.keras` и `user-agents.csv` в рабочей директории процесса uvicorn.
2. Есть ли в CSV колонка `cadastral_number` и разделитель `;`.
3. Смотрели ли `app.log` в CWD — там пишется `logging` из `parse_lk.py`.