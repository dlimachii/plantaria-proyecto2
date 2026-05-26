# CSS3D

Este ejercicio demuestra una visualizacion CSS3D conectada con el RAG del laboratorio. La idea es que los chunks recuperados por ChromaDB no solo aparezcan como una lista, sino como tarjetas en un espacio 3D. De esta forma se puede explicar visualmente que fragmentos son mas relevantes para una pregunta.

Para usarlo se arranca Plantaria AI Lab con `./scripts/start_ai_lab.sh` y se entra en `http://127.0.0.1:5000/css3d`. La pantalla tiene una pregunta de busqueda y un boton para actualizar la escena. Al enviar la pregunta, se consulta la coleccion RAG, se recuperan los chunks mas parecidos y se representan como tarjetas dentro de un anillo 3D.

La escena usa CSS puro: `perspective`, `transform-style: preserve-3d`, `rotateY`, `translateZ` y una animacion de rotacion. Las tarjetas muestran ranking, similitud y texto del chunk. Al pasar el raton por encima de la escena, la rotacion se pausa para poder leer mejor los fragmentos.

Las tecnologias usadas son Flask para servir la pagina, Python y ChromaDB para recuperar los chunks, y CSS3D para la representacion visual. No se usa una imagen estatica: la escena se genera con datos reales del RAG, por eso cambia cuando cambia la pregunta.

La conexion con IA y RAG esta en que cada tarjeta representa un fragmento que puede servir como contexto para una respuesta generada. Los chunks con mayor similitud son los mas importantes para contestar la pregunta y aparecen dentro del mismo espacio visual. Esto ayuda a entender que el RAG no busca documentos completos, sino partes relevantes.

Como cierre, este bloque cubre la parte visual del examen. Muestra un entorno 3D sencillo, relacionado con el proyecto y conectado al pipeline de IA. En el video se puede escribir una pregunta, actualizar la escena y mostrar como cambian las tarjetas segun los chunks recuperados.
