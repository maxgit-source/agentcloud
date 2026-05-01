# API de AgentCloud

## Propósito
Esta carpeta documenta la API del sistema AgentCloud en dos planos:
1. **API REST (Java Spring Boot)** para clientes/UX externos.
2. **API gRPC (Python Gemini Agent)** para la comunicación interna backend↔agente.

La documentación prioriza **implementabilidad**, **trazabilidad** y **consistencia** con la visión del proyecto descrita en `README.md` y en los documentos estratégicos de `docs/`.

## Objetivos que cubre la API
- Exponer operaciones de chat, texto, imagen, tareas y health de forma estable.
- Encapsular orquestación multimodal sin acoplar al cliente al proveedor de IA.
- Estandarizar contratos de request/response y manejo de errores.
- Facilitar observabilidad, seguridad y evolución de versiones.

## Organización de la documentación
- [`overview/`](./overview/README.md): propósito, arquitectura API y principios de diseño.
- [`modules/`](./modules/README.md): módulos lógicos (gateway REST, cliente gRPC, servicio Python).
- [`endpoints/`](./endpoints/README.md): especificación detallada por endpoint.
- [`schemas/`](./schemas/README.md): entidades y contratos de datos.
- [`authentication/`](./authentication/README.md): autenticación/autorización actual y objetivo.
- [`errors/`](./errors/README.md): taxonomía y estrategias de error.
- [`workflows/`](./workflows/README.md): flujos de extremo a extremo.
- [`integrations/`](./integrations/README.md): dependencias externas y su contrato operativo.
- [`examples/`](./examples/README.md): ejemplos completos de consumo.
- [`testing/`](./testing/README.md): estrategia de pruebas API.
- [`versioning/`](./versioning/README.md): estrategia de versionado y compatibilidad.

## Recomendación de lectura
1. `overview/purpose.md`
2. `overview/architecture.md`
3. `schemas/request-response-models.md`
4. `endpoints/agent-rest.md`
5. `endpoints/gemini-grpc.md`
6. `errors/error-handling.md`
7. `workflows/chat-flow.md`

## Estado de madurez de la documentación
- **Actual:** diseño + estado real de código (abril/mayo 2026).
- **Cobertura:** alta en contratos y flujos principales.
- **Pendientes:** autenticación robusta, códigos de error estandarizados, versionado formal gRPC.

## Cómo contribuir
- Mantener nombres en kebab-case.
- Incluir contexto funcional, validaciones y casos límite.
- Marcar explícitamente cualquier punto no implementado como **inferencia técnica razonable**.
- Añadir enlaces relativos entre documentos relacionados.
