# Guia de uso - Plantaria AI Lab

Plantaria AI Lab agrupa las pruebas de inteligencia artificial del examen en una aplicacion Flask local. Para arrancarla junto con el backend de Plantaria:

```bash
./scripts/start_exam_stack.sh
```

Tambien se puede arrancar solo el laboratorio:

```bash
./scripts/start_ai_lab.sh
```

URL principal:

```text
http://127.0.0.1:5000
```

## Rutas de demostracion

```text
/ollama      Ollama + modelos locales
/training    Entrenamiento IA con JSON
/mcp         MCP / MiniSaaS conectado a la API Laravel
/agent       IA agentica con plan, acciones e informe
/rag         RAG raw con ChromaDB
/rag-ai      RAG + IA con Ollama
/rag-flask   RAG empaquetado para documentos de usuario
/css3d       Visualizacion CSS3D conectada al RAG
```

## Pruebas recomendadas

En `/ollama`, seleccionar un modelo instalado, por ejemplo `qwen2.5:3b-instruct` o `tinyllama:latest`, escribir una pregunta sobre Plantaria y generar una respuesta. La pantalla muestra tiempo, tokens y una justificacion tecnica del modelo.

En `/training`, cargar los pares de `ai_lab/training_data/plantaria_qa.json`, entrenar el modelo TF-IDF local y comparar la respuesta antes y despues del entrenamiento.

En `/mcp`, usar una pregunta como:

```text
Muestrame plantas verificadas cerca de Barcelona en un radio de 5 km
```

La pantalla muestra la pregunta humana, la llamada estructurada tipo herramienta, el JSON devuelto por la API de Plantaria y una interpretacion legible.

En `/agent`, ejecutar esta mision:

```text
Audita Plantaria local y dime si la demo esta lista para presentarse en el examen
```

El agente genera un plan, consulta endpoints reales del backend y presenta un informe con evidencias.

En `/rag`, indexar el corpus por defecto y lanzar una pregunta como:

```text
Como funciona la moderacion y el mapa de Plantaria?
```

La demo muestra chunks, similitudes, embeddings locales y persistencia en ChromaDB.

En `/rag-ai`, usar una pregunta parecida y seleccionar un modelo Ollama. La pantalla conserva los chunks recuperados y muestra la respuesta redactada por IA.

En `/rag-flask`, pegar o subir un `.txt`, entrenar la coleccion y hacer una pregunta sobre ese documento. Esto demuestra el RAG empaquetado para usuarios sin tocar codigo.

En `/css3d`, escribir:

```text
Que partes del proyecto explican RAG, mapa y moderacion?
```

La escena genera tarjetas 3D desde chunks reales recuperados por ChromaDB.

## Archivos relevantes para GitHub

```text
ai_lab/app.py
ai_lab/README.md
ai_lab/requirements.txt
ai_lab/templates/
ai_lab/static/
ai_lab/delivery/
ai_lab/rag_sources/
ai_lab/training_data/
```

No se suben `.venv`, `chroma_db`, uploads ni ficheros temporales de `ai_lab/data`, porque son datos generados localmente.
