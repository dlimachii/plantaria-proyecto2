# MCP / MiniSaaS

Este ejercicio demuestra el concepto de MCP entendido como conexion entre una IA y una aplicacion real. En Plantaria AI Lab he creado un MiniSaaS local en Flask donde el usuario escribe una pregunta normal, por ejemplo "Muestrame plantas verificadas cerca de Barcelona", y el sistema la convierte en una peticion estructurada contra la API local de Plantaria. Asi se ve claramente la diferencia entre hablar con una IA y conectar esa IA con herramientas reales.

Para usarlo se arranca primero Plantaria en local con `./scripts/start_local.sh`, que deja la API en `http://127.0.0.1:8000/api`. Despues se arranca el laboratorio con `./scripts/start_ai_lab.sh` y se entra en `http://127.0.0.1:5000/mcp`. En la pantalla aparece un campo de texto para escribir la pregunta humana y un boton para convertirla y consultar Plantaria.

Cuando se envia la pregunta, la aplicacion muestra tres fases. Primero se conserva la entrada humana original. Despues aparece la peticion estructurada en JSON, con herramienta, metodo HTTP, endpoint, parametros y motivo de seleccion. Finalmente se muestra el JSON crudo que devuelve el SaaS y una respuesta interpretada en lenguaje normal, por ejemplo una lista resumida de plantas encontradas o los datos principales de un perfil.

Las tecnologias usadas son Flask, Python, requests y la API REST local de Laravel. Las herramientas registradas son `plantaria.records.search`, `plantaria.records.nearby`, `plantaria.records.detail` y `plantaria.profiles.show`. Cada herramienta tiene un contrato claro: nombre, metodo, ruta y parametros, que es la idea central que se quiere demostrar en MCP.

La parte de IA se representa mediante un planificador local de intenciones. Este planificador analiza palabras de la pregunta, detecta si se pide una busqueda general, una busqueda geografica, un detalle por identificador o un perfil de usuario, y construye la llamada correcta. Despues, otra capa interpreta el JSON recibido para que el usuario no tenga que leer datos crudos de API.

Como cierre, el proyecto demuestra que una IA no tiene por que quedarse en una conversacion. Puede actuar como intermediaria entre una persona y una aplicacion: entiende la pregunta, la transforma a una peticion tecnica, ejecuta la herramienta y explica el resultado. En el video de examen se puede mostrar una pregunta real, el JSON de la peticion MCP y la respuesta interpretada de Plantaria.
