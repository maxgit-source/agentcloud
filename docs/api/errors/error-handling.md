# Estrategia de manejo de errores

## Estado actual
Errores capturados genéricamente y devueltos como `success=false`.

## Estado objetivo
Respuesta estandarizada:
```json
{"success": false, "error": {"code":"AGENT_UPSTREAM_TIMEOUT","message":"...","trace_id":"...","hint":"retry"}}
```

Mapeo sugerido:
- gRPC `DEADLINE_EXCEEDED` -> HTTP 504
- gRPC `UNAVAILABLE` -> HTTP 503
- validación -> HTTP 400
- no autorizado -> HTTP 401/403
