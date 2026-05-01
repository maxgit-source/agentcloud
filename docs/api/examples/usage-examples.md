# Ejemplos de uso

## cURL chat
```bash
curl -X POST http://localhost:8080/api/v1/agent/chat \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Hola","sessionId":"s1"}'
```

## cURL task
```bash
curl -X POST http://localhost:8080/api/v1/agent/task \
  -H 'Content-Type: application/json' \
  -d '{"task":"Genera checklist","context":{"team":"platform"}}'
```
