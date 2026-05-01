# Continuous Learning Skill - Aprendizaje Continuo

## 1. Propósito

Esta skill permite al agente aprender continuamente mientras el usuario le proporciona acceso. El agente debe ser capaz de absorber nuevo conocimiento, adaptarse a las preferencias del usuario, y mejorar sus respuestas basándose en feedback y corrección.

## 2. Contexto

El agente debe ser capaz de:
- Aprender de documentos proporcionados por el usuario
- Adaptarse a preferencias de estilo y tono
- Recordar correcciones previos
- Actualizar su base de conocimiento
- Mejorar con cada interacción

## 3. Arquitectura de Aprendizaje

```
┌─────────────────────────────────────────────────────────────────┐
│           LEARNING PIPELINE                          │
└─────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────┐
│       INPUT SOURCES                   │
│  • Documentos del usuario            │
│  • Correcciones explícitas          │
│  • Preferencias implícitas         │
│  • Feedback de uso              │
└────────────────┬────────────────┘
                 │
                 ▼
┌────────────────────────────────────┐
│       PROCESSING LAYER               │
│  • Parsing & extraction           │
│  • Embedding generation         │
│  • Pattern identification     │
│  • Preference learning        │
└────────────────┬────────────────┘
                 │
                 ▼
┌────────────────────────────────────┐
│       STORAGE LAYER                │
│  • Knowledge Base              │
│  • User Preferences         │
│  • Correction Log          │
│  • Feedback History       │
└────────────────┬────────────────┘
                 │
                 ▼
┌────────────────────────────────────┐
│       APPLICATION LAYER              │
│  • Context injection          │
│  • Style adaptation         │
│  • Response filtering      │
└─────────────────────────────┬────────┘
                          │
                          ▼
┌────────────────────────────────────┐
│       IMPROVEMENT                   │
│  • Feedback integration       │
│  • Continuous tuning       │
└────────────────────────────────────┘
```

## 4. Componentes Principales

### 4.1 Document Learner

```python
class DocumentLearner:
    def __init__(
        self,
        knowledge_manager: KnowledgeManager,
        embedding_provider: EmbeddingProvider
    ):
        self.knowledge = knowledge_manager
        self.embedding = embedding_provider
    
    async def learn_from_document(
        self,
        document_path: str,
        metadata: dict = None,
        learn_type: str = "full"
    ) -> LearningResult:
        """
        Aprende de un documento proporcionado por el usuario.
        
        learn_type puede ser:
        - "summary": solo resumen
        - "key_points": solo puntos clave
        - "full": documento completo
        """
        
        # Leer documento
        content = await self.read_document(document_path)
        
        if not content:
            raise DocumentReadError(document_path)
        
        # Procesar según tipo
        if learn_type == "summary":
            processed = await self.create_summary(content)
        elif learn_type == "key_points":
            processed = await self.extract_key_points(content)
        else:
            processed = content
        
        # Guardar en knowledge base
        doc = await self.knowledge.save(
            content=processed,
            collection="learned",
            metadata={
                **(metadata or {}),
                "source": "document",
                "document_path": document_path,
                "learn_type": learn_type,
                "original_length": len(content),
                "processed_length": len(processed)
            }
        )
        
        # Identificar patrones
        patterns = await self.identify_patterns(processed)
        
        return LearningResult(
            document_id=doc.id,
            patterns=patterns,
            length_original=len(content),
            length_processed=len(processed)
        )
    
    async def read_document(self, path: str) -> str:
        """Lee documento de various formatos"""
        
        # Determinar tipo por extensión
        ext = path.split('.')[-1].lower()
        
        if ext == 'pdf':
            return await self.read_pdf(path)
        elif ext == 'docx':
            return await self.read_docx(path)
        elif ext == 'md':
            return await self.read_markdown(path)
        elif ext == 'txt':
            return await self.read_text(path)
        elif ext == 'json':
            return await self.read_json(path)
        else:
            # Asumir texto plano
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
    
    async def create_summary(self, content: str) -> str:
        """Crea resumen estructurado del contenido"""
        
        prompt = f"""Analiza el siguiente documento y crea un resumen estructurado.
Identifica:
1. Tema principal
2. Puntos clave
3. Cualquier información específica útil

Documento:
{content[:10000]}  # Limit for LLM

Responde en formato estructurado."""
        
        # Usar LLM para resumir
        result = await llm.complete(prompt)
        
        return result.content
    
    async def extract_key_points(self, content: str) -> str:
        """Extrae puntos clave del contenido"""
        
        prompt = f"""Extrae los puntos más importantes de este documento.
Cada punto debe ser conciso y independiente.

Documento:
{content[:8000]}

Formato de salida:
- Punto 1: ...
- Punto 2: ..."""
        
        result = await llm.complete(prompt)
        
        return result.content
    
    async def identify_patterns(self, content: str) -> list[str]:
        """Identifica patrones en el contenido"""
        
        prompt = f"""Analiza este documento e identifica patrones o frecuente concepts.
Qué temas, conceptos o terms aparecen frecuentemente?

Documento:
{content[:5000]}

Responde como lista de términos relevantes."""
        
        result = await llm.complete(prompt)
        
        # Extraer términos
        patterns = [line.strip('- ') for line in result.content.split('\n') if line.strip()]
        
        return patterns[:10]  # Top 10 patterns
```

### 4.2 Preference Learner

```python
class PreferenceLearner:
    def __init__(
        self,
        db_session: Session,
        embedding_provider: EmbeddingProvider
    ):
        self.db = db_session
        self.embedding = embedding_provider
    
    async def learn_preferences(
        self,
        user_id: str,
        interaction_history: list[Interaction]
    ) -> UserPreferences:
        """
        Aprende preferencias del usuario a partir del historial.
        """
        
        # Analizar patrones de feedback
        positive = [i for i in interaction_history if i.feedback == "positive"]
        negative = [i for i in interaction_history if i.feedback == "negative"]
        neutral = [i for i in interaction_history if i.feedback == "neutral"]
        
        # Estilo de respuestas preferidas
        style_preferences = await self.learn_style(
            positive_messages=[i.response for i in positive],
            negative_messages=[i.response for i in negative]
        )
        
        # Temas de interés
        topics = await self.learn_topics(interaction_history)
        
        # Comportamiento preferido
        behavior = await self.learn_behavior(
            positive_responses=[i.response for i in positive],
            negative_responses=[i.response for i in negative]
        )
        
        # Guardar preferencias
        prefs = UserPreferences(
            user_id=user_id,
            style=style_preferences,
            topics=topics,
            behavior=behavior,
            source_interactions=len(interaction_history)
        )
        
        await self.save_preferences(prefs)
        
        return prefs
    
    async def learn_style(
        self,
        positive_messages: list[str],
        negative_messages: list[str]
    ) -> StylePreferences:
        """Aprende preferencias de estilo"""
        
        if not positive_messages:
            return StylePreferences()
        
        # Analizar con LLM
        prompt = f"""Analiza los siguientes ejemplos de respuestas que al usuario le gustaron.
Identifica el estilo típico: longitud, formalidad, estructura, tono.

Ejemplos positivos:
{chr(10).join(positive_messages[:5])}

Ejemplos negativos (que no funcionan):
{chr(10).join(negative_messages[:3]) if negative_messages else "NINGUNO"}

Responde en JSON:
{{
  "typical_length": "corto/medio/largo",
  "formality": "formal/informal/neutral",
  "structure": " párrafos/listas/ninguna",
  "tone": "amigable/profesional/-directo",
  "includes_code": true/false,
  "includes_examples": true/false
}}"""
        
        result = await llm.complete(prompt)
        prefs = StylePreferences.parse(result.content)
        
        return prefs
    
    async def learn_topics(self, history: list[Interaction]) -> list[str]:
        """Identifica temas de interés"""
        
        # Obtener todos los prompts
        prompts = [i.prompt for i in history if i.prompt]
        
        if len(prompts) < 3:
            return []
        
        prompt = f"""Analiza los intereses del usuario basándote en sus preguntas.
Cuáles son los temas principales?

Preguntas:
{chr(10).join(prompts[-20:])}  # Últimas 20

Responde como lista de temas."""
        
        result = await llm.complete(prompt)
        
        topics = [t.strip() for t in result.content.split('\n') if t.strip()]
        
        return topics[:10]
    
    async def learn_behavior(
        self,
        positive_responses: list[str],
        negative_responses: list[str]
    ) -> BehaviorPreferences:
        """Aprende comportamiento preferido"""
        
        prompt = f"""Analiza qué funciona y qué no.
Qué hace el agente cuando tiene éxito?

Éxito:
{chr(10).join(positive_responses[:3])}

Fracaso:
{chr(10).join(negative_responses[:3]) if negative_responses else "NINGUNO"}

Responde en JSON:
{{
  "uses_greetings": true/false,
  "provides_context": true/false,
  "asks_clarifications": true/false,
  "explains_reasoning": true/false,
  "gives_direct_answers": true/false
}}"""
        
        result = await llm.complete(prompt)
        behavior = BehaviorPreferences.parse(result.content)
        
        return behavior
    
    async def save_preferences(self, prefs: UserPreferences):
        """Guarda preferencias en DB"""
        
        existing = self.db.query(UserPreferencesTable).filter_by(
            user_id=prefs.user_id
        ).first()
        
        if existing:
            existing.style = prefs.style.to_json()
            existing.topics = prefs.topics
            existing.behavior = prefs.behavior.to_json()
            existing.source_interactions = prefs.source_interactions
        else:
            row = UserPreferencesTable(
                user_id=prefs.user_id,
                style=prefs.style.to_json(),
                topics=prefs.topics,
                behavior=prefs.behavior.to_json(),
                source_interactions=prefs.source_interactions
            )
            self.db.add(row)
        
        self.db.commit()
```

### 4.3 Correction Handler

```python
class CorrectionHandler:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    async def record_correction(
        self,
        user_id: str,
        original_response: str,
        corrected_response: str,
        explanation: str = None
    ) -> Correction:
        """
        Registra una corrección del usuario para aprendizaje.
        """
        
        # Calcular diferencia
        diff_analysis = self.analyze_correction(
            original_response,
            corrected_response
        )
        
        correction = Correction(
            user_id=user_id,
            original_response=original_response,
            corrected_response=corrected_response,
            diff_analysis=diff_analysis,
            explanation=explanation,
            created_at=datetime.utcnow()
        )
        
        # Guardar
        self.db.add(correction)
        self.db.commit()
        
        # Actualizar modelo de preferencias
        await self.update_learning(correction)
        
        return correction
    
    async def apply_corrections_to_context(
        self,
        context: list[Message],
        user_id: str
    ) -> list[Message]:
        """
        Aplica correcciones previas al contexto.
        """
        
        corrections = self.db.query(Correction).filter_by(
            user_id=user_id
        ).order_by(Correction.created_at.desc()).limit(10).all()
        
        if not corrections:
            return context
        
        # Agregar como system prompt
        correction_text = self.format_corrections(corrections)
        
        # Insertar en context
        context.append(Message(
            role="system",
            content=f"Correcciones previas que debes aplicar: {correction_text}"
        ))
        
        return context
    
    async def update_learning(self, correction: Correction):
        """
        Aprende de la corrección para futuro.
        """
        
        # Identificar patrón
        if "más" in correction.diff_analysis or "menos" in correction.diff_analysis:
            # Actualizar preferences
            pass
        
        # Marcar para no repetir errores similares
        # (implementar con embeddings)
```

### 4.4 Feedback Integration

```python
class FeedbackIntegrator:
    def __init__(self, db_session: Session):
        self.db = db_session
    
    async def record_feedback(
        self,
        user_id: str,
        response_id: str,
        helpful: bool,
        reason: str = None
    ) -> Feedback:
        """Registra feedback del usuario"""
        
        feedback = Feedback(
            user_id=user_id,
            response_id=response_id,
            helpful=helpful,
            reason=reason
        )
        
        self.db.add(feedback)
        self.db.commit()
        
        # Actualizar métricas
        await self.update_metrics(user_id, helpful)
        
        return feedback
    
    async def get_feedback_summary(
        self,
        user_id: str,
        days: int = 30
    ) -> dict:
        """Obtiene resumen de feedback reciente"""
        
        since = datetime.utcnow() - timedelta(days=days)
        
        feedbacks = self.db.query(Feedback).filter(
            Feedback.user_id == user_id,
            Feedback.created_at >= since
        ).all()
        
        total = len(feedbacks)
        positive = sum(1 for f in feedbacks if f.helpful)
        
        return {
            "total": total,
            "positive": positive,
            "negative": total - positive,
            "positive_rate": positive / total if total > 0 else 0
        }
    
    async def learn_from_feedback(
        self,
        user_id: str
    ) -> dict:
        """
        Aprende de patrones de feedback.
        """
        
        feedbacks = self.db.query(Feedback).filter_by(
            user_id=user_id
        ).order_by(Feedback.created_at.desc()).limit(50).all()
        
        if len(feedbacks) < 10:
            return {}
        
        # Analizar patrones
        prompt = f"""Analiza el feedback del usuario.
Identifica patrones en qué respuestas funcionan.

Feedback reciente:
{chr(10).join([
    f" {'✓' if f.helpful else '✗'}" + (f" - {f.reason}" if f.reason else "")
    for f in feedbacks[-20:]
])}

Qué patrones observas?"""
        
        result = await llm.complete(prompt)
        
        return {"patterns": result.content}
```

## 5. Entradas Esperadas

- `document` o `path`: documento a aprender
- `interaction`: interacción para analizar
- `correction`: corrección explícita
- `feedback`: feedback implícito

## 6. Salidas Esperadas

- `learning_result`: resultado del aprendizaje
- `preferences`: preferencias aprendidas
- `improvement`: áreas de mejora

## 7. Flujo de Aprendizaje

### 7.1 Aprendizaje de Documento

```
1. Usuario proporciona documento
2. DocumentLearner procesa documento
3. Extrae contenido relevante
4. Identifica patrones
5. Guarda en Knowledge Base
6. Actualiza embeddings
```

### 7.2 Aprendizaje de Preferencias

```
1. Analizar historial de interacciones
2. PreferenceLearner identifica patrones
3. Genera perfil de preferencias
4. Guarda en DB
5. Aplica en próximas respuestas
```

### 7.3 Aprendizaje de Correcciones

```
1. Usuario corrige respuesta
2. CorrectionHandler registra corrección
3. Analiza diferencia
4. Actualiza aprendizaje
5. Aplica en contexto futuro
```

## 8. Integración con Contexto

### 8.1 Inyección de Contexto

```python
class ContextInjector:
    def __init__(self, kb: KnowledgeManager, prefs: PreferenceLearner):
        self.kb = kb
        self.prefs = prefs
    
    async def build_context(
        self,
        user_id: str,
        system_prompt: str = None
    ) -> list[Message]:
        """Construye contexto completo para el agente"""
        
        messages = []
        
        # System prompt base
        if system_prompt:
            messages.append(Message(role="system", content=system_prompt))
        
        # Preferencias del usuario
        preferences = await self.prefs.get_preferences(user_id)
        if preferences:
            pref_prompt = self.format_preferences(preferences)
            messages.append(Message(role="system", content=pref_prompt))
        
        # Conocimiento relevante
        # (obtener de knowledge base si es relevante)
        
        return messages
    
    def format_preferences(self, prefs: UserPreferences) -> str:
        """Formatea preferencias para context"""
        
        return f"""Preferencias del usuario:
- Estilo: {prefs.style.typical_length}, {prefs.style.formality}
- Temas de interés: {', '.join(prefs.topics[:5])}
- Comportamiento: {prefs.behavior}
"""
```

## 9. Casos de Uso

### 9.1 Aprender de Documento

```python
# Profesor proporcionando material
await learner.learn_from_document(
    document_path="/path/to/course/material.pdf",
    metadata={
        "course": "Machine Learning",
        "level": "intermediate",
        "source": "user_provided"
    },
    learn_type="key_points"
)
```

### 9.2 Corregir Respuesta

```python
# Usuario corrige respuesta
await correction_handler.record_correction(
    user_id="user-123",
    original_response="Python es mejor que Java",
    corrected_response="Java tiene mejor rendimiento pero Python es más legible",
    explanation="Era una généralización incorrecta"
)
```

### 9.3 Feedback

```python
# Feedback implícito
await feedback_integrator.record_feedback(
    user_id="user-123",
    response_id="resp-456",
    helpful=True,
    reason="Muy útil el ejemplo de código"
)
```

### 9.4 Aprender Preferencias

```python
# Después de suficiente interacción
prefs = await preference_learner.learn_preferences(
    user_id="user-123",
    interaction_history=history
)

# Ahora usar en cada respuesta
context = await context_injector.build_context("user-123")
```

## 10. Métricas de Aprendizaje

| Métrica | Descripción |
|---------|-------------|
| `learning_documents_total` | Documentos aprendidos |
| `learning_corrections_total` | Correcciones registradas |
| `learning_feedback_total` | Feedback recibido |
| `learning_preferences_detected` | Preferences identificadas |
| `learning_improvement_rate` | Mejora en feedback positivo |

## 11. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| DOCUMENT_TOO_LARGE | Documento mayor a límite | Resumir en vez de full |
| DOCUMENT_UNREADABLE | Formato no soportado | Verificar extensión |
| NO_INTERACTIONS | Historial vacío | Esperar más interacciones |
| PREFERENCE_CHANGE | Usuario cambió preferencias | Re-aprender automáticamente |

## 12. Metadatos de Skill

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: knowledge base, llm providers
- **Tags**: learning, preferences, feedback, continuous