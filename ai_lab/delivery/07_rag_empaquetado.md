# RAG empaquetado

Este ejercicio empaqueta el RAG en una interfaz Flask pensada para un usuario normal. En vez de tocar codigo o scripts, la persona entra en una pagina web, sube un archivo `.txt` o pega un documento, pulsa un boton y el sistema entrena una coleccion propia en ChromaDB. Despues puede hacer preguntas sobre ese documento desde el navegador.

Para usarlo se arranca Plantaria AI Lab con `./scripts/start_ai_lab.sh` y se entra en `http://127.0.0.1:5000/rag-flask`. La pantalla permite subir un documento de texto, pegar contenido manualmente, elegir una coleccion, ajustar el tamano de chunk, ajustar el solape y elegir cuantos resultados se quieren recuperar. El boton principal hace todo el flujo: entrenar y consultar.

Cuando el usuario entrena su RAG, el programa divide el documento en chunks, genera embeddings locales de 384 dimensiones, guarda los fragmentos en la coleccion seleccionada de ChromaDB y conserva el ultimo documento en `ai_lab/data/rag_user_source.txt`. Tambien mantiene un historial basico en `ai_lab/data/rag_user_history.json`, con coleccion, fecha, numero de chunks y vista previa. Al consultar, la pregunta tambien se convierte en embedding y se devuelven los chunks mas similares.

Las tecnologias usadas son Flask para la interfaz web, Python para el procesamiento del documento, ChromaDB como base vectorial persistente y la misma funcion de embeddings local usada en el RAG raw. La diferencia principal es que aqui la experiencia esta empaquetada para que cualquier usuario pueda entrenar su propio RAG sin conocer la estructura interna.

La pantalla muestra si el RAG se ha entrenado, cuantos chunks se han creado, que base se usa y cuales son los resultados de la consulta. Cada resultado incluye similitud, distancia, texto del chunk y metadatos de fuente. Esto permite comprobar que el sistema esta recuperando informacion del documento que ha cargado el usuario.

Como cierre, este bloque demuestra que el RAG no es solo una prueba tecnica, sino un servicio usable. Cualquier persona puede cargar sus propios apuntes, normas o documentacion y hacer preguntas sobre ese contenido. En el video de examen se puede subir o pegar un documento corto, entrenar el RAG y lanzar una pregunta para ver los fragmentos recuperados.
