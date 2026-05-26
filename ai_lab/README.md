# Plantaria AI Lab

Laboratorio Flask local para preparar las preguntas de IA del examen.

Arranque:

```bash
../scripts/start_ai_lab.sh
```

Arranque completo para el examen desde la raiz de `Proyecto2`:

```bash
./scripts/start_exam_stack.sh
```

URL:

```text
http://127.0.0.1:5000
```

## Demos implementadas

### 1. Ollama + modelos

Ruta:

```text
http://127.0.0.1:5000/ollama
```

Permite elegir un modelo instalado en Ollama, escribir un prompt, generar una
respuesta y ver metricas basicas de tiempo/tokens. Tambien muestra una
justificacion tecnica del modelo en terminos de potencia, rapidez, memoria y
calidad de generacion.

Modelos detectados en este equipo durante la preparacion:

- `tinyllama:latest`
- `qwen2.5:3b-instruct`
- `phi3:mini`
- `phi4-mini:latest`
- `qwen2.5-coder:7b`

Si Ollama no responde:

```bash
ollama serve
```

### 2. Entrenamiento IA con JSON

Ruta:

```text
http://127.0.0.1:5000/training
```

Permite editar pares pregunta/respuesta en JSON, entrenar un modelo local
TF-IDF y comparar el resultado antes y despues del entrenamiento.

Archivos principales:

- `training_data/plantaria_qa.json`: ejemplos de entrenamiento.
- `data/training_model.json`: modelo entrenado y persistido.

### 3. MCP / MiniSaaS

Ruta:

```text
http://127.0.0.1:5000/mcp
```

Permite escribir una pregunta humana, transformarla en una llamada estructurada
tipo herramienta MCP, consultar la API local de Plantaria y convertir el JSON
crudo en una respuesta explicada.

Herramientas incluidas:

- `plantaria.records.search`: busqueda general de registros.
- `plantaria.records.nearby`: busqueda por coordenadas y radio.
- `plantaria.records.detail`: detalle por `public_id`.
- `plantaria.profiles.show`: perfil publico por `handle`.

### 4. IA agentica

Ruta:

```text
http://127.0.0.1:5000/agent
```

Permite encomendar una mision a un agente no conversacional. El agente crea un
plan de acciones, consulta Plantaria local, conserva un log auditable y redacta
un informe final con evidencias y recomendaciones.

Comprobaciones incluidas:

- inventario general de registros;
- registros pendientes;
- registros cercanos a Barcelona para validar el mapa;
- perfil publico `plantaria_demo`.

### 5. RAG raw

Ruta:

```text
http://127.0.0.1:5000/rag
```

Permite indexar un documento largo, partirlo en chunks con solape, generar
embeddings locales, guardarlos en ChromaDB y consultar los fragmentos crudos mas
similares a una pregunta.

Archivos principales:

- `../README.md`, `../docs/API.md` y `../backend/README.md`: fuentes reales usadas por defecto.
- `rag_sources/plantaria_corpus.txt`: corpus largo de respaldo.
- `chroma_db/`: base vectorial persistente de ChromaDB.
- `data/rag_last_source.txt`: ultimo corpus indexado desde la interfaz.

### 6. RAG + IA

Ruta:

```text
http://127.0.0.1:5000/rag-ai
```

Recupera chunks desde ChromaDB y los pasa a un modelo de Ollama para generar
una respuesta humana. La pantalla mantiene visibles los chunks crudos para poder
explicar de donde sale la respuesta final.

Modelo recomendado para grabar la demo:

```text
qwen2.5:3b-instruct
```

### 7. RAG empaquetado

Ruta:

```text
http://127.0.0.1:5000/rag-flask
```

Interfaz Flask para que un usuario pueda subir un `.txt` o pegar un documento,
entrenar una coleccion propia en ChromaDB y consultar chunks relevantes desde
el navegador.

Archivos principales:

- `data/rag_user_source.txt`: ultimo documento entrenado por el usuario.
- `data/rag_user_history.json`: historial basico de documentos entrenados.
- selector de coleccion, por defecto `plantaria_user_rag`.

### 8. CSS3D

Ruta:

```text
http://127.0.0.1:5000/css3d
```

Visualizacion 3D con CSS puro conectada al RAG. Cada tarjeta representa un
chunk recuperado desde ChromaDB y muestra ranking, similitud y texto del
fragmento.
