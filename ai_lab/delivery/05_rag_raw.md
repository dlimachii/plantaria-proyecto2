# RAG raw

Este ejercicio demuestra un RAG en su fase mas tecnica: recuperacion de fragmentos crudos. En Plantaria AI Lab he creado una pantalla donde se pega o carga un documento largo sobre el proyecto, se divide en chunks, se generan embeddings locales y se guardan en una base vectorial ChromaDB. Despues se hace una pregunta y la base devuelve los fragmentos mas parecidos.

Para usarlo se arranca el laboratorio con `./scripts/start_ai_lab.sh` y se entra en `http://127.0.0.1:5000/rag`. La pantalla carga por defecto documentos reales del proyecto, como `README.md`, `docs/API.md` y `backend/README.md`, aunque tambien permite editar el texto. El usuario puede ajustar el tamano de chunk, el solape entre chunks y el numero de resultados que quiere recuperar.

Cuando se pulsa "Indexar y consultar", el programa parte el texto en ventanas de palabras con solape. A cada fragmento se le calcula un embedding local de 384 dimensiones y se guarda en ChromaDB dentro de `ai_lab/chroma_db`. Despues la pregunta tambien se convierte en embedding y ChromaDB devuelve los chunks con menor distancia vectorial.

Las tecnologias usadas son Flask para la interfaz, Python para el procesamiento, ChromaDB como base vectorial persistente y una funcion local de embeddings basada en hashing semantico. Esta funcion convierte tokens, sinonimos y combinaciones de palabras en vectores normalizados, suficiente para demostrar el pipeline completo sin depender de descargar un modelo pesado.

La salida de esta pantalla es intencionadamente cruda. El usuario ve el ranking, la similitud, la distancia, los metadatos del chunk y el texto exacto recuperado. Por ejemplo, si se pregunta por moderacion, el sistema recupera el fragmento donde se habla de registros pendientes, verificados y rechazados.

Como cierre, este bloque demuestra la base de un RAG: documentos largos, troceado, embeddings, persistencia en ChromaDB y busqueda por similitud. Todavia no se genera una respuesta final humana; eso queda para el siguiente ejercicio, donde los chunks recuperados se pasaran a una IA para redactar una respuesta entendible.
