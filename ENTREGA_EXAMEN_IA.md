# Entrega examen IA - Plantaria AI Lab

Este documento centraliza los apartados de inteligencia artificial preparados en `ai_lab/delivery/`. La aplicacion Flask se arranca desde la raiz con:

```bash
./scripts/start_exam_stack.sh
```

El laboratorio queda disponible en:

```text
http://127.0.0.1:5000
```

## Apartados entregados

1. `ai_lab/delivery/01_ollama_modelos.md` - uso de modelos locales con Ollama, selector de modelo, prompt, respuesta y metricas.
2. `ai_lab/delivery/02_entrenamiento_ia_json.md` - entrenamiento local sencillo con pares pregunta/respuesta en JSON y comparativa antes/despues.
3. `ai_lab/delivery/03_mcp_minisaas.md` - MiniSaaS tipo MCP que transforma preguntas humanas en peticiones estructuradas contra la API de Plantaria.
4. `ai_lab/delivery/04_ia_agentica.md` - agente que recibe una mision, planifica acciones, consulta la API local y genera un informe final.
5. `ai_lab/delivery/05_rag_raw.md` - RAG raw con chunks, embeddings locales, ChromaDB y resultados crudos por similitud.
6. `ai_lab/delivery/06_rag_ia.md` - RAG + IA, usando ChromaDB para recuperar contexto y Ollama para redactar una respuesta final.
7. `ai_lab/delivery/07_rag_empaquetado.md` - RAG empaquetado en Flask para que un usuario suba o pegue documentos y consulte su propia coleccion.
8. `ai_lab/delivery/08_css3d.md` - visualizacion CSS3D conectada al RAG, mostrando tarjetas 3D generadas desde chunks recuperados.

## Guion de video

El guion breve para grabar cada demostracion de 1 a 3 minutos esta en:

```text
ai_lab/delivery/video_scripts.md
```

## Codigo principal

La implementacion esta en:

```text
ai_lab/app.py
ai_lab/templates/
ai_lab/static/
ai_lab/training_data/plantaria_qa.json
ai_lab/rag_sources/
```

Los datos generados por ejecucion local, como `.venv`, ChromaDB persistido, uploads y estado temporal de RAG, estan excluidos por `.gitignore` porque se regeneran al usar la demo.
