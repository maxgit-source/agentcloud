# Estrategia de versionado

## REST
- Mantener `/api/v1` para cambios backward-compatible.
- Introducir `/api/v2` para breaking changes.

## gRPC/proto
- Evolución aditiva de campos.
- No reutilizar tags protobuf.
- Mantener compatibilidad binaria durante ventanas de migración.
