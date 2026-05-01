# Design System

## 1. Purpose

Este documento define el design system base de AgentCloud App y DesidInf. Sirve como contrato visual para que el agente produzca interfaces consistentes, vivas y de alta calidad.

## 2. Core Principles

1. Claridad antes que saturacion.
2. Movimiento con intencion, no por decoracion.
3. Profundidad visual sin ruido.
4. Buen comportamiento en desktop y mobile.
5. Consistencia entre componentes.
6. Identidad fuerte, no UI generica.

## 3. Visual Modes

El sistema soporta varios modos visuales.

### 3.1 Dark Cinematic

- backgrounds profundos,
- contraste alto,
- tipografia expresiva,
- luces suaves,
- acentos electricos.

### 3.2 Minimal Product

- espacios amplios,
- color contenido,
- tipografia sobria,
- motion discreto,
- foco en legibilidad.

### 3.3 Neon Tech

- cyan, magenta, violet,
- glow controlado,
- grids futuristas,
- sombras de color,
- microanimaciones visibles.

### 3.4 Soft Editorial

- composicion limpia,
- tipografia protagonista,
- fondos suaves,
- bloques amplios,
- experiencia premium.

## 4. Tokens

### 4.1 Color Tokens

```css
:root {
  --bg-0: #05060a;
  --bg-1: #0b1020;
  --surface-0: #101726;
  --surface-1: #161f33;
  --line-soft: rgba(255,255,255,0.08);
  --text-0: #f4f7fb;
  --text-1: #c7d0df;
  --text-2: #8e9ab0;
  --primary-cyan: #42e8ff;
  --primary-violet: #7c5cff;
  --accent-pink: #ff4fd8;
  --accent-green: #52ffb8;
  --warning: #ffb648;
  --danger: #ff5d73;
}
```

### 4.2 Spacing Tokens

```css
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 24px;
  --space-6: 32px;
  --space-7: 48px;
  --space-8: 64px;
  --space-9: 96px;
}
```

### 4.3 Radius Tokens

```css
:root {
  --radius-sm: 8px;
  --radius-md: 14px;
  --radius-lg: 22px;
  --radius-xl: 30px;
  --radius-pill: 999px;
}
```

### 4.4 Shadow Tokens

```css
:root {
  --shadow-soft: 0 12px 30px rgba(0,0,0,0.18);
  --shadow-mid: 0 18px 48px rgba(0,0,0,0.28);
  --shadow-deep: 0 30px 80px rgba(0,0,0,0.36);
  --glow-cyan: 0 0 40px rgba(66,232,255,0.35);
  --glow-pink: 0 0 40px rgba(255,79,216,0.28);
}
```

## 5. Typography

### 5.1 Font Roles

| Role | Usage |
|------|-------|
| Display | hero titles, marketing headings |
| Heading | sections, cards, panels |
| Body | paragraphs, descriptions |
| Mono | code, tokens, technical states |

### 5.2 Scale

```css
:root {
  --text-xs: 12px;
  --text-sm: 14px;
  --text-md: 16px;
  --text-lg: 20px;
  --text-xl: 28px;
  --text-2xl: 40px;
  --text-3xl: 56px;
  --text-4xl: 72px;
}
```

### 5.3 Rules

- Hero principal: 56px-72px desktop, 36px-48px mobile.
- Body principal: 16px minimum.
- Labels tecnicos: 12px-14px.
- No mas de dos familias tipograficas por proyecto salvo caso justificado.

## 6. Layout Principles

### 6.1 Grid

- 12 columnas en desktop.
- 8 columnas en tablet.
- 4 columnas en mobile.

### 6.2 Max Widths

- Marketing pages: 1280px.
- Dashboards: full width with safe gutters.
- Reading content: 720px-820px.

### 6.3 Section Rhythm

- secciones mayores separadas por `--space-8` o `--space-9`,
- componentes internos por `--space-4` a `--space-6`,
- cards densas no deben colapsar por debajo de `--space-3`.

## 7. Motion System

### 7.1 Motion Principles

1. Animaciones deben explicar jerarquia o estado.
2. Todo motion debe tener timing consistente.
3. Evitar loops distractivos en exceso.
4. Respetar `prefers-reduced-motion`.

### 7.2 Timing Tokens

```css
:root {
  --time-fast: 120ms;
  --time-base: 220ms;
  --time-slow: 420ms;
  --ease-standard: cubic-bezier(0.2, 0.8, 0.2, 1);
  --ease-emphatic: cubic-bezier(0.22, 1, 0.36, 1);
}
```

### 7.3 Default Motion Roles

| Motion | Use |
|--------|-----|
| fade-up | section reveal |
| scale-soft | cards, dialogs |
| shimmer | premium highlights |
| gradient-shift | heroes, premium bars |
| hover-lift | cards and CTA |

## 8. Component Rules

### 8.1 Buttons

States obligatorios:

- default
- hover
- active
- focus-visible
- disabled
- loading

Reglas:

- CTA primario debe ser visualmente dominante.
- Solo uno o dos estilos de boton por pantalla principal.
- Glow solo en CTA o elementos premium.

### 8.2 Cards

Reglas:

- fondo siempre distinguible del canvas,
- jerarquia clara entre titulo, descripcion y acciones,
- hover lift moderado,
- no usar demasiados bordes competidores.

### 8.3 Forms

Reglas:

- labels visibles,
- hints debajo del campo,
- errores inline,
- focus state legible,
- accesibles por teclado.

### 8.4 Navigation

Reglas:

- navegacion principal fija o claramente recuperable,
- mobile nav simple,
- transitions discretas,
- nunca esconder rutas clave en exceso.

## 9. Mobile Rules

- touch target minimo de 44px,
- spacing compacto pero respirable,
- typography no menor a 16px en body,
- animaciones mas ligeras,
- evitar fondos demasiado pesados que dañen performance.

## 10. DesidInf Mapping

DesidInf traduce narrativa a tokens y componentes.

Ejemplo:

```text
"Quiero una interfaz premium dark con neon cyan, tarjetas flotantes y CTA con glow suave"
```

Se traduce a:

```json
{
  "visual_mode": "neon-tech",
  "tokens": {
    "background": "--bg-0",
    "primary": "--primary-cyan",
    "shadow": "--glow-cyan"
  },
  "components": {
    "cards": "floating-glass",
    "button": "glow-soft"
  },
  "motion": {
    "card_hover": "hover-lift",
    "hero_background": "gradient-shift"
  }
}
```

## 11. Asset Rules

- Toda imagen debe tener rol claro.
- Ilustraciones no deben competir con el CTA.
- fondos generados por Nano Banana deben poder degradarse a gradiente si no cargan.
- iconografia consistente por familia visual.

## 12. Accessibility

Requisitos:

- contraste AA como minimo en texto principal,
- focus visibles,
- semantica HTML correcta,
- soporte teclado,
- reduced motion,
- alt text en assets.

## 13. Anti-Patterns

Evitar:

- gradientes sin contraste,
- animaciones infinitas invasivas,
- blur excesivo,
- cards con demasiadas capas,
- tipografia demasiado pequena,
- composiciones genericas de plantilla sin identidad.

## 14. Acceptance Criteria

- El sistema produce interfaces consistentes.
- Las pantallas se sienten deliberadas, no genericas.
- Desktop y mobile mantienen identidad comun.
- Motion, color y tipografia obedecen tokens definidos.
