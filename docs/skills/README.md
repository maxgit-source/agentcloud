# Skills de AgentCloud

## Qué son las skills en este proyecto
En AgentCloud, una *skill* es una capacidad funcional del agente que transforma un tipo de intención en una salida verificable (ej. chat contextual, análisis de imágenes, ejecución de tareas).

## Rol dentro del sistema
Las skills encapsulan comportamiento especializado y permiten:
- desacoplar intención de usuario de implementación técnica,
- habilitar evolución incremental,
- controlar reglas, validaciones y límites por capacidad.

## Skills documentadas
- [`chat-skill.md`](./chat-skill.md)
- [`text-processing-skill.md`](./text-processing-skill.md)
- [`image-analysis-skill.md`](./image-analysis-skill.md)
- [`task-execution-skill.md`](./task-execution-skill.md)

## Convenciones
- Nombre de archivo en kebab-case.
- Cada skill documenta propósito, entradas/salidas, flujo, reglas, casos límite y criterios de aceptación.
- Cuando una parte no esté implementada aún, se marca como **inferencia técnica razonable**.

## Relación skills ↔ API ↔ módulos
- API REST recibe solicitud.
- `AgentService` traduce a gRPC.
- Servidor Python enruta a skill correspondiente.
- Skill ejecuta lógica y devuelve resultado estructurado.
