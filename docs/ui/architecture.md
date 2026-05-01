# UI Architecture

## 1. Purpose

Este documento define la arquitectura tecnica de la UI de AgentCloud. La UI no es solo una capa visual encima del agente: es un sistema de ejecucion dual que comparte memoria, historial, proveedores de IA, herramientas, sesiones y estado de proyecto entre Terminal y App.

El objetivo principal es permitir que un mismo usuario pueda:

- iniciar una investigacion profunda en Terminal,
- continuarla en la App con representacion visual,
- generar una interfaz avanzada con DesidInf,
- volver a Terminal para depurar, refactorizar o automatizar,
- mantener el mismo contexto sin perder continuidad.

## 2. Architecture Goals

La arquitectura de UI se disena con seis objetivos:

1. Continuidad de contexto entre interfaces.
2. Separacion clara entre presentacion, estado y motor cognitivo.
3. Baja friccion para cambiar de Terminal a App y viceversa.
4. Persistencia fuerte de memoria, historial y preferencias.
5. Render visual rico para app/web/mobile.
6. Escalabilidad para plugins, integraciones y nuevos modos.

## 3. Top Level Architecture

```text
User
 |
 +-- Terminal UI
 |    |
 |    +-- Command Parser
 |    +-- Session View
 |    +-- Code/Research Console
 |
 +-- App UI
      |
      +-- Workspace Shell
      +-- DesidInf Studio
      +-- Live Preview
      +-- Workflow Builder

Shared UI Runtime
 |
 +-- Session Manager
 +-- Context Bridge
 +-- Project State Store
 +-- Memory Loader
 +-- Provider Router
 +-- Tool Orchestrator

Agent Core
 |
 +-- LLM Providers
 +-- Browser Research
 +-- Knowledge Base
 +-- Continuous Learning
 +-- Simula Synthetic Data
```

## 4. UI Layers

### 4.1 Presentation Layer

La capa de presentacion cambia segun la interfaz:

- Terminal usa texto, paneles, resaltado sintactico y bloques estructurados.
- App usa layout visual, paneles, preview en vivo y herramientas de inspeccion.

Responsabilidades:

- mostrar estado actual,
- recibir input del usuario,
- visualizar progreso,
- presentar resultados,
- permitir navegacion por sesiones y proyectos.

No debe:

- decidir que proveedor usar,
- almacenar conocimiento directamente,
- ejecutar logica de aprendizaje,
- acoplarse a un modelo especifico.

### 4.2 Interaction Layer

La capa de interaccion unifica comandos, acciones y eventos.

Ejemplos:

- un comando `/research` en Terminal,
- un boton `Generate Layout` en App,
- un drag-and-drop de componente en DesidInf,
- un click sobre `Open in Terminal`.

Todo termina representado como una accion normalizada:

```json
{
  "action": "research.start",
  "source": "terminal",
  "payload": {
    "query": "state management in react compiler",
    "depth": "high"
  }
}
```

### 4.3 State Layer

La UI necesita varios tipos de estado.

#### Session State

- session_id
- user_id
- active_interface
- active_provider
- active_model
- current_mode

#### Workspace State

- open files
- selected component
- preview target
- active branch
- pending generation tasks

#### Memory State

- loaded memories
- pinned facts
- recalled projects
- user preferences currently applied

### 4.4 Runtime Layer

La runtime UI resuelve:

- enrutamiento de acciones,
- sincronizacion de estado,
- persistencia,
- recuperacion de sesiones,
- emision de eventos,
- notificaciones de tool execution.

### 4.5 Core Integration Layer

Esta capa es el puente con el agente.

Responsabilidades:

- transformar eventos de UI en tareas del agente,
- inyectar memoria relevante,
- seleccionar herramientas,
- traducir respuestas del agente a formatos renderizables,
- serializar resultados en historial y conocimiento.

## 5. Interface Routing

La UI no decide por tipo de pantalla sino por tipo de trabajo.

```text
Input
 |
 +-- Code-heavy, investigation-heavy, automation-heavy -> Terminal route
 |
 +-- Design-heavy, preview-heavy, app-heavy, workflow-heavy -> App route
 |
 +-- Mixed request -> Dual route
```

### 5.1 Terminal Route

Se activa cuando la tarea requiere:

- precision textual,
- razonamiento tecnico,
- cambios de codigo,
- investigacion avanzada,
- integracion con CLI,
- analisis de logs,
- review tecnico.

### 5.2 App Route

Se activa cuando la tarea requiere:

- preview visual,
- composicion UI,
- animaciones,
- generacion de landing page,
- modelado de experiencia mobile,
- integracion con generacion de imagen,
- control visual fino.

### 5.3 Dual Route

Se activa cuando la tarea combina ambas dimensiones.

Ejemplo:

1. App genera una landing con DesidInf.
2. Terminal ajusta performance, routing o backend.
3. App vuelve a mostrar preview.

## 6. Shared Session Model

La sesion debe ser unica, aunque existan dos superficies de uso.

```json
{
  "session_id": "sess_01H...",
  "user_id": "usr_01H...",
  "created_at": "2026-05-01T12:00:00Z",
  "active_surface": "app",
  "active_project_id": "proj_01H...",
  "provider_state": {
    "preferred": "gemini",
    "fallback": ["claude", "openai"]
  },
  "memory_state": {
    "loaded_topics": ["react", "animation", "design-system"],
    "pinned_items": ["user prefers deep visual output"]
  }
}
```

## 7. Project Model

Todo en la App y parte de la Terminal gira alrededor de proyectos.

```json
{
  "project_id": "proj_01H...",
  "name": "agentcloud-landing",
  "type": "web-app",
  "targets": ["web", "mobile-web"],
  "ui_mode": "desidinf",
  "created_from": "narrative-prompt",
  "main_entry": "src/app/page.tsx",
  "preview": {
    "device": "desktop",
    "theme": "dark",
    "animation_level": "high"
  }
}
```

## 8. Event Model

La UI usa eventos para desacoplar paneles y runtime.

Eventos clave:

- `session.started`
- `session.switched_surface`
- `memory.loaded`
- `provider.changed`
- `desidinf.generation.started`
- `desidinf.generation.completed`
- `preview.reloaded`
- `workflow.executed`
- `terminal.command.finished`
- `app.project.saved`

Ejemplo:

```json
{
  "event": "desidinf.generation.completed",
  "timestamp": "2026-05-01T12:30:00Z",
  "payload": {
    "project_id": "proj_01H...",
    "files": ["src/app/page.tsx", "src/styles/hero.css"],
    "animation_count": 12,
    "preview_url": "http://localhost:3000"
  }
}
```

## 9. Persistence Strategy

La UI persiste cinco familias de datos.

### 9.1 Conversation Persistence

- prompts del usuario,
- respuestas del agente,
- fuente de la respuesta,
- tool outputs relevantes,
- decisiones de provider.

### 9.2 Workspace Persistence

- archivos abiertos,
- seleccion actual,
- layout de paneles,
- dispositivo de preview,
- zoom y viewport.

### 9.3 Memory Persistence

- temas cargados,
- resumenes previos,
- correcciones,
- preferencias detectadas.

### 9.4 Project Persistence

- arbol de archivos,
- configuracion de build,
- integraciones activas,
- assets generados.

### 9.5 Visual State Persistence

- componentes fijados,
- historial de versiones visuales,
- snapshots previos,
- estados de workflow.

## 10. Security Boundaries

La arquitectura UI debe evitar fugas de secretos.

Reglas:

1. API keys no se renderizan en UI.
2. Los logs de preview no muestran secrets.
3. Los prompts no deben incluir credenciales salvo consentimiento explicito.
4. La App no persiste tokens en archivos exportados.
5. Terminal y App deben usar redaction de variables sensibles.

## 11. Performance Strategy

### 11.1 Terminal

- respuestas parciales tempranas,
- render incremental de output largo,
- paginacion de historial,
- lazy load de memoria antigua.

### 11.2 App

- preview incremental,
- assets con cache,
- throttle de hot reload,
- generacion en segundo plano,
- re-render granular por panel.

## 12. Failure Handling

Escenarios esperados:

- provider principal falla,
- preview no levanta,
- browser integration falla,
- memoria no carga,
- proyecto entra en estado inconsistente.

Respuesta esperada:

1. mostrar fallo con contexto,
2. mantener la sesion,
3. ofrecer fallback,
4. permitir recovery sin reiniciar todo.

## 13. Roadmap

Fase 1:

- Terminal + App con contexto compartido.
- memoria comun.
- preview local.

Fase 2:

- workflow builder visual.
- snapshots de version visual.
- multi-provider routing por tarea.

Fase 3:

- colaboracion multiusuario.
- mobile companion app.
- sincronizacion cloud-device.

## 14. Acceptance Criteria

- El usuario puede cambiar de Terminal a App sin perder contexto.
- La App y Terminal leen la misma memoria relevante.
- DesidInf puede escribir archivos y reflejar preview.
- La UI persiste historial, preferencias y estado de proyecto.
- Los secretos se redactan y no quedan expuestos.
