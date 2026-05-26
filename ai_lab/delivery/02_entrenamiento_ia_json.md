# Entrenamiento de IA con JSON

Este ejercicio demuestra un entrenamiento minimo de inteligencia artificial usando parejas de pregunta y respuesta en formato JSON. La demo esta integrada en `Plantaria AI Lab` y se ejecuta completamente en local. El objetivo es que el sistema parta de unos ejemplos, construya un modelo sencillo y muestre una diferencia visible entre el comportamiento antes y despues del entrenamiento.

Para usar el programa se abre `http://127.0.0.1:5000/training`. La pantalla contiene un editor con pares JSON como `pregunta` y `respuesta`, una caja para escribir una pregunta de prueba y varios botones. El boton principal, `Entrenar y comparar`, primero muestra que sin entrenamiento el sistema no tiene conocimiento especifico y despues entrena el modelo con el JSON para responder usando lo aprendido.

El resultado se presenta en dos columnas. En la columna de antes del entrenamiento aparece una respuesta generica indicando que todavia no hay vocabulario ni ejemplos aprendidos. En la columna de despues del entrenamiento aparece la respuesta recuperada desde el par JSON mas parecido, junto con una confianza numerica y la pregunta entrenada que ha coincidido mejor.

La tecnologia usada es Python con Flask para la interfaz y un modelo local TF-IDF implementado en el propio proyecto. Durante el entrenamiento se tokenizan las preguntas, se genera un vocabulario, se calculan pesos IDF y se guarda un vector por cada pregunta. Cuando el usuario hace una pregunta nueva, se vectoriza igual y se calcula similitud coseno contra los ejemplos entrenados.

Este enfoque no pretende ser un fine-tuning pesado de un gran modelo de lenguaje, porque eso requeriria muchos mas recursos y tiempo. La defensa tecnica es que si existe entrenamiento real: antes no hay modelo persistido, despues se crea `data/training_model.json` con vocabulario, pesos y vectores aprendidos desde el JSON. Ese modelo cambia el comportamiento del programa.

Como cierre, la demo cumple el objetivo del examen porque usa parejas pregunta/respuesta en JSON, entrena un sistema minimo y permite observar un diferencial claro antes y despues. Es una forma ligera, reproducible y explicable de demostrar entrenamiento local sin depender de GPU ni servicios externos.
