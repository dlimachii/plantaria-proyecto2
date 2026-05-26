# IA agentica

Este ejercicio demuestra una IA agentica dentro de Plantaria AI Lab. La idea principal es que no se trata de un chat normal, sino de un agente al que se le encomienda una mision completa, por ejemplo auditar si Plantaria local esta lista para presentarse en el examen. A partir de esa mision, el sistema crea un plan, ejecuta acciones y genera un informe final sin pedir instrucciones paso a paso.

Para usar el programa se arranca Plantaria con `./scripts/start_local.sh` y despues el laboratorio con `./scripts/start_ai_lab.sh`. En el navegador se entra en `http://127.0.0.1:5000/agent`, se escribe la mision en el campo principal y se pulsa el boton de ejecucion. La pantalla devuelve el estado final, la confianza, el numero de pasos ejecutados y la duracion total.

Durante la ejecucion se ve un log de acciones. El agente consulta el inventario general de registros, revisa registros pendientes si la mision habla de auditoria o examen, comprueba datos cercanos a Barcelona para validar la parte de mapa y revisa el perfil `plantaria_demo`. Cada paso queda registrado con endpoint, objetivo, estado HTTP y observacion.

Las tecnologias usadas son Flask y Python para la interfaz y el motor del agente, `requests` para llamar a la API REST local de Laravel, y Plantaria como aplicacion externa sobre la que actua el agente. El backend usa los datos reales sembrados en la base local, por lo que el agente no trabaja con respuestas inventadas, sino con informacion que devuelve el SaaS.

La parte agentica se basa en tres piezas: planificacion, ejecucion y evaluacion. Primero el planificador analiza la mision y decide que acciones tienen sentido. Luego ejecuta llamadas autonomas contra la API. Por ultimo combina los resultados en memoria de trabajo y produce un informe con evidencias, recomendaciones y estado final.

Como cierre, este bloque demuestra que una IA puede comportarse como un proceso independiente orientado a objetivos. No espera a que el usuario le pregunte cada cosa, sino que interpreta la mision, actua sobre herramientas reales y decide si el objetivo se ha cumplido. En el video se puede mostrar la mision, el log de pasos y el informe final del agente.
