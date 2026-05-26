# Ollama + Modelos Ollama

Este ejercicio demuestra el uso de un modelo preestablecido de inteligencia artificial ejecutado en local mediante Ollama. La demo forma parte de `Plantaria AI Lab`, una aplicacion Flask local creada para reunir las pruebas de IA del examen en un unico panel. En este apartado el objetivo es escribir una pregunta, elegir un modelo instalado y obtener una respuesta generada sin depender de una API externa.

Para usar el programa primero se arranca el laboratorio con `./scripts/start_ai_lab.sh` y se abre `http://127.0.0.1:5000/ollama`. La pantalla muestra los modelos disponibles en Ollama, por ejemplo `tinyllama:latest`, `qwen2.5:3b-instruct`, `phi3:mini`, `phi4-mini:latest` y `qwen2.5-coder:7b`. El usuario selecciona uno, escribe un prompt y pulsa `Generar respuesta`.

Despues de generar la respuesta, la aplicacion muestra el texto producido por el modelo y varias metricas utiles para defender la eleccion tecnica: tiempo medido, duracion informada por Ollama, tokens generados y velocidad aproximada en tokens por segundo. Esto permite comparar modelos pequenos y rapidos como `tinyllama` con modelos mas potentes pero pesados como `qwen2.5-coder:7b`.

La tecnologia principal usada es Ollama, que expone una API HTTP local en `http://127.0.0.1:11434`. Flask actua como interfaz web y se comunica con los endpoints `/api/tags` para listar modelos y `/api/generate` para generar texto. Todo se ejecuta en local, por lo que los prompts y respuestas no salen del ordenador.

El modelo recomendado para la demo rapida es `qwen2.5:3b-instruct`, porque tiene un equilibrio razonable entre calidad, velocidad y consumo de memoria. Para preguntas de codigo o arquitectura se puede justificar `qwen2.5-coder:7b`, ya que tiene mas parametros y mejor capacidad tecnica, aunque consume mas recursos y responde mas despacio. Para demostrar bajo consumo se puede usar `tinyllama:latest`, menos potente pero muy rapido.

Como cierre, esta demo prueba que la aplicacion puede integrar un modelo local real, medir su comportamiento y justificar su eleccion tecnicamente. El punto importante no es solo obtener una respuesta, sino poder explicar por que se usa un modelo concreto segun potencia, rapidez, memoria y calidad de generacion.
