# Mobile Runtime

## 1. Purpose

Este documento define como la App de AgentCloud debe comportarse en entornos mobile y mobile-web. La meta no es solo "verse bien en telefono", sino permitir que DesidInf, App Builder y workflows generen experiencias realmente utilizables en pantallas pequenas.

## 2. Scope

Se contemplan tres targets:

1. Mobile web responsive.
2. PWA instalable.
3. App shell exportable a React Native o runtime similar.

## 3. Runtime Modes

### 3.1 Mobile Web

Target principal para:

- landing pages,
- dashboards ligeros,
- product showcases,
- apps con formularios y lectura.

### 3.2 PWA Mode

Target para:

- uso recurrente,
- instalacion desde navegador,
- cache offline parcial,
- notificaciones futuras.

### 3.3 Native-like Export

Target para:

- convertir flujos a componentes mobile,
- reutilizar design system,
- mantener navigation model,
- exportar estructura compatible con mobile runtime.

## 4. Layout Rules

### 4.1 Safe Areas

La App debe respetar:

- notch,
- bottom gesture bar,
- browser toolbars,
- foldables si aplican.

### 4.2 Screen Zones

```text
Top Safe Area
 |
 +-- Header / Tabs / Context actions
 |
 +-- Main scroll content
 |
 +-- Sticky CTA / Bottom nav
 |
Bottom Safe Area
```

### 4.3 Navigation Patterns

Patrones permitidos:

- bottom tab bar,
- top segmented control,
- drawer para areas secundarias,
- stack navigation para profundidad.

## 5. Mobile Component Strategy

### 5.1 Required Mobile Components

- bottom navigation,
- sheet / bottom drawer,
- floating CTA,
- compact cards,
- full-width actions,
- swipeable list items,
- mobile modal.

### 5.2 Interaction Rules

- targets minimos de 44x44,
- scroll claro,
- no hover como dependencia funcional,
- feedback tactil visual,
- gestos solo si tienen fallback.

## 6. DesidInf for Mobile

DesidInf debe entender prompts mobile-aware.

Ejemplo:

```text
"Crea una app mobile de productividad con bottom tabs, pantalla principal tipo card stack,
acciones rapidas, charts compactos y animaciones suaves al cambiar de tab"
```

Salida esperada:

- tabs inferiores,
- jerarquia vertical simple,
- CTA accesible con pulgar,
- animacion de transicion entre pantallas,
- layout adaptado a 390px de ancho.

## 7. Preview System

La App debe proveer preview mobile en varios perfiles.

### 7.1 Device Presets

| Preset | Width | Height |
|--------|-------|--------|
| Small Phone | 360 | 740 |
| Standard Phone | 390 | 844 |
| Large Phone | 430 | 932 |
| Tablet Portrait | 768 | 1024 |
| Tablet Landscape | 1024 | 768 |

### 7.2 Preview Controls

- rotate device,
- simulate dark/light,
- throttle network,
- reduced motion,
- touch highlight overlay.

## 8. Performance Constraints

Mobile no debe heredar todos los efectos pesados de desktop.

Reglas:

1. blur intensivo solo en puntos clave,
2. fondos animados simplificados,
3. particle systems limitados,
4. imagenes lazy-loaded,
5. transiciones hardware-friendly.

## 9. Offline and PWA Strategy

### 9.1 Cached Assets

- shell principal,
- design tokens,
- fuentes esenciales,
- assets estaticos,
- ultimo estado usable del proyecto.

### 9.2 Non-Cached by Default

- respuestas dinamicas del agente,
- assets pesados generados on-demand,
- previews experimentales.

## 10. Terminal Companion Mode

Aunque la Terminal principal es desktop-first, debe existir companion mode para mobile.

Casos:

- leer historial,
- disparar workflows,
- revisar estados,
- lanzar tareas cortas,
- ver resultados sintetizados.

No se recomienda para:

- grandes refactors,
- code review larga,
- sesiones complejas de debugging.

## 11. Memory in Mobile

Mobile debe acceder a la misma memoria de sesion y proyecto.

Casos:

- abrir proyecto empezado en desktop,
- ver ultimo estado visual,
- recuperar instrucciones fijadas,
- continuar un workflow detenido.

## 12. Mobile Workflow Examples

### 12.1 Mobile Design Review

```text
1. User opens project on phone.
2. App loads latest preview snapshot.
3. User marks "CTA too low".
4. Agent stores note.
5. Desktop session later applies change.
```

### 12.2 Quick Generate

```text
1. User creates prompt from phone.
2. DesidInf generates first pass.
3. Preview renders in mobile frame.
4. User saves as draft for desktop refinement.
```

## 13. Export Targets

### 13.1 PWA Export

Debe generar:

- manifest,
- icons,
- theme color,
- service worker,
- install hints.

### 13.2 Native-ready Export

Debe generar:

- screen map,
- component inventory,
- token package,
- animation mapping,
- route model.

## 14. Testing Matrix

La UI mobile debe validarse contra:

- portrait/landscape,
- low-end performance,
- touch navigation,
- keyboard overlays,
- safe area correctness,
- reduced motion.

## 15. Acceptance Criteria

- Las interfaces generadas son realmente utilizables en mobile.
- DesidInf produce layouts mobile-first cuando se pide.
- Preview mobile representa pantallas reales de forma fiable.
- PWA export mantiene identidad visual y performance aceptable.
