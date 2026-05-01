# Skills de AgentCloud - Documentación Completa

## Propósito General

Este documento define el conjunto completo de skills especializadas para el agente AgentCloud. El agente está diseñado para ser un experto en programación con capacidades profundas en bases de datos, múltiples cerebros de IA, navegación web, generación de datos sintéticos, y aprendizaje continuo.

## Estructura de Skills

### 🗄️ Base de Datos (Database Expert)
Skills para diseño y operación de sistemas de datos:
- [`semantic-duality`](./database/semantic-duality.md) - Modelado de Dualidad Semántica
- [`hybrid-queries`](./database/hybrid-queries.md) - Orquestación de Consultas Híbridas
- [`lineage-anchoring`](./database/lineage-anchoring.md) - Gobierno de Linaje y Anclaje
- [`operationalization`](./database/operationalization.md) - Operacionalización Avanzada

### 💻 Programación (Programming Expert)
Skills para desarrollo de software avanzado:
- [`memory`](./programming/memory.md) - Modelos de Memoria y Gestión de Recursos
- [`concurrency`](./programming/concurrency.md) - Concurrencia y Paralelismo Avanzados
- [`types`](./programming/types.md) - Sistemas de Tipos y Abstracción
- [`metaprogramming`](./programming/metaprogramming.md) - Metaprogramación y Generación de Código
- [`performance`](./programming/performance.md) - Sistemas de Ejecución y Rendimiento
- [`ffi`](./programming/ffi.md) - Interoperabilidad y FFI
- [`security`](./programming/security.md) - Errores, Seguridad y Corrección
- [`languages`](./programming/languages.md) - Lenguajes Específicos

### 🏗️ Arquitectura (Architecture)
Skills para diseño de sistemas robustos:
- [`requirements`](./architecture/requirements.md) - Análisis de Requisitos y Especificación Formal
- [`evolutionary`](./architecture/evolutionary.md) - Arquitectura de Software Evolutiva
- [`orchestration`](./architecture/orchestration.md) - Orquestación de Sistemas Distribuidos
- [`polyglot`](./architecture/polyglot.md) - Diseño de Datos Políglota y Orquestación
- [`analytics`](./architecture/analytics.md) - Analítica y Toma de Decisiones de Diseño
- [`testing`](./architecture/testing.md) - Testing, Verificación y Operaciones

### 🤖 Agente (Agent Capabilities)
Skills que definen las capacidades del agente:

#### Proveedores de IA
- [`providers`](./agent/providers.md) - Múltiples cerebros de IA (Gemini, OpenAI, Claude, Kimi)
- Soporte para API Keys y OAuth
- Fallback automático entre proveedores

#### Navegación
- [`browser`](./agent/browser.md) - Investigación y navegación web
- Búsqueda, extracción de contenido, scraping ético
- Research automatizado

#### Simula Framework
- [`simula`](./agent/simula.md) - Generación de datos sintéticos (Google Simula)
- Taxonomía, metaprompts, control de calidad
- Creación de datasets de entrenamiento

#### Base de Conocimiento
- [`knowledge`](./agent/knowledge.md) - Almacenamiento persistente
- Embeddings, búsqueda vectorial e híbrida
- Múltiples colecciones

#### Aprendizaje Continuo
- [`continuous-learning`](./agent/continuous-learning.md) - Aprendizaje mientras trabaja
- Preferencias, correcciones, feedback
- Mejora continua

## Convenciones
- Cada skill sigue el formato: Propósito, Contexto, Responsabilidades, Entradas, Salidas, Flujo, Reglas, Errores, Criterios
- Nombre de archivo en kebab-case
- Profundidad progresiva: básica → avanzada → especializada

## Uso de Skills

### Selección de Proveedor de IA
```python
# El agente selecciona el mejor proveedor según la tarea
result = await agent.complete(
    task="análisis de código",
    providers=["gemini", "claude"],  # Preferidos
    fallback=["openai", "kimi"]      # Fallback
)
```

### Investigación-Web
```python
# Investigación automática con almacenamiento
results = await agent.research("machine learning trends 2026")
# Resultados guardados en knowledge base
```

### Generación de Datos Sintéticos
```python
# Crear dataset para entrenamiento
dataset = await agent.generate_synthetic_data(
    domain="ciberseguridad",
    complexity_distribution={"easy": 0.5, "medium": 0.3, "hard": 0.2}
)
```

### Aprendizaje Continuo
```python
# Aprender de documento del usuario
await agent.learn_from_document("/path/to/material.pdf")

# O corregir respuesta
await agent.correct(
    original="Python es mejor",
    corrected="Depende del caso de uso"
)
```

## API Externa
Ver [`docs/api/README.md`](../api/README.md) para documentación de endpoints REST.