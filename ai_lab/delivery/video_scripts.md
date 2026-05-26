# Guiones de video - Plantaria AI Lab

Cada guion esta pensado para una captura de pantalla de 1 a 3 minutos.

## 01. Ollama + modelos

Abrir `http://127.0.0.1:5000/ollama`. Mostrar el selector de modelos y explicar que Ollama corre en local en `127.0.0.1:11434`. Elegir `qwen2.5:3b-instruct` si se quiere calidad o `tinyllama:latest` si se quiere rapidez. Escribir una pregunta sobre Plantaria y ejecutar.

Mostrar la respuesta generada, el tiempo, tokens si aparecen y la ficha de justificacion del modelo. Cerrar diciendo que se cumple el requisito porque se usa un modelo preestablecido, local, medible y justificable por potencia, rapidez y memoria.

## 02. Entrenamiento IA con JSON

Abrir `/training`. Mostrar el JSON con parejas `pregunta` y `respuesta`. Pulsar primero `Probar antes` con una pregunta de Plantaria para ver que el sistema responde generico porque no tiene modelo entrenado.

Despues pulsar `Entrenar y comparar`. Mostrar los pares aprendidos, vocabulario, confianza y respuesta despues del entrenamiento. Cerrar explicando que no es fine-tuning pesado, sino entrenamiento minimo local y demostrable con diferencia antes/despues.

## 03. MCP / MiniSaaS

Abrir `/mcp`. Escribir una pregunta humana como `Muestrame plantas verificadas cerca de Barcelona en un radio de 5 km`. Ejecutar y mostrar las tres fases: entrada humana, peticion estructurada y respuesta del SaaS.

Senalar la herramienta elegida, por ejemplo `plantaria.records.nearby`, el endpoint real de Plantaria y el HTTP 200. Cerrar mostrando la respuesta interpretada en lenguaje natural.

## 04. IA agentica

Abrir `/agent`. Escribir la mision `Audita Plantaria local y dime si la demo esta lista para presentarse en el examen`. Ejecutar el agente.

Mostrar el informe final, estado, confianza y numero de pasos. Bajar al log y ensenar que consulta registros, pendientes, mapa y perfil demo. Cerrar diciendo que no es chat, sino un agente que recibe una mision y trabaja solo hasta generar un informe.

## 05. RAG raw

Abrir `/rag`. Mostrar que el documento contiene fuentes reales del proyecto: `README.md`, `docs/API.md` y `backend/README.md`. Mantener chunk size y solape por defecto o ajustarlos ligeramente.

Preguntar algo como `Como funciona la moderacion de Plantaria?` y pulsar `Indexar y consultar`. Mostrar ChromaDB, numero de chunks, similitud, distancia y fragmentos crudos recuperados.

## 06. RAG + IA

Abrir `/rag-ai`. Escribir una pregunta como `Explica como Plantaria modera registros y usa el mapa`. Seleccionar `qwen2.5:3b-instruct` si esta disponible y ejecutar.

Mostrar primero la respuesta humana generada. Despues bajar a los chunks usados como evidencia. Cerrar explicando que el RAG raw recupera contexto y Ollama transforma esos chunks en texto claro.

## 07. RAG empaquetado

Abrir `/rag-flask`. Elegir o mantener la coleccion `plantaria_user_rag`. Pegar un documento corto o subir un `.txt`/`.md`, por ejemplo apuntes sobre una empresa o una norma interna.

Pulsar `Entrenar mi RAG y consultar`. Mostrar los chunks creados, el historial lateral y los resultados de la consulta. Cerrar diciendo que un usuario puede entrenar su propio RAG desde Flask sin tocar codigo.

## 08. CSS3D

Abrir `/css3d`. Escribir una pregunta como `Que chunks explican moderacion mapa y RAG?` y actualizar la escena.

Mostrar el anillo 3D de tarjetas, la similitud de cada chunk y pausar la escena poniendo el cursor encima. Cerrar explicando que cada tarjeta sale de una consulta real a ChromaDB y que CSS3D sirve para visualizar que chunks alimentan el RAG.
