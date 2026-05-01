# DesidInf - Documentación Técnica

## 1. Introducción

**DesidInf** (Design Intelligence Interface) es el motor de generación visual de AgentCloud que transforma descripciones narrativas en interfaces webs completas, animadas y extremadamente atractivas. Es el corazón de la experiencia visual de la App.

El nombre viene de "Design + Intelligence + Interface" y representa la fusión entre capacidades de IA y diseño visual moderno.

---

## 2. Arquitectura

```
┌──────────────────────────────────────────────────────────────────────────┐
│                    DESIDINF ENGINE                         │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  ┌────────────────────────────────────────────────────┐   │
│  │           NARATIVE PARSER                         │   │
│  │  (Convierte texto en especificaciones visuales)      │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │                                │
│                         ▼                                │
│  ┌────────────────────────────────────────────────────┐   │
│  │           DESIGN GENERATOR                        │   │
│  │  • Componentes                                    │   │
│  │  • Layouts                                       │   │
│  │  • Estilos                                      │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │                                │
│                         ▼                                │
│  ┌────────────────────────────────────────────────────┐   │
│  │           ANIMATION ENGINE                        │   │
│  • CSS Animations                                    │   │
│  • Keyframes                                       │   │
│  • Transitions                                    │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │                                │
│                         ▼                                │
│  ┌────────────────────────────────────────────────────┐   │
│  │           CODE GENERATOR                          │   │
│  • HTML                                            │   │
│  • CSS                                            │   │
│  • JavaScript                                      │   │
│  └────────────────────────────────────────────────────┘   │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

---

## 3. Narrative Parser

### 3.1 Análisis de Descripciones

El parser analiza descripciones en lenguaje natural y extrae:

```python
# Input narrativo
"_landing page moderna para startup de IA con theme oscuro 
y acentos cyan, hero con gradiente animado, 
botones con glow effect"

# Análisis:
{
    "type": "landing_page",
    "theme": {
        "mode": "dark",
        "primary": "cyan",  // #00f2ff
        "accent": "magenta"
    },
    "components": {
        "hero": {
            "background": "animated_gradient",
            "animation": "gradient-shift"
        },
        "buttons": {
            "style": "glow",
            "effect": "pulse-glow"
        }
    },
    "mood": "modern, tech, startup"
}
```

### 3.2 Palabras Clave Reconocidas

| Categoría | Palabras Clave |
|----------|----------------|
| **Temas** | dark, light, minimal, glass, neon, cyberpunk |
| **Colores** | cyan, magenta, gold, emerald, violet |
| **Botones** | glow, gradient, transparent, glass, solid |
| **Hero** | gradient, particles, video, canvas, parallax |
| **Animaciones** | fade, slide, bounce, flip, pulse, float |
| **Cards** | lift, glow, border, shadow, glass |

---

## 4. Design Generator

### 4.1 Generación de Layouts

```python
class LayoutGenerator:
    def generate(self, spec: DesignSpec) -> HTMLStructure:
        # Estrategia según tipo de contenido
        strategy = self.select_strategy(spec.type)
        return strategy.build(spec.components)
```

#### 4.1.1 Estrategias de Layout

| Tipo | Layout | Uso |
|------|--------|-----|
| Landing | Hero → Features → Testimonials → CTA → Footer | Landing pages |
| Dashboard | Sidebar + Header + Main + Widgets | Admin panels |
| Blog | Header + Feed + Sidebar | Blogs |
| Shop | Header + Grid + Cart | E-commerce |
| Documentation | Nav + Content + TOC | Docs |

### 4.2 Generación de Estilos

```python
class StyleGenerator:
    def generate_css(self, components: list[Component]) -> CSS:
        # 1. Resetear propiedades base
        css = self.base_reset()
        
        # 2. Generar variables CSS
        css += self.css_variables(self.theme)
        
        # 3. Generar estilos por componente
        for component in components:
            css += self.component_styles(component)
        
        # 4. Generar animaciones
        css += self.animations()
        
        return css
```

#### 4.2.1 Variables CSS Generadas

```css
:root {
    /* Colores */
    --primary: #00f2ff;
    --primary-dark: #00c8ff;
    --accent: #ff00ff;
    --background: #0a0a0f;
    --surface: #141418;
    --text: #ffffff;
    --text-muted: #888899;
    
    /* Espaciado */
    --space-xs: 0.25rem;
    --space-sm: 0.5rem;
    --space-md: 1rem;
    --space-lg: 2rem;
    --space-xl: 4rem;
    
    /* Border radius */
    --radius-sm: 4px;
    --radius-md: 8px;
    --radius-lg: 16px;
    --radius-full: 9999px;
    
    /* Sombras */
    --shadow-sm: 0 2px 4px rgba(0,0,0,0.3);
    --shadow-md: 0 4px 8px rgba(0,0,0,0.4);
    --shadow-lg: 0 8px 16px rgba(0,0,0,0.5);
    --shadow-glow: 0 0 30px var(--primary);
}
```

---

## 5. Animation Engine

### 5.1 Tipos de Animaciones

#### 5.1.1 Animaciones de Entrada

```css
@keyframes fade-in {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes slide-up {
    from { 
        opacity: 0; 
        transform: translateY(20px); 
    }
    to { 
        opacity: 1; 
        transform: translateY(0); 
    }
}

@keyframes scale-in {
    from { 
        opacity: 0; 
        transform: scale(0.9); 
    }
    to { 
        opacity: 1; 
        transform: scale(1); 
    }
}

@keyframes bounce-in {
    0% { 
        opacity: 0; 
        transform: scale(0.3); 
    }
    50% { 
        transform: scale(1.05); 
    }
    70% { 
        transform: scale(0.9); 
    }
    100% { 
        opacity: 1; 
        transform: scale(1); 
    }
}
```

#### 5.1.2 Animaciones de Estado

```css
/* Hover lift con glow */
.hover-lift {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.hover-lift:hover {
    transform: translateY(-5px);
    box-shadow: 0 20px 40px rgba(0, 242, 255, 0.2);
}

/* Hover glow */
.hover-glow {
    transition: all 0.3s ease;
}

.hover-glow:hover {
    box-shadow: 0 0 30px currentColor;
}

/* Active press */
.active-press {
    transition: transform 0.1s ease;
}

.active-press:active {
    transform: scale(0.95);
}
```

#### 5.1.3 Animaciones Continuas

```css
/* Pulse glow */
@keyframes pulse-glow {
    0%, 100% { 
        box-shadow: 0 0 20px var(--primary); 
    }
    50% { 
        box-shadow: 0 0 40px var(--primary); 
    }
}

/* Float */
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}

/* Shimmer */
@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

/* Gradient shift */
@keyframes gradient-shift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
```

### 5.2 Aplicación de Animaciones

```python
# Ejemplo: Aplicar animación a componente
button = Component(
    type="button",
    style=ButtonStyle.GLOW,
    animations=[
        AnimationEntry(
            name="fade-in",
            trigger="mount",
            delay=0
        ),
        AnimationState(
            name="hover-lift",
            trigger="hover"
        ),
        AnimationContinuous(
            name="pulse-glow",
            trigger="always"
        )
    ]
)

# Output CSS generado:
.btn-primary {
    animation: fade-in 0.5s ease forwards,
               pulse-glow 2s ease-in-out infinite;
}

.btn-primary:hover {
    animation: hover-lift 0.3s ease forwards;
}
```

---

## 6. Componentes Pre-diseñados

### 6.1 Hero Sections

```python
HERO_COMPONENTS = {
    "gradient": {
        "html": '<section class="hero-section hero-gradient">...</section>',
        "css": {
            "background": "linear-gradient(135deg, var(--bg-1), var(--bg-2))",
            "animation": "gradient-shift 8s ease infinite"
        }
    },
    "particles": {
        "html": '<canvas class="particles-canvas" id="stars"></canvas>',
        "js": "particlesJS(...)"
    },
    "glass": {
        "css": {
            "background": "rgba(255,255,255,0.05)",
            "backdrop-filter": "blur(10px)",
            "border": "1px solid rgba(255,255,255,0.1)"
        }
    },
    "neon": {
        "css": {
            "box-shadow": "0 0 50px var(--primary)",
            "text-shadow": "0 0 20px var(--primary)"
        }
    }
}
```

### 6.2 Buttons

```python
BUTTON_COMPONENTS = {
    "glow": {
        "styles": ["glow-effect", "pulse", "ripple"],
        "css": {
            "background": "linear-gradient(90deg, var(--primary), var(--primary-dark))",
            "box-shadow": "0 0 30px var(--primary)",
            "animation": "pulse-glow 2s infinite"
        }
    },
    "glass": {
        "styles": ["blur", "border"],
        "css": {
            "background": "rgba(255,255,255,0.1)",
            "backdrop-filter": "blur(10px)",
            "border": "1px solid rgba(255,255,255,0.2)"
        }
    },
    "gradient": {
        "styles": ["shine"],
        "css": {
            "background": "linear-gradient(90deg, colors...)",
            "background-size": "200%",
            "animation": "shimmer 3s infinite"
        }
    },
    "outline-glow": {
        "styles": ["glow-border"],
        "css": {
            "background": "transparent",
            "border": "2px solid var(--primary)",
            "box-shadow": "0 0 20px var(--primary)"
        }
    }
}
```

### 6.3 Cards

```python
CARD_COMPONENTS = {
    "feature": {
        "styles": ["lift", "glow-border", "glass"],
        "hover": ["translateY(-5px)", "shadow-increase"]
    },
    "glass": {
        "styles": ["glass-effect", "blur"],
        "properties": ["backdrop-filter: blur(10px)"]
    },
    "stats": {
        "styles": ["counter", "animated-counter"],
        "html": '<span class="counter" data-target="100">0</span>'
    },
    "testimonial": {
        "styles": ["quote-mark", "avatar", "rating"]
    }
}
```

---

## 7. Integración con Nano Bananas

### 7.1 Generación de Imágenes

```python
class NanoIntegration:
    async def generate_image(self, prompt: str) -> ImageURL:
        # 1. Limpiar prompt
        clean_prompt = self.clean_prompt(prompt)
        
        # 2. Generar
        response = await self.client.generate(
            prompt=clean_prompt,
            style=self.detect_style(prompt),
            size=self.detect_size(prompt)
        )
        
        return response.url
    
    def clean_prompt(self, prompt: str) -> str:
        # Remover palabras de diseño que Nano no entiende
        remove = ["glassmorphism", "neumorphism", "glow"]
        clean = prompt
        for word in remove:
            clean = clean.replace(word, "")
        return clean
    
    def detect_style(self, prompt: str) -> str:
        styles = {
            "cyberpunk": "cyberpunk",
            "minimal": "minimalist",
            "retro": "retro",
            "modern": "modern",
            "neon": "neon"
        }
        for key, style in styles.items():
            if key in prompt.lower():
                return style
        return "modern"
```

### 7.2 Modo Image to Layout

```python
def image_to_layout(self, image: Image) -> HTML:
    # 1. Subir imagen
    upload = await self.client.upload(image)
    
    # 2. Analizar layout
    analysis = await self.client.analyze(upload.url)
    
    # 3. Generar HTML
    return self.generator.generate_from_analysis(analysis)
```

---

## 8. Temas Predefinidos

### 8.1 Cyberpunk

```python
CYBERPUNK_THEME = {
    "colors": {
        "primary": "#00f2ff",
        "secondary": "#ff00ff", 
        "accent": "#00ff88",
        "background": "#0a0a0f",
        "surface": "#141418"
    },
    "animations": ["pulse-glow", "scanline", "flicker"],
    "font": "Orbitron"
}
```

### 8.2 Glass

```python
GLASS_THEME = {
    "colors": {
        "background": "rgba(255,255,255,0.05)",
        "surface": "rgba(255,255,255,0.1)",
        "glass": "rgba(255,255,255,0.1)"
    },
    "effects": ["blur(10px)", "backdrop-filter"],
    "border": "1px solid rgba(255,255,255,0.1)"
}
```

### 8.3 Minimal Dark

```python
MINIMAL_DARK_THEME = {
    "colors": {
        "primary": "#ffffff",
        "secondary": "#888888",
        "background": "#000000",
        "surface": "#111111"
    },
    "typography": "Inter",
    "padding": "spacious"
}
```

---

## 9. API Pública

### 9.1 Generación Programática

```python
from desidinf import DesidInf

desidinf = DesidInf(
    provider="gemini",
    nano_client=nano_client
)

# Generar landing completa
html, css, js = await desidinf.generate(
    narrative="landing page SaaS con theme dark y acentos cyan",
    output="component"  # "full" | "component" | "styles"
)
```

### 9.2 Clases Principales

```python
class.DesidInf:
    async def generate(narrative: str) -> GeneratedDesign
    async def refine(design: GeneratedDesign, feedback: str) -> GeneratedDesign
    def generate_image(prompt: str) -> ImageURL
    def apply_theme(theme: Theme) -> None

class.GeneratedDesign:
    html: str
    css: str
    js: str
    components: list[Component]
    animations: list[Animation]
```

---

## 10. Errores y Soluciones

| Error | Causa | Solución |
|-------|------|----------|
| PARSE_ERROR | Descripción ambigua | Ser más específico |
| ANIMATION_CONFLICT | Animaciones incompatibles | Ajustar timing |
| IMAGE_GEN_FAIL | Nano no disponible | Usar fallback de color |
| LAYOUT_BREAK |CSS conflictivo | Usar isolation |

---

## 11. Metadatos

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: nano-bananas-client, css-engine
- **Tags**: design, animations, visual, css, layout