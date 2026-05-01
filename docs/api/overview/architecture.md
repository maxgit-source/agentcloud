# Arquitectura de API

## Diagrama textual
`Cliente HTTP -> Java Controller -> AgentService -> gRPC Stub -> Python gRPC Server -> Gemini + PostgreSQL`

## Componentes
1. **REST Gateway (Java)**
   - Expone endpoints HTTP.
   - Traduce payload REST a mensajes gRPC.
2. **Cliente gRPC (Java)**
   - `AgentService` crea `blockingStub` contra `GeminiAgentService`.
3. **Servidor gRPC (Python)**
   - Implementa operaciones de texto, imagen, tarea, chat y health.
4. **Persistencia**
   - Conversaciones guardadas desde Python.

## Riesgos actuales de arquitectura
- gRPC sin TLS (inseguro en redes no confiables).
- Manejo de errores homogéneo (HTTP 200 con `success=false`).
- DTO REST genérico con campos opcionales heterogéneos.

## Notas de consistencia
- `README.md` menciona endpoints y stack alineados con implementación.
- Existe diferencia entre intención de robustez y estado actual de validación/seguridad; se documenta como brecha técnica.
