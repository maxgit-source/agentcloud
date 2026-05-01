# Módulo REST Gateway (Java)

## Propósito
Exponer `/api/v1/agent/*` como fachada del producto.

## Componentes
- `AgentController`: rutas HTTP.
- `AgentRequest`/`AgentResponse`: DTOs.
- `AgentService`: delegación a gRPC.

## Reglas
- Validar entrada antes de invocar gRPC.
- Mapear errores técnicos a códigos HTTP semánticos.
- Registrar `trace_id` por solicitud.

## Criterios de aceptación
- Contratos documentados y testeables.
- Fallos de upstream visibles para cliente con código correcto.
