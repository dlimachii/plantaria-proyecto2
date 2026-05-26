# RAG + IA

Este ejercicio continua el RAG raw y demuestra la parte que falta para que el resultado sea util para una persona. En la fase anterior ChromaDB devolvia fragmentos crudos, pero en esta pantalla esos chunks se pasan a un modelo de Ollama para generar una respuesta redactada y entendible. Asi se ve la diferencia entre recuperar informacion y explicarla.

Para usarlo se arranca el laboratorio con `./scripts/start_ai_lab.sh` y se entra en `http://127.0.0.1:5000/rag-ai`. El usuario escribe una pregunta, elige un modelo Ollama y decide cuantos chunks quiere usar como contexto. La pantalla puede reindexar el corpus antes de responder, para asegurar que ChromaDB contiene los datos actualizados.

Cuando se ejecuta la demo, primero se consulta ChromaDB con la pregunta. La base vectorial devuelve los chunks mas parecidos, junto con su similitud y distancia. Despues esos fragmentos se insertan en un prompt controlado que pide al modelo responder solo con el contexto recuperado. La salida final ya no son trozos de texto sueltos, sino una explicacion normal.

Las tecnologias usadas son Flask, Python, ChromaDB, los embeddings locales del punto anterior y Ollama como motor de generacion. En las pruebas funciona con `tinyllama:latest`, pero para defender el ejercicio es mejor usar `qwen2.5:3b-instruct`, porque redacta mejor y respeta mas el contexto aunque tarde mas.

La pantalla muestra dos niveles de informacion. Por un lado se ve la respuesta humana generada, el modelo usado, el tiempo de generacion, los tokens y los chunks utilizados. Por otro lado se conservan los chunks crudos que han servido como contexto, de forma que se puede comprobar de donde sale la respuesta y evitar que parezca inventada.

Como cierre, este bloque demuestra un RAG completo desde el punto de vista del usuario final. ChromaDB recupera informacion relevante, pero Ollama la convierte en una respuesta comprensible. En el video del examen se puede mostrar la pregunta, los chunks seleccionados y la respuesta final generada por IA.
