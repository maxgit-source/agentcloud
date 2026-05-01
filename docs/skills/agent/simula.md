# Simula Framework Skill - Generación de Datos Sintéticos

## 1. Propósito

Esta skill implementa el framework Simula de Google para generar datos sintéticos de alta calidad para entrenamiento y evaluación de modelos de IA. El agente puede crear conjuntos de datos entrenamiento para dominios donde los datos reales son escasos, privados o difíciles de obtener.

## 2. Contexto

Simula (Reasoning-Driven Synthetic Data Generation and Evaluation) aborda tres desafíos fundamentales:
1. **Escases de datos**: Dominios especializados (medicina, derecho, seguridad) carecen de datasets públicos.
2. **Privacidad**: Datos reales pueden ser confidenciales o estar regulados.
3. **Raridad**: Algunos escenarios (fraudes, ataques) son demasiado infrecuentes para aprender de ejemplos reales.

Simula no se trata de "inventar ejemplos", sino de **diseñar conjuntos de datos completos** con control sobre cobertura, complejidad y calidad.

## 3. Arquitectura de Simula

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     SIMULA PIPELINE                        │
└─────────────────────────────────────────────────────────┘

┌──────────────────┐
│ 1. TAXONOMY       │ ← Modelos de razonamiento construyen
│ CONSTRUCTION     │   jerarquía del dominio
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 2. METAPROMPT    │ ← Plantillas de situaciones
│ GENERATION       │   (metaprompts)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 3. COMPLEXITY   │ ← Diferentes niveles de dificultad
│ AUGMENTATION    │   (easy/medium/hard)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 4. SYNTHESIS    │ ← Generación de ejemplos
│                 │   concretos
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ 5. QUALITY      │ ← Doble crítico filtra
│ CONTROL         │   errores
└──────────────────┘
```

## 4. Componentes Principales

### 4.1 Taxonomy Builder

```python
class TaxonomyBuilder:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider
    
    async def build_taxonomy(
        self,
        domain: str,
        depth: int = 3
    ) -> TaxonomyTree:
        """Construye árbol taxonómico del dominio"""
        
        # Prompt inicial para generar categorías raíz
        root_prompt = f"""Eres un experto en {domain}. 
Crea una taxonomía jerárquica de este campo Divide en categorías principales,
subcategorías y escenarios específicos.
Cada categoría debe ser mutuamente excluyente y colectivamente exhaustiva.
Responde en formato JSON."""
        
        root_categories = await self.provider.complete(
            messages=[Message(role="user", content=root_prompt)],
            temperature=0.3
        )
        
        # Expandir subcategorías recursivamente
        tree = TaxonomyTree.parse(root_categories.content)
        
        for level in range(1, depth):
            tree = await tree.expand_level(self.provider)
        
        return tree
```

**Estructura de taxonomía**:

```python
class TaxonomyNode:
    name: str                      # "ciberseguridad"
    children: list[TaxonomyNode]    # Subcategorías
    scenarios: list[str]            # Casos específicos
    examples: list[str]            # Ejemplos种子
    
    def to_json(self) -> dict:
        return {
            "name": self.name,
            "children": [c.to_json() for c in self.children],
            "scenarios": self.scenarios,
            "depth": self.depth
        }
```

### 4.2 Metaprompt Generator

```python
class MetapromptGenerator:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider
    
    async def generate_metaprompts(
        self,
        taxonomy: TaxonomyTree,
        num_per_category: int = 5
    ) -> list[Metaprompt]:
        """Genera plantillas de situaciones por categoría"""
        
        metaprompts = []
        
        for category in taxonomy.walk():
            prompt = f"""Diseña {num_per_category} plantillas de situaciones 
para el escenario: {category.name}

Cada plantilla debe:
1. Ser genérica (no incluir la respuesta específica)
2. Permitir variación mientras mantiene la categoría
3. Cubrir diferentes aspectos del escenario

Ejemplos de variaciones aceptadas:
- Diferentes organizaciones/roles
- Diferentes contextos emocionales
- Diferentes niveles de urgencia
- Diferentes stakeholders involucrados"""
            
            result = await self.provider.complete(
                messages=[Message(role="user", content=prompt)],
                temperature=0.7
            )
            
            category_metaprompts = Metaprompt.parse_batch(result.content)
            metaprompts.extend(category_metaprompts)
        
        return metaprompts
```

**Estructura de metaprompt**:

```python
@dataclass
class Metaprompt:
    template: str                      # "Un empleado recibe un email que parece ser de RRHH..."
    category: str                    # Pertenece a esta categoría
    variation_axes: dict             # Ejes de variación
    expected_skills: list[str]        # Habilidades involucradas
    difficulty: str                 # "easy", "medium", "hard"
    
    def instantiate(self, **kwargs) -> str:
        """Llena la plantilla con valores específicos"""
        return self.template.format(**kwargs)
```

### 4.3 Complexity Augmenter

```python
class ComplexityAugmenter:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider
    
    async def augment_difficulty(
        self,
        examples: list[Example],
        distribution: dict = None
    ) -> list[Example]:
        """Aumenta complejidad de subconjunto"""
        
        # Distribución por defecto: 70% easy, 20% medium, 10% hard
        distribution = distribution or {"easy": 0.7, "medium": 0.2, "hard": 0.1}
        
        examples_easy = [e for e in examples if e.difficulty == "easy"]
        examples_medium = [e for e in examples if e.difficulty == "medium"]
        examples_hard = [e for e in examples if e.difficulty == "hard"]
        
        # Generar versiones más difíciles
        medium = await self.transform(
            examples_easy,
            target_difficulty="medium",
            num=int(len(examples) * distribution["medium"])
        )
        
        hard = await self.transform(
            examples_easy + medium,
            target_difficulty="hard", 
            num=int(len(examples) * distribution["hard"])
        )
        
        return examples_easy + medium + hard
    
    async def transform(
        self,
        examples: list[Example],
        target_difficulty: str,
        num: int
    ) -> list[Example]:
        """Transforma ejemplos a mayor dificultad"""
        
        transformation_prompts = {
            "medium": """Haz el escenario más complejo añadiendo:
- Más stakeholders
- Más restricciones
- Más información contradictoria
- Mayor urgencia""",
            
            "hard": """Haz el escenario extremely difícil:
- Múltiples capas de complejidad
- Información ambigua o incompleta
- Restricciones contradictory
- Contexto very específico del dominio
- Requiere razonamiento multi-paso"""
        }
        
        results = []
        for example in examples[:num]:
            prompt = f"""Transforma este ejemplo a nivel {target_difficulty}.

Ejemplo original:
{example.content}

{transformation_prompts[target_difficulty]}

Responde solo con el ejemplo transformado."""
            
            result = await self.provider.complete(
                messages=[Message(role="user", content=prompt)],
                temperature=0.5
            )
            
            results.append(Example(
                content=result.content,
                difficulty=target_difficulty,
                source=example.id,
                source_difficulty=example.difficulty
            ))
        
        return results
```

### 4.4 Quality Controller (Doble Crítico)

```python
class QualityController:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider
    
    async def validate(
        self,
        example: Example,
        criteria: ValidationCriteria
    ) -> ValidationResult:
        """Valida ejemplo con dos revisores independientes"""
        
        # Crítico 1: Verificar correctness
        critic_1 = await self.critic_1(example)
        
        # Crítico 2: Verificar plausibility
        critic_2 = await self.critic_2(example)
        
        # Decisión por consenso
        if critic_1.is_valid and critic_2.is_valid:
            return ValidationResult(
                status="approved",
                confidence="high",
                issues=[]
            )
        elif critic_1.is_valid or critic_2.is_valid:
            return ValidationResult(
                status="needs_review",
                confidence="medium",
                issues=[critic_1.issues, critic_2.issues]
            )
        else:
            return ValidationResult(
                status="rejected",
                confidence="high",
                issues=[critic_1.issues, critic_2.issues]
            )
    
    async def critic_1(self, example: Example) -> CriticResult:
        """Verifica correctness factual"""
        prompt = f"""Eres un crítico严格的. 
Evalúa si este ejemplo contiene facts incorrectos o inconsistentes.

Ejemplo:
{example.content}

Responde en JSON:
{{
  "is_valid": true/false,
  "issues": ["issue1", "issue2"],
  "reasoning": "tu razonamiento aquí"
}}"""
        
        result = await self.provider.complete(
            messages=[Message(role="user", content=prompt)],
            temperature=0.2
        )
        
        return CriticResult.parse(result.content)
    
    async def critic_2(self, example: Example) -> CriticResult:
        """Verifica plausibility"""
        prompt = f"""Eres un crítico de plausibilidad.
Evalúa si este escenario es realista y could occur en la práctica.

Ejemplo:
{example.content}

Responde en JSON:
{{
  "is_valid": true/false,
  "issues": ["issue1"],
  "reasoning": "tu razonamiento"
}}"""
        
        result = await self.provider.complete(
            messages=[Message(role="user", content=prompt)],
            temperature=0.2
        )
        
        return CriticResult.parse(result.content)
```

### 4.5 Synthetic Data Generator

```python
class SyntheticDataGenerator:
    def __init__(
        self,
        provider: BaseLLMProvider,
        taxonomy_builder: TaxonomyBuilder,
        metaprompt_gen: MetapromptGenerator,
        complexity_aug: ComplexityAugmenter,
        quality_ctrl: QualityController
    ):
        self.provider = provider
        self.taxonomy = taxonomy_builder
        self.metaprompts = metaprompt_gen
        self.complexity = complexity_aug
        self.quality = quality_ctrl
    
    async def generate_dataset(
        self,
        domain: str,
        config: DatasetConfig
    ) -> SyntheticDataset:
        """Genera dataset sintético completo"""
        
        # 1. Construir taxonomía
        print("Building taxonomy...")
        taxonomy = await self.taxonomy.build_taxonomy(
            domain=domain,
            depth=config.depth
        )
        
        # 2. Generar metaprompts
        print("Generating metaprompts...")
        metaprompts = await self.metaprompts.generate_metaprompts(
            taxonomy=taxonomy,
            num_per_category=config.metaprompts_per_category
        )
        
        # 3. Instanciar ejemplos
        print("Generating examples...")
        examples = []
        for metaprompt in metaprompts:
            for _ in range(config.instances_per_metaprompt):
                instance = await self.instantiate(metaprompt)
                examples.append(instance)
        
        # 4. Aumentar complejidad
        print("Augmenting complexity...")
        examples = await self.complexity.augment_difficulty(
            examples=examples,
            distribution=config.difficulty_distribution
        )
        
        # 5. Control de calidad
        print("Validating quality...")
        validated = await self.validate_batch(examples)
        
        return SyntheticDataset(
            domain=domain,
            taxonomy=taxonomy,
            examples=validated,
            metadata=config.to_metadata()
        )
    
    async def instantiate(self, metaprompt: Metaprompt) -> Example:
        """Instancia un ejemplo desde metaprompt"""
        # Obtener valores aleatorios para variación
        variation = metaprompt.get_random_variation()
        content = metaprompt.instantiate(**variation)
        
        return Example(
            content=content,
            category=metaprompt.category,
            difficulty=metaprompt.difficulty,
            metaprompt_id=metaprompt.id
        )
```

## 5. Configuración

```python
@dataclass
class DatasetConfig:
    domain: str                    # "ciberseguridad", "medicina"
    depth: int = 3                 # Profundidad de taxonomía
    metaprompts_per_category: int = 5
    instances_per_metaprompt: int = 10
    difficulty_distribution: dict = field(
        default_factory=lambda: {"easy": 0.7, "medium": 0.2, "hard": 0.1}
    )
    quality_threshold: float = 0.8   # Approval rate mínimo
    teacher_model: str = "claude-3-opus"  # Modelo para enseñar
    
    def to_metadata(self) -> dict:
        return {
            "domain": self.domain,
            "depth": self.depth,
            "total_examples_estimate": (
                self.metaprompts_per_category * 
                self.instances_per_metaprompt * 10 *  # Aproximado
                (1 + self.difficulty_distribution["medium"] + 
                 self.difficulty_distribution["hard"])
            ),
            "difficulty_distribution": self.difficulty_distribution,
            "teacher_model": self.teacher_model
        }
```

## 6. Casos de Uso

### 6.1 Generación para Ciberseguridad

```python
# Configurar para ciberseguridad
config = DatasetConfig(
    domain="ciberseguridad",
    depth=4,
    metaprompts_per_category=10,
    instances_per_metaprompt=15,
    difficulty_distribution={"easy": 0.5, "medium": 0.3, "hard": 0.2},
    teacher_model="gemini-2.0-pro"
)

# Generar dataset
dataset = await generator.generate_dataset(
    domain="ciberseguridad",
    config=config
)

# Guardar para entrenamiento
await dataset.save("datasets/cybersecurity_train.json")

# Guardar para evaluación
await dataset.split_and_save(
    test_size=0.2,
    test_path="datasets/cybersecurity_test.json"
)
```

### 6.2 Generación para Medicina

```python
config = DatasetConfig(
    domain="medicina",
    depth=5,
    metaprompts_per_category=15,
    instances_per_metaprompt=20,
    difficulty_distribution={"easy": 0.6, "medium": 0.25, "hard": 0.15},
    teacher_model="claude-3-opus"  # Mejor para medicina
)

dataset = await generator.generate_dataset(
    domain="medicina_especializada",
    config=config
)
```

### 6.3 Generación para Derecho

```python
config = DatasetConfig(
    domain="derecho",
    depth=4,
    metaprompts_per_category=8,
    instances_per_metaprompt=12,
    difficulty_distribution={"easy": 0.4, "medium": 0.35, "hard": 0.25},
    teacher_model="claude-3-opus"
)

dataset = await generator.generate_dataset(
    domain="derecho_civil",
    config=config
)
```

## 7. Métricas de Calidad

### 7.1 Cobertura Taxonómica

```python
def calculate_taxonomy_coverage(
    dataset: SyntheticDataset,
    taxonomy: TaxonomyTree
) -> float:
    """Porcentaje del espacio cubiertos"""
    covered = 0
    total = taxonomy.count_nodes()
    
    for example in dataset.examples:
        for node in taxonomy.find(example.category):
            if node.is_covered:
                covered += 1
    
    return covered / total
```

### 7.2 Distribución de Dificultad

```python
def calculate_difficulty_distribution(
    dataset: SyntheticDataset
) -> dict:
    counts = {"easy": 0, "medium": 0, "hard": 0}
    for example in dataset.examples:
        counts[example.difficulty] += 1
    
    total = len(dataset.examples)
    return {k: v/total for k, v in counts.items()}
```

### 7.3 Tasa de Aprobación

```python
def calculate_approval_rate(
    dataset: SyntheticDataset
) -> float:
    approved = sum(1 for e in dataset.examples if e.status == "approved")
    return approved / len(dataset.examples)
```

## 8. Limitaciones y Advertencias

### 8.1 Dependencia del Modelo Teacher

El paper original demostró que aumenta complexity mejora resultados solo si el modelo teacher dominan bien el dominio. Si el modelo teacher es débil, puede perjudicar.

### 8.2 Sesgos Potenciales

Los datos sintéticos pueden heredar sesgos del modelo que los genera. Simula mitiga pero no elimina este riesgo.

### 8.3 Validación Necesaria

Los datasets sintéticos deben validarse con:
- Expertos humanos del dominio
- Tests contra datos reales cuando estén disponibles
- Evaluación de impacto en modelos downstream

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| TAXONOMY_TOO_SHALLOW | Profundidad insuficiente | Aumentar depth |
| QUALITY_TOO_LOW | Teacher model weak | Usar modelo mejor |
| DISTRIBUTION_SKEWED | Distribución desbalanceada | Ajustar distribution |
| DUPLICATE_EXAMPLES | Ejemplos muy similares | Aumentar variación |

## 10. Metadatos de Skill

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Inspired by**: Simula (Google Research, 2026)
- **Dependencias**: llm providers, taxonomy builder
- **Tags**: synthetic data, training, simula, data generation