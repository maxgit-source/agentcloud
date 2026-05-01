# Browser Agent Skill - Capacidades de Navegación e Investigación

## 1. Propósito

Esta skill permite al agente navegar por internet, investigar contenido web, extraer información y mantener sesiones de navegación. El agente debe ser capaz de buscar, explorar y extraer datos de cualquier fuente web accesible.

## 2. Contexto

El agente necesita capacidades de navegación para:
- Investigación activa: buscar información actualizada
- Verificación: confirmar hechos en fuentes originales
- Extracción: obtener datos de páginas específicas
- Monitoreo: observar cambios en fuentes

## 3. Responsabilidades Principales

### 3.1 Motor de Búsqueda

```python
class SearchEngine:
    def __init__(self, provider: str = "exa"):
        self.providers = {
            "exa": ExaSearch(),
            " tavily": TavilySearch(),
            "serper": SerperSearch(),
            "duckduckgo": DuckDuckGoSearch(),
        }
        self.current = self.providers.get(provider)
    
    async def search(
        self,
        query: str,
        num_results: int = 10,
        date_range: str = None,
        category: str = None
    ) -> list[SearchResult]:
        # Búsqueda multi-proveedor con fallback
        for provider_name, provider in self.providers.items():
            try:
                results = await provider.search(
                    query=query,
                    num_results=num_results,
                    date_range=date_range,
                    category=category
                )
                return results
            except Exception:
                continue
        
        raise AllSearchProvidersFailed()
```

### 3.2 Navegador Headless

```python
class Browser:
    def __init__(self, headless: bool = True):
        self.options = Options()
        if headless:
            self.options.add_argument("--headless=new")
        
        self.options.add_argument("--disable-blink-features=AutomationControlled")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--no-sandbox")
        
        self.driver = None
    
    async def navigate(self, url: str) -> str:
        """Navegar a URL y obtener HTML"""
        self.driver.get(url)
        return self.driver.page_source
    
    async def click(self, selector: str, index: int = 0):
        """Hacer click en elemento"""
        element = self.driver.find_elements(By.CSS_SELECTOR, selector)[index]
        element.click()
    
    async def type(self, selector: str, text: str, clear_first: bool = True):
        """Escribir en campo"""
        element = self.driver.find_element(By.CSS_SELECTOR, selector)
        if clear_first:
            element.clear()
        element.send_keys(text)
    
    async def submit(self, selector: str = None):
        """Enviar formulario"""
        if selector:
            self.driver.find_element(By.CSS_SELECTOR, selector).submit()
        else:
            # Submit the first form in the page
            self.driver.find_elements(By.TAG_NAME, "form")[0].submit()
    
    async def screenshot(self) -> bytes:
        """Capturar screenshot"""
        return self.driver.get_screenshot_as_png()
```

### 3.3 Extracción de Contenido

```python
class ContentExtractor:
    def __init__(self):
        self.parsers = {
            "html": HTMLParser(),
            "markdown": MarkdownParser(),
            "json": JSONParser(),
            "pdf": PDFParser(),
            "doc": DocParser(),
        }
    
    async def extract(
        self,
        url: str,
        extraction_type: str = "markdown",
        selectors: dict = None,
        max_length: int = 50000
    ) -> ExtractionResult:
        # Obtener contenido
        html = await browser.navigate(url)
        
        # Parsear según tipo
        parser = self.parsers.get(extraction_type, HTMLParser())
        content = parser.parse(html, selectors or DEFAULT_SELECTORS)
        
        # Truncar si es necesario
        if len(content) > max_length:
            content = content[:max_length] + "\n\n[...truncated...]"
        
        return ExtractionResult(
            url=url,
            content=content,
            type=extraction_type,
            length=len(content),
            metadata=self.extract_metadata(html)
        )
```

### 3.4 Scraping Estructurado

```python
class StructuredScraper:
    async def scrape(
        self,
        url: str,
        schema: dict
    ) -> dict:
        """Scraping con schema definido"""
        html = await browser.navigate(url)
        
        # Usar selectores del schema
        result = {}
        for field, selector in schema.items():
            try:
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                result[field] = element.text
            except NoSuchElementException:
                result[field] = None
        
        return result
```

## 4. Entradas Esperadas

- `query` o `url`: búsqueda o URL específica
- `extraction_type`: tipo de extracción
- `selectors`: selectores CSS/XPath
- `max_results`: máxima resultados
- `date_range`: filtro temporal

## 5. Salidas Esperadas

- `results`: lista de SearchResult o ExtractionResult
- `sources`: fuentes utilizadas
- `metadata`: metadatos de extracción

## 6. Flujo Operativo

```
1. Recibir request (search/navigate/extract)
2. Ejecutar búsqueda o navegación
3. Extraer contenido relevante
4. Procesar y formatear
5. Devolver resultados estructurados
6. Almacenar en knowledge base (opcional)
```

## 7. Casos de Uso

### 7.1 Búsqueda Web

```python
# Búsqueda simple
results = await search_engine.search(
    query="últimas noticias sobre IA 2026",
    num_results=10,
    date_range="week"  # última semana
)

# Procesar resultados
for result in results:
    print(f"Title: {result.title}")
    print(f"URL: {result.url}")
    print(f"Snippet: {result.snippet}")
```

### 7.2 Extracción de Página

```python
# Extraer contenido de artículo
article = await extractor.extract(
    url="https://example.com/2026/01/article",
    extraction_type="markdown",
    selectors={
        "title": "article h1",
        "content": "article .content",
        "author": "article .author",
        "date": "article .date"
    }
)

print(article.content)
```

### 7.3 Extracción de Datos Estructurados

```python
# Scraping de tabla/shop
products = await scraper.scrape(
    url="https://shop.example.com/products",
    schema={
        "name": ".product-card h3",
        "price": ".product-card .price",
        "availability": ".product-card .stock"
    }
)

print(products)
```

### 7.4 Investigación Completa

```python
async def research(topic: str, depth: int = 3) -> ResearchReport:
    # Búsqueda inicial
    results = await search_engine.search(topic, num_results=20)
    
    # Filtrar fuentes confiables
    reliable = [r for r in results if r.trust_score > 0.7]
    
    # Extraer de cada fuente
    for source in reliable[:depth]:
        content = await extractor.extract(source.url)
        # Procesar contenido
        insights = await agent.process(content, task="extract_insights")
        source.insights = insights
    
    # Compilar reporte
    return ResearchReport(
        topic=topic,
        sources=reliable,
        summary=create_summary(reliable),
        insights=insights
    )
```

## 8. Rate Limiting y ética

### 8.1 Respeto de Robots.txt

```python
class RespectfulBrowser:
    async def can_fetch(self, url: str) -> bool:
        parsed = urlparse(url)
        try:
            robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
            async with aiohttp.ClientSession() as session:
                async with session.get(robots_url) as resp:
                    if resp.status == 404:
                        return True  # Default allow
                    
                    content = await resp.text()
                    parser = RobotFileParser()
                    parser.parse(content.split('\n'))
                    return parser.can_fetch("*", "/")
        except Exception:
            return True  # Default allow on error
```

### 8.2 Rate Limiting

```python
class RateLimitedBrowser:
    def __init__(self):
        self.requests_per_second = 1  # Máximo 1 request/segundo
        self.last_request = None
    
    async def throttle(self):
        if self.last_request:
            elapsed = time.time() - self.last_request
            if elapsed < self.requests_per_second:
                await asyncio.sleep(self.requests_per_second - elapsed)
        self.last_request = time.time()
```

## 9. Errores y Casos Límite

| Error | Causa | Remedio |
|-------|------|--------|
| NO_RESULTS | Sin resultados | Reformular query |
| TIMEOUT | Página lenta | Aumentar timeout |
| BLOCKED | Detección de bot | Rotar user agent |
| CAPTCHA | Requiere validación | Manual intervention |
| RATE_LIMITED | Demasiadas requests | Backoff |

## 10. Almacenamiento

### 10.1 Guardar Resultados

```python
class BrowserStorage:
    async def save_research(
        self,
        query: str,
        results: list[SearchResult],
        content: dict
    ):
        document = {
            "type": "research",
            "query": query,
            "timestamp": datetime.utcnow().isoformat(),
            "results": [r.dict() for r in results],
            "content": content
        }
        
        await kb.save(document)
```

## 11. Metadatos de Skill

- **Versión**: 1.0.0
- **Autor**: AgentCloud
- **Dependencias**: playwright, beautifulsoup4, aiohttp
- **Tags**: browser, scraping, research, web