# UI Workflows

## 1. Purpose

Este documento describe los workflows principales de AgentCloud UI. Un workflow es una secuencia completa de trabajo que combina usuario, interfaz, memoria, herramientas, proveedor de IA y salida final.

La meta de esta documentacion es definir como se mueve el usuario entre Terminal, App y DesidInf sin friccion.

## 2. Workflow Families

Hay seis familias principales:

1. Research-first workflow.
2. Code-first workflow.
3. Design-first workflow.
4. App creation workflow.
5. Workflow automation workflow.
6. Learn-and-return workflow.

## 3. Research-First Workflow

Este flujo empieza en Terminal y puede terminar en App.

### 3.1 Goal

Investigar un tema complejo, consolidar conocimiento y despues usarlo para implementacion o diseno.

### 3.2 Steps

```text
1. User opens Terminal.
2. User asks for deep research.
3. Agent searches web and docs.
4. Agent stores findings in Knowledge Base.
5. Agent summarizes findings.
6. User opens App if result must become UI.
7. App loads the same session context.
8. DesidInf uses research output as design input.
```

### 3.3 Example

```text
Terminal:
> Investiga dashboards para observabilidad orientados a SRE con visual estilo dark.

Agent:
- investiga patrones,
- encuentra layouts,
- identifica widgets comunes,
- guarda resultados.

App:
"Crear dashboard visual a partir de la investigacion actual"
```

### 3.4 Expected Output

- resumen tecnico,
- fuentes guardadas,
- componentes sugeridos,
- prompt listo para DesidInf.

## 4. Code-First Workflow

### 4.1 Goal

Resolver tareas de programacion avanzada con Terminal y usar App solo cuando se necesita inspeccion visual.

### 4.2 Steps

```text
1. User opens Terminal.
2. User asks for code generation, refactor or debugging.
3. Agent reads project state.
4. Agent reasons and edits code.
5. Agent runs validation steps.
6. If UI output matters, agent opens App preview.
```

### 4.3 Example

```text
Terminal:
> Refactoriza el router de la app y luego abre preview.

System:
- analiza codigo,
- propone cambios,
- ejecuta test,
- abre App en el proyecto activo.
```

## 5. Design-First Workflow

### 5.1 Goal

Crear una experiencia visual rica y luego aterrizarla a codigo real.

### 5.2 Steps

```text
1. User opens App.
2. User enters a narrative prompt.
3. DesidInf parses aesthetic intent.
4. Agent generates layout, styles and animation system.
5. Preview loads.
6. User refines visually.
7. Terminal can be opened for implementation detail.
```

### 5.3 Narrative Example

```text
"Quiero una home para una startup de agentes de IA con secciones cinematicas,
tipografia fuerte, tarjetas con profundidad, animaciones de entrada y fondo con
comportamiento de luz suave."
```

### 5.4 Expected Output

- estructura de pagina,
- sistema de color,
- animaciones,
- componentes,
- codigo ejecutable.

## 6. App Creation Workflow

### 6.1 Goal

Crear una app completa desde cero.

### 6.2 Steps

```text
1. Create project.
2. Select target: web, mobile-web, mobile, desktop.
3. Define domain: SaaS, dashboard, social, docs, ecommerce.
4. Choose visual direction.
5. Generate shell.
6. Generate routes.
7. Generate design system.
8. Connect backend or mock workflows.
9. Validate in preview.
10. Deploy.
```

### 6.3 Example

```text
App:
Create new project -> "Personal finance mobile web app"

Agent:
- genera tabs,
- genera overview screen,
- genera transactions feed,
- genera charts,
- prepara responsive states.
```

## 7. Workflow Automation Workflow

### 7.1 Goal

Permitir que el agente disene y ejecute workflows completos.

### 7.2 Example Use Cases

- "investiga 5 competidores y crea una landing superior",
- "genera mockups, luego codigo, luego assets",
- "crea app, testea preview y prepara deploy",
- "analiza un repo, mejora la UI y documenta cambios".

### 7.3 Internal Workflow Graph

```json
{
  "workflow_id": "wf_01H...",
  "nodes": [
    {"id": "n1", "type": "research"},
    {"id": "n2", "type": "design_generation"},
    {"id": "n3", "type": "asset_generation"},
    {"id": "n4", "type": "preview_validation"}
  ],
  "edges": [
    ["n1", "n2"],
    ["n2", "n3"],
    ["n3", "n4"]
  ]
}
```

## 8. Learn-and-Return Workflow

### 8.1 Goal

Aprender de material del usuario y aplicar ese aprendizaje en tareas futuras.

### 8.2 Steps

```text
1. User provides docs, files or examples.
2. Agent ingests and stores them.
3. Agent extracts reusable patterns.
4. Preferences and domain context are updated.
5. Future requests automatically reuse this memory.
```

### 8.3 Example

```text
User:
"Aprende este sistema de diseno y luego usalo en todas las pantallas nuevas."

Agent:
- lee tokens visuales,
- extrae tipografia,
- extrae spacing,
- extrae animacion y tono,
- lo aplica despues en App y DesidInf.
```

## 9. Surface Switching Workflow

### 9.1 Terminal -> App

Casos comunes:

- investigacion a prototipo,
- codigo a preview,
- estructura a presentacion,
- backend a demo visual.

Trigger examples:

- `/open app`
- `Open preview`
- `Generate visual version`

### 9.2 App -> Terminal

Casos comunes:

- preview a debugging,
- visual a implementation detail,
- workflow visual a task automation,
- app generation a test execution.

Trigger examples:

- `/open terminal`
- `Inspect code`
- `Run validation`

## 10. Workflow States

Todo workflow puede estar en uno de estos estados:

- `draft`
- `running`
- `waiting_user_input`
- `failed`
- `completed`
- `archived`

## 11. Workflow Artifacts

Cada workflow puede producir artefactos.

| Workflow | Artifacts |
|---------|-----------|
| Research | notes, sources, summaries |
| Code | patches, tests, logs |
| Design | layouts, css, assets, screenshots |
| App | routes, components, preview links |
| Learning | indexed docs, extracted preferences |

## 12. Recovery Rules

Si un workflow falla:

1. el contexto debe sobrevivir,
2. los artefactos parciales deben quedar disponibles,
3. debe ofrecerse resume,
4. debe marcarse el punto exacto de fallo.

Ejemplo:

```text
Workflow failed at step 4/7: asset generation
Available artifacts:
- research summary
- layout code
- base animations
Suggested next actions:
1. Retry asset generation
2. Continue without external images
3. Switch provider
```

## 13. Acceptance Criteria

- Cada workflow tiene inicio, progreso, artefactos y cierre claros.
- El usuario puede pausar y retomar.
- El cambio de superficie no rompe el flujo.
- El historial conserva el workflow completo.
