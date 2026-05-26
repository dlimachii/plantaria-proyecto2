from __future__ import annotations

import json
import math
import os
import re
import shutil
import time
import hashlib
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from flask import Flask, jsonify, render_template, request


LAB_DIR = Path(__file__).resolve().parent
PROJECT_DIR = LAB_DIR.parent
TRAINING_DATA_PATH = LAB_DIR / "training_data" / "plantaria_qa.json"
TRAINING_MODEL_PATH = LAB_DIR / "data" / "training_model.json"
RAG_SOURCE_PATH = LAB_DIR / "rag_sources" / "plantaria_corpus.txt"
RAG_LAST_SOURCE_PATH = LAB_DIR / "data" / "rag_last_source.txt"
RAG_INDEX_STATE_PATH = LAB_DIR / "data" / "rag_index_state.json"
CHROMA_PATH = LAB_DIR / "chroma_db"
RAG_COLLECTION_NAME = "plantaria_rag_raw"
CUSTOM_RAG_SOURCE_PATH = LAB_DIR / "data" / "rag_user_source.txt"
CUSTOM_RAG_HISTORY_PATH = LAB_DIR / "data" / "rag_user_history.json"
CUSTOM_RAG_COLLECTION_NAME = "plantaria_user_rag"
DEFAULT_MCP_QUESTION = "Muestrame plantas verificadas cerca de Barcelona en un radio de 5 km"
DEFAULT_AGENT_MISSION = "Audita Plantaria local y dime si la demo esta lista para presentarse en el examen"
DEFAULT_RAG_QUERY = "Como funciona la moderacion y el mapa de Plantaria?"
DEFAULT_RAG_AI_QUERY = "Explica de forma clara como Plantaria usa moderacion, mapa y RAG"
DEFAULT_RAG_FLASK_QUERY = "Resume las ideas principales del documento"
DEFAULT_CSS3D_QUERY = "Que partes del proyecto explican RAG, mapa y moderacion?"
RAG_INDEX_LOCK = threading.RLock()


@dataclass(frozen=True)
class LabSection:
    key: str
    title: str
    exam_label: str
    route: str
    summary: str
    status: str
    goals: tuple[str, ...]


SECTIONS: tuple[LabSection, ...] = (
    LabSection(
        key="ollama",
        title="Ollama + modelos",
        exam_label="Sistemas de gestion empresarial",
        route="/ollama",
        summary="Uso local de un modelo preestablecido con medicion basica y justificacion tecnica.",
        status="Implementado: selector, prompt, respuesta y metricas",
        goals=(
            "Conectar con Ollama local en 127.0.0.1:11434.",
            "Permitir elegir modelo y lanzar prompts.",
            "Mostrar tiempo de respuesta y motivo de eleccion del modelo.",
        ),
    ),
    LabSection(
        key="training",
        title="Entrenamiento IA con JSON",
        exam_label="Sistemas de gestion empresarial",
        route="/training",
        summary="Entrenamiento minimo con pares pregunta/respuesta y comparativa antes/despues.",
        status="Implementado: entrenamiento TF-IDF local con JSON",
        goals=(
            "Cargar pares pregunta/respuesta desde JSON.",
            "Entrenar un recuperador o clasificador simple.",
            "Comparar una respuesta antes y despues del entrenamiento.",
        ),
    ),
    LabSection(
        key="mcp",
        title="MCP / MiniSaaS",
        exam_label="Sistemas de gestion empresarial",
        route="/mcp",
        summary="Pregunta humana transformada en peticion a Plantaria, respuesta de API e interpretacion IA.",
        status="Implementado: planificador de herramientas, llamada API e interpretacion",
        goals=(
            "Definir herramientas/endpoints disponibles.",
            "Transformar lenguaje natural a una peticion estructurada.",
            "Consultar Plantaria local e interpretar el resultado.",
        ),
    ),
    LabSection(
        key="agent",
        title="IA agentica",
        exam_label="Sistemas de gestion empresarial",
        route="/agent",
        summary="Agente no conversacional que recibe una mision y ejecuta pasos autonomos.",
        status="Implementado: agente autonomo con plan, acciones y reporte",
        goals=(
            "Recibir una mision concreta.",
            "Ejecutar comprobaciones contra Plantaria local.",
            "Generar un informe final con log de acciones.",
        ),
    ),
    LabSection(
        key="rag",
        title="RAG raw",
        exam_label="Programacion de servicios y procesos",
        route="/rag",
        summary="Chunks, embeddings, ChromaDB y busqueda semantica con salida cruda.",
        status="Implementado: chunks, embeddings locales, ChromaDB y query raw",
        goals=(
            "Partir documentos largos en chunks.",
            "Generar embeddings.",
            "Guardar y consultar similitud semantica en ChromaDB.",
        ),
    ),
    LabSection(
        key="rag_ai",
        title="RAG + IA",
        exam_label="Programacion de servicios y procesos",
        route="/rag-ai",
        summary="Uso de chunks recuperados para crear una respuesta humana con IA.",
        status="Implementado: recuperacion ChromaDB + respuesta Ollama",
        goals=(
            "Recuperar chunks relevantes.",
            "Pasarlos a un modelo de IA.",
            "Generar una respuesta final clara y citada.",
        ),
    ),
    LabSection(
        key="rag_flask",
        title="RAG empaquetado",
        exam_label="Programacion de servicios y procesos",
        route="/rag-flask",
        summary="Interfaz Flask para que cualquier usuario pueda crear y consultar su propio RAG.",
        status="Implementado: interfaz Flask para entrenar un RAG propio",
        goals=(
            "Pegar o subir documentos.",
            "Indexarlos desde la interfaz web.",
            "Consultar una coleccion propia desde navegador.",
        ),
    ),
    LabSection(
        key="css3d",
        title="CSS3D",
        exam_label="Programacion de servicios y procesos",
        route="/css3d",
        summary="Visualizacion 3D de chunks y similitudes para explicar RAG de forma visual.",
        status="Implementado: escena CSS3D conectada a chunks RAG",
        goals=(
            "Representar chunks como tarjetas 3D.",
            "Resaltar resultados mas similares tras una pregunta.",
            "Conectar la visualizacion con el RAG del laboratorio.",
        ),
    ),
)

DEFAULT_OLLAMA_PROMPT = (
    "Explica en 4 frases que es Plantaria y por que una app local con IA "
    "puede ser util para preparar un examen."
)

OLLAMA_DEMO_CONTEXT = """
Eres un asistente tecnico para una demo de examen. Responde siempre en espanol.

Contexto real del proyecto:
Plantaria es una aplicacion local formada por un backend Laravel y una app Android.
Sirve para registrar plantas geolocalizadas con foto, mapa, observaciones, usuarios,
moderacion y panel de administracion. Plantaria AI Lab es el laboratorio Flask del
proyecto para demostrar Ollama, entrenamiento con JSON, MCP, IA agentica, RAG,
RAG con IA, RAG empaquetado y CSS3D.

No digas que Plantaria es una plataforma de cursos online, libros, simulados o
estadisticas educativas. Si el usuario pregunta algo que no esta en el contexto,
indica que no hay informacion suficiente.
""".strip()

DEFAULT_TRAINING_QUESTION = "Que tecnologias usa Plantaria?"

MODEL_NOTES: dict[str, dict[str, str]] = {
    "qwen2.5-coder:7b": {
        "potencia": "Modelo de 7.6B parametros orientado a codigo y razonamiento tecnico. Es el mas fuerte de los instalados para explicar APIs, SQL y arquitectura.",
        "rapidez": "Mas lento que modelos pequenos, pero razonable en local si se busca mejor calidad de respuesta.",
        "memoria": "Ocupa unos 4.4 GiB en disco en cuantizacion Q4_K_M; requiere mas RAM que las alternativas mini.",
        "generacion": "Buena opcion para respuestas tecnicas, transformacion de preguntas a peticiones y explicaciones de codigo.",
    },
    "qwen2.5:3b-instruct": {
        "potencia": "Modelo instruct de 3.1B parametros, equilibrado para preguntas generales y explicaciones cortas.",
        "rapidez": "Mas rapido que el modelo coder de 7B y suficientemente estable para una demo en directo.",
        "memoria": "Ocupa cerca de 1.8 GiB en disco en cuantizacion Q4_K_M, por eso es comodo para un portatil.",
        "generacion": "Buena opcion por defecto para contestar preguntas humanas sin consumir tantos recursos.",
    },
    "phi4-mini:latest": {
        "potencia": "Modelo compacto de 3.8B parametros, util para razonamiento general con coste moderado.",
        "rapidez": "Tiene buen equilibrio entre calidad y velocidad para pruebas locales.",
        "memoria": "Ocupa alrededor de 2.3 GiB en disco, asumible para ejecutar en local.",
        "generacion": "Adecuado para resumir, razonar y redactar respuestas de examen.",
    },
    "phi3:mini": {
        "potencia": "Modelo mini de 3.8B parametros, mas ligero que modelos grandes y suficiente para demostraciones.",
        "rapidez": "Respuesta agil en local, con menor latencia que modelos de mayor tamano.",
        "memoria": "Ocupa alrededor de 2.0 GiB en disco con cuantizacion Q4_0.",
        "generacion": "Correcto para prompts sencillos, aunque menos especializado en codigo que Qwen Coder.",
    },
    "tinyllama:latest": {
        "potencia": "Modelo de 1B parametros. Es menos potente, pero sirve para demostrar IA local con muy bajo coste.",
        "rapidez": "El mas rapido de los modelos instalados, ideal si el ordenador va justo.",
        "memoria": "Ocupa menos de 1 GiB en disco y consume poca RAM comparado con modelos de 3B o 7B.",
        "generacion": "Util para respuestas breves; no es la mejor opcion para razonamiento complejo.",
    },
}


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["PLANTARIA_API_BASE_URL"] = os.getenv(
        "PLANTARIA_API_BASE_URL",
        "http://127.0.0.1:8000/api",
    ).rstrip("/")
    app.config["OLLAMA_BASE_URL"] = os.getenv(
        "OLLAMA_BASE_URL",
        "http://127.0.0.1:11434",
    ).rstrip("/")

    @app.context_processor
    def inject_sections() -> dict[str, Any]:
        return {
            "sections": SECTIONS,
            "plantaria_api_base_url": app.config["PLANTARIA_API_BASE_URL"],
            "ollama_base_url": app.config["OLLAMA_BASE_URL"],
        }

    @app.get("/")
    def index() -> str:
        return render_template("index.html", active_key="home")

    @app.get("/health")
    def health() -> Any:
        return jsonify(
            {
                "status": "ok",
                "service": "Plantaria AI Lab",
                "plantaria_api_base_url": app.config["PLANTARIA_API_BASE_URL"],
                "ollama_base_url": app.config["OLLAMA_BASE_URL"],
                "sections": [section.key for section in SECTIONS],
            }
        )

    @app.route("/ollama", methods=["GET", "POST"])
    def ollama() -> str:
        section = section_by_key("ollama")
        models_result = list_ollama_models(app.config["OLLAMA_BASE_URL"])
        models = models_result["models"]
        selected_model = (
            request.form.get("model")
            or os.getenv("OLLAMA_MODEL")
            or preferred_model(models)
        )
        prompt = request.form.get("prompt", "").strip() if request.method == "POST" else ""
        generation: dict[str, Any] | None = None

        if request.method == "POST":
            if not prompt:
                generation = {
                    "ok": False,
                    "error": "Escribe un prompt antes de generar una respuesta.",
                    "elapsed_seconds": 0,
                }
            else:
                generation = generate_with_ollama(
                    base_url=app.config["OLLAMA_BASE_URL"],
                    model=selected_model,
                    prompt=build_ollama_demo_prompt(prompt),
                )

        selected_model_info = next(
            (model for model in models if model["name"] == selected_model),
            {"name": selected_model},
        )

        return render_template(
            "ollama.html",
            active_key="ollama",
            section=section,
            models=models,
            models_error=models_result["error"],
            selected_model=selected_model,
            selected_model_info=selected_model_info,
            prompt=prompt,
            generation=generation,
            model_notes=model_notes(selected_model, selected_model_info),
        )

    @app.route("/training", methods=["GET", "POST"])
    def training() -> str:
        section = section_by_key("training")
        qa_json = read_text_or_default(TRAINING_DATA_PATH, "[]")
        question = ""
        before_result: dict[str, Any] | None = None
        after_result: dict[str, Any] | None = None
        training_result: dict[str, Any] | None = None
        json_error: str | None = None
        trained_model = load_training_model()

        if request.method == "POST":
            action = request.form.get("action", "compare")
            qa_json = request.form.get("qa_json", qa_json)
            question = request.form.get("question", "").strip()
            needs_question = action in {"before", "after", "compare"}

            if needs_question and not question:
                json_error = "Escribe una pregunta para comparar el antes y el despues del entrenamiento."
                action = "train" if action == "compare" else action

            if action in {"train", "compare"}:
                try:
                    pairs = parse_qa_pairs(qa_json)
                    trained_model = train_qa_model(pairs)
                    save_json(TRAINING_DATA_PATH, pairs)
                    save_json(TRAINING_MODEL_PATH, trained_model)
                    training_result = {
                        "ok": True,
                        "pairs_count": len(pairs),
                        "vocabulary_count": len(trained_model["vocabulary"]),
                        "trained_at": trained_model["trained_at"],
                    }
                except ValueError as exc:
                    json_error = str(exc)
                    trained_model = load_training_model()

            if action in {"before", "compare"} and json_error is None:
                before_result = answer_without_training(question)

            if action in {"after", "compare"} and json_error is None:
                if trained_model is None:
                    after_result = {
                        "ok": False,
                        "answer": "Todavia no hay modelo entrenado. Pulsa primero Entrenar con JSON.",
                        "confidence": 0,
                    }
                else:
                    after_result = answer_with_training(trained_model, question)

        model_summary = summarize_training_model(trained_model)

        return render_template(
            "training.html",
            active_key="training",
            section=section,
            qa_json=qa_json,
            question=question,
            before_result=before_result,
            after_result=after_result,
            training_result=training_result,
            json_error=json_error,
            model_summary=model_summary,
        )

    @app.route("/mcp", methods=["GET", "POST"])
    def mcp() -> str:
        section = section_by_key("mcp")
        question = request.form.get("question", "").strip() if request.method == "POST" else ""
        mcp_error: str | None = None
        tool_request: dict[str, Any] | None = None
        tool_response: dict[str, Any] | None = None
        interpretation: dict[str, Any] | None = None

        if request.method == "POST":
            if not question:
                mcp_error = "Escribe una pregunta para convertirla en peticion MCP."
            else:
                tool_request = plan_mcp_request(question)
                tool_response = execute_mcp_request(
                    app.config["PLANTARIA_API_BASE_URL"],
                    tool_request,
                )
                interpretation = interpret_mcp_response(question, tool_request, tool_response)

        return render_template(
            "mcp.html",
            active_key="mcp",
            section=section,
            question=question,
            tools=available_mcp_tools(),
            tool_request=tool_request,
            tool_request_json=pretty_json(tool_request) if tool_request else None,
            tool_response=tool_response,
            tool_response_json=pretty_json(tool_response) if tool_response else None,
            interpretation=interpretation,
            mcp_error=mcp_error,
        )

    @app.route("/agent", methods=["GET", "POST"])
    def agent() -> str:
        section = section_by_key("agent")
        mission = request.form.get("mission", "").strip() if request.method == "POST" else ""
        agent_run: dict[str, Any] | None = None
        agent_error: str | None = None

        if request.method == "POST":
            if not mission:
                agent_error = "Escribe una mision para que el agente pueda planificar acciones."
            else:
                agent_run = run_agent_mission(app.config["PLANTARIA_API_BASE_URL"], mission)

        return render_template(
            "agent.html",
            active_key="agent",
            section=section,
            mission=mission,
            agent_run=agent_run,
            agent_run_json=pretty_json(agent_run) if agent_run else None,
            agent_error=agent_error,
        )

    @app.route("/rag", methods=["GET", "POST"])
    def rag() -> str:
        section = section_by_key("rag")
        source_text = project_rag_source()
        query = ""
        chunk_size = 120
        overlap = 25
        top_k = 4
        rag_error: str | None = None
        index_result: dict[str, Any] | None = None
        query_result: dict[str, Any] | None = None

        if request.method == "POST":
            action = request.form.get("action", "index_query")
            source_text = request.form.get("source_text", source_text).strip()
            query = request.form.get("query", "").strip()
            chunk_size = form_int("chunk_size", default=chunk_size, minimum=40, maximum=400)
            overlap = form_int("overlap", default=overlap, minimum=0, maximum=120)
            top_k = form_int("top_k", default=top_k, minimum=1, maximum=10)

            if overlap >= chunk_size:
                overlap = max(0, chunk_size // 4)

            if action in {"index", "index_query"}:
                try:
                    index_result = index_rag_corpus(source_text, chunk_size, overlap)
                except RuntimeError as exc:
                    rag_error = str(exc)

            if action in {"query", "index_query"} and rag_error is None and not query:
                rag_error = "Escribe una pregunta para consultar el RAG."

            if action in {"query", "index_query"} and rag_error is None:
                try:
                    query_result = query_rag_collection(query, top_k)
                except RuntimeError as exc:
                    rag_error = str(exc)

        collection_summary = summarize_rag_collection()

        return render_template(
            "rag.html",
            active_key="rag",
            section=section,
            source_text=source_text,
            query=query,
            chunk_size=chunk_size,
            overlap=overlap,
            top_k=top_k,
            rag_error=rag_error,
            index_result=index_result,
            query_result=query_result,
            collection_summary=collection_summary,
        )

    @app.route("/rag-ai", methods=["GET", "POST"])
    def rag_ai() -> str:
        section = section_by_key("rag_ai")
        source_text = project_rag_source()
        query = request.form.get("query", "").strip() if request.method == "POST" else ""
        top_k = form_int("top_k", default=4, minimum=1, maximum=8) if request.method == "POST" else 4
        chunk_size = 120
        overlap = 25
        models_result = list_ollama_models(app.config["OLLAMA_BASE_URL"])
        models = models_result["models"]
        selected_model = (
            request.form.get("model")
            or os.getenv("OLLAMA_MODEL")
            or preferred_model(models)
        )
        rag_error: str | None = None
        index_result: dict[str, Any] | None = None
        query_result: dict[str, Any] | None = None
        ai_result: dict[str, Any] | None = None

        if request.method == "POST":
            if not query:
                rag_error = "Escribe una pregunta para generar la respuesta RAG + IA."

            if rag_error is None and request.form.get("prepare_index", "1") == "1":
                try:
                    index_result = index_rag_corpus(source_text, chunk_size, overlap)
                except RuntimeError as exc:
                    rag_error = str(exc)

            if rag_error is None:
                try:
                    query_result = query_rag_collection(query, top_k)
                    ai_result = answer_rag_with_ollama(
                        base_url=app.config["OLLAMA_BASE_URL"],
                        model=selected_model,
                        query=query,
                        chunks=query_result["chunks"],
                    )
                except RuntimeError as exc:
                    rag_error = str(exc)

        return render_template(
            "rag_ai.html",
            active_key="rag_ai",
            section=section,
            query=query,
            top_k=top_k,
            models=models,
            models_error=models_result["error"],
            selected_model=selected_model,
            selected_model_info=next(
                (model for model in models if model["name"] == selected_model),
                {"name": selected_model},
            ),
            index_result=index_result,
            query_result=query_result,
            ai_result=ai_result,
            rag_error=rag_error,
            collection_summary=summarize_rag_collection(),
        )

    @app.route("/rag-flask", methods=["GET", "POST"])
    def rag_flask() -> str:
        section = section_by_key("rag_flask")
        source_text = ""
        query = ""
        collection_name = request.form.get("collection_name", CUSTOM_RAG_COLLECTION_NAME)
        chunk_size = 100
        overlap = 20
        top_k = 4
        rag_error: str | None = None
        index_result: dict[str, Any] | None = None
        query_result: dict[str, Any] | None = None

        if request.method == "POST":
            action = request.form.get("action", "train_query")
            collection_name = sanitize_collection_name(collection_name)
            uploaded_text = uploaded_file_text("source_file")
            source_text = uploaded_text or request.form.get("source_text", "").strip()
            query = request.form.get("query", "").strip()
            chunk_size = form_int("chunk_size", default=chunk_size, minimum=40, maximum=400)
            overlap = form_int("overlap", default=overlap, minimum=0, maximum=120)
            top_k = form_int("top_k", default=top_k, minimum=1, maximum=10)
            if overlap >= chunk_size:
                overlap = max(0, chunk_size // 4)

            if action in {"train", "train_query"} and not source_text:
                rag_error = "Sube un documento o pega texto para entrenar tu RAG."

            if action in {"query", "train_query"} and rag_error is None and not query:
                rag_error = "Escribe una pregunta para consultar tu RAG."

            if action in {"train", "train_query"} and rag_error is None:
                try:
                    index_result = index_rag_corpus(
                        source_text,
                        chunk_size,
                        overlap,
                        collection_name=collection_name,
                        source_label="Documento del usuario",
                        persist_path=CUSTOM_RAG_SOURCE_PATH,
                    )
                    record_rag_history(
                        collection_name=collection_name,
                        source_text=source_text,
                        chunk_count=index_result["chunks_count"],
                    )
                except RuntimeError as exc:
                    rag_error = str(exc)

            if action in {"query", "train_query"} and rag_error is None:
                try:
                    query_result = query_rag_collection(
                        query,
                        top_k,
                        collection_name=collection_name,
                    )
                except RuntimeError as exc:
                    rag_error = str(exc)

        return render_template(
            "rag_flask.html",
            active_key="rag_flask",
            section=section,
            source_text=source_text,
            query=query,
            chunk_size=chunk_size,
            overlap=overlap,
            top_k=top_k,
            collection_name=collection_name,
            custom_collections=custom_rag_collections(collection_name),
            rag_history=read_rag_history(),
            rag_error=rag_error,
            index_result=index_result,
            query_result=query_result,
            collection_summary=summarize_rag_collection(collection_name),
        )

    @app.route("/css3d", methods=["GET", "POST"])
    def css3d() -> str:
        section = section_by_key("css3d")
        query = request.form.get("query", "").strip() if request.method == "POST" else ""
        scene_error: str | None = None
        scene: dict[str, Any] | None = None

        if request.method == "POST":
            if not query:
                scene_error = "Escribe una pregunta para generar la escena CSS3D."
            else:
                try:
                    scene = build_css3d_scene(query)
                except RuntimeError as exc:
                    scene_error = str(exc)

        return render_template(
            "css3d.html",
            active_key="css3d",
            section=section,
            query=query,
            scene=scene,
            scene_error=scene_error,
        )

    for section in SECTIONS:
        if section.key in {"ollama", "training", "mcp", "agent", "rag", "rag_ai", "rag_flask", "css3d"}:
            continue

        app.add_url_rule(
            section.route,
            endpoint=section.key,
            view_func=_section_view(section),
            methods=["GET"],
        )

    return app


def section_by_key(key: str) -> LabSection:
    return next(section for section in SECTIONS if section.key == key)


def read_text_or_default(path: Path, default: str) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return default


def save_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def parse_qa_pairs(raw_json: str) -> list[dict[str, str]]:
    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON no valido: {exc.msg} en linea {exc.lineno}") from exc

    if not isinstance(payload, list):
        raise ValueError("El JSON debe ser una lista de objetos pregunta/respuesta.")

    pairs: list[dict[str, str]] = []
    for index, item in enumerate(payload, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"El elemento {index} no es un objeto JSON.")

        question = str(item.get("pregunta") or item.get("question") or "").strip()
        answer = str(item.get("respuesta") or item.get("answer") or "").strip()

        if not question or not answer:
            raise ValueError(f"El elemento {index} debe tener pregunta y respuesta.")

        pairs.append({"pregunta": question, "respuesta": answer})

    if not pairs:
        raise ValueError("Anade al menos una pareja pregunta/respuesta.")

    return pairs


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def term_counts(tokens: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for token in tokens:
        counts[token] = counts.get(token, 0) + 1
    return counts


def vectorize(text: str, idf: dict[str, float]) -> dict[str, float]:
    counts = term_counts(tokenize(text))
    if not counts:
        return {}

    max_count = max(counts.values())
    vector = {
        token: (count / max_count) * idf[token]
        for token, count in counts.items()
        if token in idf
    }
    magnitude = math.sqrt(sum(value * value for value in vector.values()))
    if magnitude == 0:
        return {}

    return {token: value / magnitude for token, value in vector.items()}


def cosine_similarity(left: dict[str, float], right: dict[str, float]) -> float:
    if not left or not right:
        return 0.0
    if len(left) > len(right):
        left, right = right, left
    return sum(value * right.get(token, 0.0) for token, value in left.items())


def train_qa_model(pairs: list[dict[str, str]]) -> dict[str, Any]:
    documents = [pair["pregunta"] for pair in pairs]
    tokenized_documents = [set(tokenize(document)) for document in documents]
    document_count = len(documents)
    vocabulary = sorted(set().union(*tokenized_documents))
    idf = {
        token: math.log((document_count + 1) / (sum(token in doc for doc in tokenized_documents) + 1)) + 1
        for token in vocabulary
    }
    records = []
    for pair in pairs:
        records.append(
            {
                "pregunta": pair["pregunta"],
                "respuesta": pair["respuesta"],
                "vector": vectorize(pair["pregunta"], idf),
            }
        )

    return {
        "schema": "plantaria-ai-lab-tfidf-qa-v1",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "vocabulary": vocabulary,
        "idf": idf,
        "records": records,
    }


def load_training_model() -> dict[str, Any] | None:
    try:
        return json.loads(TRAINING_MODEL_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def answer_without_training(question: str) -> dict[str, Any]:
    return {
        "ok": False,
        "question": question,
        "answer": (
            "Antes del entrenamiento no hay vocabulario ni ejemplos aprendidos. "
            "El sistema solo sabe que necesita pares pregunta/respuesta en JSON."
        ),
        "confidence": 0,
        "matched_question": "Sin modelo entrenado",
    }


def answer_with_training(model: dict[str, Any], question: str) -> dict[str, Any]:
    query_vector = vectorize(question, model.get("idf", {}))
    best_record: dict[str, Any] | None = None
    best_score = 0.0

    for record in model.get("records", []):
        score = cosine_similarity(query_vector, record.get("vector", {}))
        if score > best_score:
            best_record = record
            best_score = score

    if best_record is None or best_score <= 0:
        return {
            "ok": False,
            "question": question,
            "answer": "El modelo esta entrenado, pero no encontro una pregunta suficientemente parecida.",
            "confidence": 0,
            "matched_question": "Sin coincidencia",
        }

    return {
        "ok": True,
        "question": question,
        "answer": best_record["respuesta"],
        "confidence": round(best_score, 3),
        "matched_question": best_record["pregunta"],
    }


def summarize_training_model(model: dict[str, Any] | None) -> dict[str, Any]:
    if model is None:
        return {
            "trained": False,
            "pairs_count": 0,
            "vocabulary_count": 0,
            "trained_at": "Sin entrenar",
        }

    return {
        "trained": True,
        "pairs_count": len(model.get("records", [])),
        "vocabulary_count": len(model.get("vocabulary", [])),
        "trained_at": model.get("trained_at", "No indicado"),
    }


def available_mcp_tools() -> list[dict[str, Any]]:
    return [
        {
            "name": "plantaria.records.search",
            "method": "GET",
            "path": "/records",
            "description": "Busca registros de plantas por texto, estado de verificacion o limite.",
            "params": ("q", "status", "limit"),
        },
        {
            "name": "plantaria.records.nearby",
            "method": "GET",
            "path": "/records",
            "description": "Busca registros cercanos a una latitud/longitud y radio en kilometros.",
            "params": ("latitude", "longitude", "radius_km", "status", "limit"),
        },
        {
            "name": "plantaria.records.detail",
            "method": "GET",
            "path": "/records/{public_id}",
            "description": "Recupera el detalle completo de un registro concreto.",
            "params": ("public_id",),
        },
        {
            "name": "plantaria.profiles.show",
            "method": "GET",
            "path": "/profiles/{handle}",
            "description": "Recupera el perfil publico de un usuario de Plantaria.",
            "params": ("handle",),
        },
    ]


def pretty_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)


def plan_mcp_request(question: str) -> dict[str, Any]:
    normalized = question.lower()
    status = detect_verification_status(normalized)
    distance_order = detect_distance_order(normalized)
    public_id_match = re.search(r"\bPLANTARIA[A-Z0-9]{8,}\b", question.upper())
    handle_match = re.search(r"@?(plantaria_[a-z0-9_]+)", normalized)

    if public_id_match:
        public_id = public_id_match.group(0)
        return mcp_plan(
            tool="plantaria.records.detail",
            path=f"/records/{public_id}",
            params={},
            reason="La pregunta incluye un identificador publico de registro.",
        )

    if handle_match and any(token in normalized for token in ("perfil", "usuario", "user")):
        handle = handle_match.group(1)
        return mcp_plan(
            tool="plantaria.profiles.show",
            path=f"/profiles/{handle}",
            params={},
            reason="La pregunta parece pedir informacion de un usuario o perfil.",
        )

    if any(token in normalized for token in ("cerca", "radio", " km", "proxim", "alrededor")):
        place = infer_place(normalized)
        params: dict[str, Any] = {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "radius_km": extract_radius_km(normalized),
            "limit": extract_limit(normalized, default=5),
        }
        if status:
            params["status"] = status

        return mcp_plan(
            tool="plantaria.records.nearby",
            path="/records",
            params=params,
            postprocess={"distance_order": distance_order} if distance_order else None,
            reason=f"La pregunta pide una busqueda geografica cerca de {place['name']}.",
        )

    params = {"limit": extract_limit(normalized, default=8)}
    query = extract_record_query(normalized)
    if query:
        params["q"] = query
    if status:
        params["status"] = status

    return mcp_plan(
        tool="plantaria.records.search",
        path="/records",
        params=params,
        reason="La pregunta se interpreta como una busqueda general de registros.",
    )


def mcp_plan(
    tool: str,
    path: str,
    params: dict[str, Any],
    reason: str,
    postprocess: dict[str, Any] | None = None,
) -> dict[str, Any]:
    plan = {
        "protocol": "mcp-local-demo-v1",
        "tool": tool,
        "method": "GET",
        "path": path,
        "params": params,
        "reason": reason,
    }
    if postprocess:
        plan["postprocess"] = postprocess
    return plan


def detect_distance_order(normalized: str) -> str | None:
    if any(
        token in normalized
        for token in (
            "mayor a menor",
            "descendente",
            "mas lejanas",
            "mas lejanos",
            "lejos primero",
            "mayor distancia",
        )
    ):
        return "desc"

    if any(
        token in normalized
        for token in (
            "menor a mayor",
            "ascendente",
            "mas cercanas",
            "mas cercanos",
            "cerca primero",
            "menor distancia",
        )
    ):
        return "asc"

    return None


def detect_verification_status(normalized: str) -> str | None:
    if "pendient" in normalized:
        return "pending"
    if "rechaz" in normalized:
        return "rejected"
    if "verific" in normalized or "valid" in normalized:
        return "verified"
    return None


def extract_radius_km(normalized: str) -> float:
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:km|kilometro|kilometros)", normalized)
    if not match:
        return 5.0
    return min(max(float(match.group(1).replace(",", ".")), 0.1), 100.0)


def extract_limit(normalized: str, default: int) -> int:
    if any(token in normalized for token in ("cuantas", "cuantos", "total", "todas", "todos")):
        return 100

    patterns = (
        r"\b(?:limite|limit|top|primeros|primeras|muestra|dame)\s+(\d{1,3})\b",
        r"\b(\d{1,3})\s+(?:resultados|registros|plantas)\b",
    )
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            return min(max(int(match.group(1)), 1), 100)

    if re.search(r"\b\d+(?:[.,]\d+)?\s*(?:km|kilometro|kilometros)\b", normalized):
        return default

    match = re.search(r"\b(\d{1,3})\b", normalized)
    return min(max(int(match.group(1)), 1), 100) if match else default


def extract_record_query(normalized: str) -> str | None:
    known_terms = ("lavanda", "romero", "platanero", "bugambilia")
    for term in known_terms:
        if term in normalized:
            return term

    match = re.search(r"(?:busca|buscar|encuentra|muestra|muestrame|dame)\s+(?:plantas?\s+)?([a-z0-9 _-]{3,40})", normalized)
    if not match:
        return None

    candidate = match.group(1)
    stop_words = {
        "verificadas",
        "verificados",
        "pendientes",
        "rechazadas",
        "cerca",
        "radio",
        "ultimas",
        "ultimos",
    }
    tokens = [token for token in tokenize(candidate) if token not in stop_words]
    return " ".join(tokens[:4]) or None


def infer_place(normalized: str) -> dict[str, Any]:
    coordinate_match = re.search(r"(-?\d+(?:[.,]\d+)?)\s*,\s*(-?\d+(?:[.,]\d+)?)", normalized)
    if coordinate_match:
        return {
            "name": "las coordenadas indicadas",
            "latitude": float(coordinate_match.group(1).replace(",", ".")),
            "longitude": float(coordinate_match.group(2).replace(",", ".")),
        }

    known_places = {
        "barcelona": {"name": "Barcelona", "latitude": 41.3874, "longitude": 2.1686},
        "valencia": {"name": "Valencia", "latitude": 39.4699, "longitude": -0.3763},
        "madrid": {"name": "Madrid", "latitude": 40.4168, "longitude": -3.7038},
        "montjuic": {"name": "Montjuic", "latitude": 41.3635, "longitude": 2.1577},
        "gracia": {"name": "Gracia", "latitude": 41.4027, "longitude": 2.1595},
    }
    for token, place in known_places.items():
        if token in normalized:
            return place

    return known_places["barcelona"]


def execute_mcp_request(base_url: str, tool_request: dict[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    url = f"{base_url}{tool_request['path']}"
    try:
        response = requests.request(
            tool_request["method"],
            url,
            params=tool_request.get("params") or {},
            timeout=8,
        )
        elapsed_seconds = round(time.perf_counter() - started, 2)
        try:
            payload: Any = response.json()
        except ValueError:
            payload = {"raw": response.text[:1200]}

        payload = apply_mcp_postprocess(payload, tool_request)

        return {
            "ok": response.ok,
            "status_code": response.status_code,
            "url": response.url,
            "elapsed_seconds": elapsed_seconds,
            "data": payload,
            "error": None if response.ok else response.text[:500],
        }
    except requests.RequestException as exc:
        return {
            "ok": False,
            "status_code": None,
            "url": url,
            "elapsed_seconds": round(time.perf_counter() - started, 2),
            "data": None,
            "error": str(exc),
        }


def apply_mcp_postprocess(payload: Any, tool_request: dict[str, Any]) -> Any:
    postprocess = tool_request.get("postprocess") or {}
    distance_order = postprocess.get("distance_order")

    if not distance_order or not isinstance(payload, dict):
        return payload

    records = payload.get("data")
    if not isinstance(records, list):
        return payload

    if not any(isinstance(record, dict) and record.get("distance_km") is not None for record in records):
        return payload

    reverse = distance_order == "desc"
    payload = dict(payload)
    payload["data"] = sorted(
        records,
        key=lambda record: float(record.get("distance_km") or 0.0),
        reverse=reverse,
    )
    payload["_postprocess"] = {
        "distance_order": distance_order,
        "description": "Resultados ordenados en Plantaria AI Lab despues de recibir el JSON de la API.",
    }
    return payload


def interpret_mcp_response(
    question: str,
    tool_request: dict[str, Any],
    tool_response: dict[str, Any],
) -> dict[str, Any]:
    if not tool_response["ok"]:
        return {
            "answer": (
                "La IA ha generado la peticion estructurada, pero Plantaria local no ha devuelto "
                "una respuesta correcta. Revisa que el backend este arrancado en 127.0.0.1:8000."
            ),
            "facts": [tool_response.get("error") or "Sin detalle de error"],
            "confidence": "baja",
        }

    tool = tool_request["tool"]
    payload = tool_response.get("data") or {}
    if tool in {"plantaria.records.search", "plantaria.records.nearby"}:
        return interpret_records_payload(question, tool_request, payload)
    if tool == "plantaria.records.detail":
        return interpret_record_detail(payload)
    if tool == "plantaria.profiles.show":
        return interpret_profile_payload(payload)

    return {
        "answer": "La llamada se ejecuto correctamente, pero no hay interprete especifico para esta herramienta.",
        "facts": [],
        "confidence": "media",
    }


def interpret_records_payload(
    question: str,
    tool_request: dict[str, Any],
    payload: dict[str, Any],
) -> dict[str, Any]:
    records = payload.get("data") if isinstance(payload, dict) else []
    if not records:
        return {
            "answer": "Plantaria no ha devuelto registros para esa pregunta.",
            "facts": ["La peticion se ejecuto, pero el array data vino vacio."],
            "confidence": "media",
        }

    postprocess = tool_request.get("postprocess") or {}
    distance_order = postprocess.get("distance_order")
    names = [record_name(record) for record in records[:5]]
    search_type = "geografica" if tool_request["tool"] == "plantaria.records.nearby" else "general"
    order_text = ""
    if distance_order == "desc":
        order_text = " Estan ordenados de mayor a menor distancia."
    elif distance_order == "asc":
        order_text = " Estan ordenados de menor a mayor distancia."
    answer = (
        f"La pregunta se ha resuelto como una busqueda {search_type}. "
        f"Plantaria devuelve {len(records)} registro(s); los mas relevantes son: {', '.join(names)}."
        f"{order_text}"
    )
    if any(token in question.lower() for token in ("cuantas", "cuantos", "total")):
        answer = f"Plantaria devuelve {len(records)} registro(s) para esa consulta."

    return {
        "answer": answer,
        "facts": [record_fact(record) for record in records[:5]],
        "confidence": "alta",
    }


def interpret_record_detail(payload: dict[str, Any]) -> dict[str, Any]:
    record = payload.get("data") if isinstance(payload, dict) else None
    if not record:
        return {
            "answer": "La API respondio, pero no incluyo el detalle del registro.",
            "facts": [],
            "confidence": "media",
        }

    return {
        "answer": (
            f"El registro {record.get('public_id')} corresponde a {record_name(record)}. "
            f"Su estado es {record.get('verification_status', 'no indicado')} y fue reportado por "
            f"{(record.get('author') or {}).get('display_name', 'un usuario no indicado')}."
        ),
        "facts": [record_fact(record), record.get("description") or "Sin descripcion"],
        "confidence": "alta",
    }


def interpret_profile_payload(payload: dict[str, Any]) -> dict[str, Any]:
    user = payload.get("user") if isinstance(payload, dict) else None
    if not user:
        return {
            "answer": "La API respondio, pero no incluyo el perfil solicitado.",
            "facts": [],
            "confidence": "media",
        }

    return {
        "answer": (
            f"El perfil {user.get('handle')} pertenece a {user.get('display_name')}. "
            f"Tiene rol {user.get('role')} y {user.get('reports_count')} reporte(s) publicados."
        ),
        "facts": [
            f"Ciudad: {user.get('city') or 'no indicada'}",
            f"Provincia: {user.get('province') or 'no indicada'}",
            f"Pais: {user.get('country') or 'no indicado'}",
        ],
        "confidence": "alta",
    }


def record_name(record: dict[str, Any]) -> str:
    return (
        record.get("display_name")
        or record.get("verified_common_name")
        or record.get("provisional_common_name")
        or record.get("public_id")
        or "Registro sin nombre"
    )


def record_fact(record: dict[str, Any]) -> str:
    location = f"{record.get('latitude')}, {record.get('longitude')}"
    distance = record.get("distance_km")
    distance_text = f", distancia {distance} km" if distance is not None else ""
    return (
        f"{record_name(record)} | estado {record.get('verification_status', 'no indicado')} "
        f"| condicion {record.get('plant_condition', 'no indicada')} | {location}{distance_text}"
    )


def run_agent_mission(base_url: str, mission: str) -> dict[str, Any]:
    started = time.perf_counter()
    steps = plan_agent_steps(mission)
    log = []
    results: dict[str, dict[str, Any]] = {}

    for index, step in enumerate(steps, start=1):
        result = execute_agent_step(base_url, step)
        results[step["key"]] = result
        log.append(
            {
                "index": index,
                "step": step,
                "ok": result["ok"],
                "status_code": result["status_code"],
                "elapsed_seconds": result["elapsed_seconds"],
                "observation": summarize_agent_step(step, result),
            }
        )

    report = build_agent_report(mission, results)
    return {
        "mission": mission,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "duration_seconds": round(time.perf_counter() - started, 2),
        "plan": steps,
        "log": log,
        "report": report,
    }


def plan_agent_steps(mission: str) -> list[dict[str, Any]]:
    normalized = mission.lower()
    steps = [
        agent_step(
            key="records_summary",
            title="Inventario general",
            path="/records",
            params={"limit": 100},
            objective="Comprobar que la API devuelve registros de plantas.",
        )
    ]

    if any(token in normalized for token in ("audita", "lista", "examen", "moderacion", "pendient")):
        steps.append(
            agent_step(
                key="pending_records",
                title="Registros pendientes",
                path="/records",
                params={"status": "pending", "limit": 20},
                objective="Detectar si hay contenido pendiente que explicar en la demo.",
            )
        )

    if any(token in normalized for token in ("mapa", "barcelona", "cerca", "demo", "lista", "examen")):
        steps.append(
            agent_step(
                key="nearby_barcelona",
                title="Cobertura en mapa",
                path="/records",
                params={
                    "latitude": 41.3874,
                    "longitude": 2.1686,
                    "radius_km": 8,
                    "limit": 20,
                },
                objective="Verificar que hay datos visibles cerca de Barcelona para ensenar el mapa.",
            )
        )

    if any(token in normalized for token in ("usuario", "perfil", "demo", "audita", "lista", "examen")):
        steps.append(
            agent_step(
                key="demo_profile",
                title="Perfil demo",
                path="/profiles/plantaria_demo",
                params={},
                objective="Confirmar que el perfil publico demo existe y tiene actividad.",
            )
        )

    search_query = extract_record_query(normalized)
    if search_query:
        steps.append(
            agent_step(
                key="mission_search",
                title="Busqueda especifica",
                path="/records",
                params={"q": search_query, "limit": 10},
                objective=f"Buscar registros relacionados con '{search_query}'.",
            )
        )

    return steps


def agent_step(
    key: str,
    title: str,
    path: str,
    params: dict[str, Any],
    objective: str,
) -> dict[str, Any]:
    return {
        "key": key,
        "title": title,
        "method": "GET",
        "path": path,
        "params": params,
        "objective": objective,
    }


def execute_agent_step(base_url: str, step: dict[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    url = f"{base_url}{step['path']}"
    try:
        response = requests.get(url, params=step.get("params") or {}, timeout=8)
        elapsed_seconds = round(time.perf_counter() - started, 2)
        try:
            payload: Any = response.json()
        except ValueError:
            payload = {"raw": response.text[:1200]}

        return {
            "ok": response.ok,
            "status_code": response.status_code,
            "url": response.url,
            "elapsed_seconds": elapsed_seconds,
            "data": payload,
            "error": None if response.ok else response.text[:500],
        }
    except requests.RequestException as exc:
        return {
            "ok": False,
            "status_code": None,
            "url": url,
            "elapsed_seconds": round(time.perf_counter() - started, 2),
            "data": None,
            "error": str(exc),
        }


def summarize_agent_step(step: dict[str, Any], result: dict[str, Any]) -> str:
    if not result["ok"]:
        return f"Fallo al ejecutar {step['title']}: {result.get('error') or 'sin detalle'}"

    payload = result.get("data") or {}
    if step["key"] == "demo_profile":
        user = payload.get("user") if isinstance(payload, dict) else None
        if not user:
            return "La API respondio, pero no devolvio perfil."
        return f"Perfil {user.get('handle')} con {user.get('reports_count')} reporte(s)."

    records = payload.get("data") if isinstance(payload, dict) else []
    if not records:
        return "La API respondio correctamente sin registros para esta accion."
    names = ", ".join(record_name(record) for record in records[:4])
    return f"{len(records)} registro(s) encontrados: {names}."


def build_agent_report(mission: str, results: dict[str, dict[str, Any]]) -> dict[str, Any]:
    errors = [
        f"{key}: {result.get('error') or result.get('status_code')}"
        for key, result in results.items()
        if not result["ok"]
    ]
    all_records = records_from_result(results.get("records_summary"))
    pending_records = records_from_result(results.get("pending_records"))
    nearby_records = records_from_result(results.get("nearby_barcelona"))
    profile = profile_from_result(results.get("demo_profile"))
    verified_count = sum(1 for record in all_records if record.get("verification_status") == "verified")

    findings = [
        f"Registros disponibles: {len(all_records)}.",
        f"Registros verificados: {verified_count}.",
    ]
    if pending_records:
        findings.append(f"Registros pendientes de moderacion: {len(pending_records)}.")
    if nearby_records:
        findings.append(f"Registros cercanos a Barcelona para el mapa: {len(nearby_records)}.")
    if profile:
        findings.append(
            f"Perfil demo operativo: {profile.get('display_name')} con {profile.get('reports_count')} reporte(s)."
        )
    if errors:
        findings.append(f"Errores detectados: {len(errors)}.")

    recommendations = []
    if not all_records:
        recommendations.append("Crear o sembrar registros demo antes de grabar el video.")
    if verified_count == 0:
        recommendations.append("Verificar al menos un registro para poder ensenar filtros de calidad.")
    if not nearby_records:
        recommendations.append("Asegurar registros cerca de Barcelona para que el mapa tenga contenido.")
    if pending_records:
        recommendations.append("Usar los registros pendientes para explicar moderacion en la demo.")
    if not errors and all_records and verified_count > 0:
        recommendations.append("La demo puede grabarse: API, datos y perfil demo responden.")

    if errors:
        status = "bloqueada"
        summary = "El agente no puede dar la demo por lista porque hay llamadas fallidas."
        confidence = "baja"
    elif all_records and verified_count > 0 and nearby_records:
        status = "lista"
        summary = "El agente considera que Plantaria local esta lista para una demostracion del examen."
        confidence = "alta"
    else:
        status = "parcial"
        summary = "El agente encontro la API activa, pero faltan evidencias para una demo completa."
        confidence = "media"

    return {
        "status": status,
        "summary": summary,
        "mission": mission,
        "findings": findings,
        "recommendations": recommendations,
        "errors": errors,
        "confidence": confidence,
    }


def records_from_result(result: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not result or not result.get("ok"):
        return []
    payload = result.get("data") or {}
    records = payload.get("data") if isinstance(payload, dict) else []
    return records if isinstance(records, list) else []


def profile_from_result(result: dict[str, Any] | None) -> dict[str, Any] | None:
    if not result or not result.get("ok"):
        return None
    payload = result.get("data") or {}
    user = payload.get("user") if isinstance(payload, dict) else None
    return user if isinstance(user, dict) else None


class LocalHashEmbeddingFunction:
    def __init__(self, dimensions: int = 384) -> None:
        self.dimensions = dimensions

    def __call__(self, input: list[str]) -> list[list[float]]:
        return [local_hash_embedding(document, self.dimensions) for document in input]


def form_int(name: str, default: int, minimum: int, maximum: int) -> int:
    raw_value = request.form.get(name)
    try:
        value = int(raw_value) if raw_value is not None else default
    except ValueError:
        value = default
    return min(max(value, minimum), maximum)


def default_rag_source() -> str:
    return (
        "Plantaria es una aplicacion local para registrar plantas geolocalizadas. "
        "El usuario puede crear reportes con foto, coordenadas, descripcion, estado "
        "de la planta y nombre provisional. El mapa muestra marcadores y permite "
        "buscar registros por nombre, estado de verificacion o proximidad geografica.\n\n"
        "El backend de Plantaria esta construido con Laravel y expone una API REST. "
        "Los endpoints publicos principales son /api/records para listar registros, "
        "/api/records/{public_id} para ver el detalle de una planta y /api/profiles/{handle} "
        "para consultar perfiles publicos. La version local usa PostgreSQL con PostGIS.\n\n"
        "La moderacion es una parte importante del proyecto. Hay registros pendientes, "
        "verificados y rechazados. Un moderador o administrador puede revisar un registro, "
        "asignar nombre comun y cientifico verificado, resolver avisos y mantener la calidad "
        "del contenido que aparece en el mapa.\n\n"
        "Plantaria AI Lab es un laboratorio Flask para preparar ejercicios de inteligencia "
        "artificial. Incluye uso de modelos Ollama locales, entrenamiento minimo con JSON, "
        "conexion MCP con herramientas, un agente autonomo, RAG con ChromaDB, RAG con IA, "
        "RAG empaquetado y una visualizacion CSS3D.\n\n"
        "El RAG divide documentos largos en chunks, calcula embeddings para cada fragmento, "
        "guarda esos vectores en ChromaDB y permite consultar por similitud. La primera fase "
        "devuelve chunks crudos para demostrar recuperacion semantica antes de redactar una "
        "respuesta final con un modelo de IA."
    )


def project_rag_source() -> str:
    source_files = (
        PROJECT_DIR / "README.md",
        PROJECT_DIR / "docs" / "API.md",
        PROJECT_DIR / "backend" / "README.md",
    )
    blocks = []
    for path in source_files:
        text = read_text_or_default(path, "")
        if text.strip():
            relative_path = path.relative_to(PROJECT_DIR)
            blocks.append(f"# Fuente: {relative_path}\n\n{text.strip()[:14000]}")

    if blocks:
        return "\n\n".join(blocks)

    return read_text_or_default(RAG_SOURCE_PATH, default_rag_source())


def default_user_rag_source() -> str:
    return (
        "Pega aqui un documento largo para entrenar tu propio RAG. "
        "Por ejemplo, puedes escribir apuntes de clase, una descripcion de una empresa, "
        "normas internas o documentacion tecnica. Despues pulsa Entrenar mi RAG y haz "
        "una pregunta sobre el contenido. El sistema dividira el texto en chunks, creara "
        "embeddings, guardara todo en ChromaDB y devolvera los fragmentos mas parecidos."
    )


def uploaded_file_text(field_name: str) -> str | None:
    uploaded = request.files.get(field_name)
    if uploaded is None or uploaded.filename == "":
        return None
    return uploaded.read().decode("utf-8", errors="replace").strip()


def sanitize_collection_name(raw_name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", raw_name.strip()).strip("_-").lower()
    if not cleaned:
        cleaned = CUSTOM_RAG_COLLECTION_NAME
    if not cleaned.startswith("plantaria_user_"):
        cleaned = f"plantaria_user_{cleaned}"
    cleaned = cleaned[:63].strip("_-")
    if len(cleaned) < 3:
        cleaned = CUSTOM_RAG_COLLECTION_NAME
    return cleaned


def custom_rag_collections(selected_name: str) -> list[str]:
    names = {CUSTOM_RAG_COLLECTION_NAME, sanitize_collection_name(selected_name)}
    try:
        client = rag_client()
        for collection in client.list_collections():
            name = getattr(collection, "name", str(collection))
            if name.startswith("plantaria_user_"):
                names.add(name)
    except Exception:
        pass

    for item in read_rag_history():
        name = item.get("collection_name")
        if name:
            names.add(name)

    return sorted(names)


def read_rag_history() -> list[dict[str, Any]]:
    try:
        payload = json.loads(CUSTOM_RAG_HISTORY_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    return payload if isinstance(payload, list) else []


def read_rag_index_state() -> dict[str, Any]:
    try:
        payload = json.loads(RAG_INDEX_STATE_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def record_rag_index_state(collection_name: str, run_id: str) -> None:
    state = read_rag_index_state()
    state[collection_name] = {
        "run_id": run_id,
        "indexed_at": datetime.now(timezone.utc).isoformat(),
    }
    save_json(RAG_INDEX_STATE_PATH, state)


def latest_rag_run_id(collection_name: str) -> str | None:
    collection_state = read_rag_index_state().get(collection_name)
    if not isinstance(collection_state, dict):
        return None
    run_id = collection_state.get("run_id")
    return str(run_id) if run_id else None


def record_rag_history(collection_name: str, source_text: str, chunk_count: int) -> None:
    history = [
        item
        for item in read_rag_history()
        if item.get("collection_name") != collection_name
    ]
    history.insert(
        0,
        {
            "collection_name": collection_name,
            "trained_at": datetime.now(timezone.utc).isoformat(),
            "chunks_count": chunk_count,
            "characters_count": len(source_text),
            "preview": source_text[:160].replace("\n", " "),
        },
    )
    save_json(CUSTOM_RAG_HISTORY_PATH, history[:8])


def load_chromadb() -> Any:
    try:
        import chromadb
    except ImportError as exc:
        raise RuntimeError(
            "ChromaDB no esta instalado. Ejecuta ./scripts/start_ai_lab.sh para instalar ai_lab/requirements.txt."
        ) from exc
    return chromadb


def rag_client() -> Any:
    chromadb = load_chromadb()
    from chromadb.config import Settings

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    settings = Settings(anonymized_telemetry=False)
    try:
        return chromadb.PersistentClient(path=str(CHROMA_PATH), settings=settings)
    except ValueError as exc:
        if "tenant" not in str(exc).lower():
            raise
        clear_chroma_path()
        return chromadb.PersistentClient(path=str(CHROMA_PATH), settings=settings)


def clear_chroma_path() -> None:
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    for child in CHROMA_PATH.iterdir():
        if child.name == ".gitkeep":
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def get_rag_collection(
    create: bool = True,
    collection_name: str = RAG_COLLECTION_NAME,
) -> Any:
    client = rag_client()
    embedding_function = LocalHashEmbeddingFunction()
    if create:
        return client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_function,
            metadata={"hnsw:space": "cosine"},
        )
    return client.get_collection(
        name=collection_name,
        embedding_function=embedding_function,
    )


def reset_rag_collection(collection_name: str = RAG_COLLECTION_NAME) -> Any:
    collection = get_rag_collection(create=True, collection_name=collection_name)
    try:
        existing = collection.get(include=[])
        existing_ids = existing.get("ids", [])
        if existing_ids:
            collection.delete(ids=existing_ids)
        return collection
    except Exception:
        client = rag_client()
        try:
            client.delete_collection(collection_name)
        except Exception:
            pass

    return client.get_or_create_collection(
        name=collection_name,
        embedding_function=LocalHashEmbeddingFunction(),
        metadata={"hnsw:space": "cosine"},
    )


def index_rag_corpus(
    source_text: str,
    chunk_size: int,
    overlap: int,
    collection_name: str = RAG_COLLECTION_NAME,
    source_label: str = "Plantaria local corpus",
    persist_path: Path = RAG_LAST_SOURCE_PATH,
) -> dict[str, Any]:
    if len(tokenize(source_text)) < 40:
        raise RuntimeError("El documento es demasiado corto para demostrar RAG. Anade mas texto al corpus.")

    chunks = chunk_text(source_text, chunk_size, overlap)
    if not chunks:
        raise RuntimeError("No se pudieron generar chunks a partir del documento.")

    run_seed = f"{collection_name}|{source_label}|{chunk_size}|{overlap}|{source_text}"
    run_id = hashlib.sha256(run_seed.encode("utf-8")).hexdigest()[:16]

    with RAG_INDEX_LOCK:
        collection = get_rag_collection(create=True, collection_name=collection_name)
        id_prefix = collection_name.replace("_", "-")
        ids = [f"{id_prefix}-{run_id}-chunk-{chunk['index']:04d}" for chunk in chunks]
        documents = [chunk["text"] for chunk in chunks]
        metadatas = [
            {
                "run_id": run_id,
                "chunk_index": chunk["index"],
                "start_word": chunk["start_word"],
                "end_word": chunk["end_word"],
                "source": source_label,
            }
            for chunk in chunks
        ]
        collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
        record_rag_index_state(collection_name, run_id)
        persist_path.parent.mkdir(parents=True, exist_ok=True)
        persist_path.write_text(source_text + "\n", encoding="utf-8")

    return {
        "chunks_count": len(chunks),
        "embedding_model": "LocalHashEmbeddingFunction 384d",
        "database": str(CHROMA_PATH),
        "collection": collection_name,
        "chunk_size": chunk_size,
        "overlap": overlap,
        "run_id": run_id,
    }


def query_rag_collection(
    query: str,
    top_k: int,
    collection_name: str = RAG_COLLECTION_NAME,
) -> dict[str, Any]:
    try:
        collection = get_rag_collection(create=False, collection_name=collection_name)
    except Exception as exc:
        raise RuntimeError("Todavia no hay coleccion RAG indexada. Pulsa primero Indexar corpus.") from exc

    if collection.count() == 0:
        raise RuntimeError("La coleccion RAG esta vacia. Pulsa primero Indexar corpus.")

    run_id = latest_rag_run_id(collection_name)
    query_kwargs: dict[str, Any] = {
        "query_texts": [query],
        "n_results": min(top_k, collection.count()),
        "include": ["documents", "metadatas", "distances"],
    }
    if run_id:
        query_kwargs["where"] = {"run_id": run_id}

    raw_result = collection.query(**query_kwargs)
    documents = raw_result.get("documents", [[]])[0]
    metadatas = raw_result.get("metadatas", [[]])[0]
    distances = raw_result.get("distances", [[]])[0]
    chunks = []
    for rank, (document, metadata, distance) in enumerate(zip(documents, metadatas, distances), start=1):
        similarity = max(0.0, 1.0 - float(distance))
        chunks.append(
            {
                "rank": rank,
                "text": document,
                "metadata": metadata,
                "distance": round(float(distance), 4),
                "similarity": round(similarity, 4),
            }
        )

    return {
        "query": query,
        "top_k": top_k,
        "chunks": chunks,
        "collection_count": collection.count(),
        "embedding_model": "LocalHashEmbeddingFunction 384d",
    }


def answer_rag_with_ollama(
    base_url: str,
    model: str,
    query: str,
    chunks: list[dict[str, Any]],
) -> dict[str, Any]:
    if not chunks:
        raise RuntimeError("No hay chunks recuperados para pasarlos a la IA.")

    context = "\n\n".join(
        f"[Chunk {chunk['rank']} | similitud {chunk['similarity']}]\n{chunk['text']}"
        for chunk in chunks
    )
    prompt = (
        "Eres un asistente tecnico para explicar Plantaria en un examen. "
        "Responde en espanol claro, con 2 o 3 parrafos cortos. "
        "Usa solo el contexto RAG proporcionado y menciona entre parentesis los chunks usados. "
        "Si falta informacion, dilo sin inventar.\n\n"
        f"Pregunta del usuario:\n{query}\n\n"
        f"Contexto RAG recuperado:\n{context}\n\n"
        "Respuesta final:"
    )
    generation = generate_with_ollama(base_url=base_url, model=model, prompt=prompt)
    generation["prompt"] = prompt
    generation["used_chunks"] = [chunk["rank"] for chunk in chunks]
    return generation


def summarize_rag_collection(collection_name: str = RAG_COLLECTION_NAME) -> dict[str, Any]:
    try:
        collection = get_rag_collection(create=False, collection_name=collection_name)
        return {
            "available": True,
            "count": collection.count(),
            "name": collection_name,
            "path": str(CHROMA_PATH),
        }
    except Exception:
        return {
            "available": False,
            "count": 0,
            "name": collection_name,
            "path": str(CHROMA_PATH),
        }


def build_css3d_scene(query: str) -> dict[str, Any]:
    if summarize_rag_collection()["count"] == 0:
        index_rag_corpus(
            read_text_or_default(RAG_SOURCE_PATH, default_rag_source()),
            chunk_size=90,
            overlap=20,
        )

    query_result = query_rag_collection(query, top_k=6)
    cards = []
    total = max(1, len(query_result["chunks"]))
    for index, chunk in enumerate(query_result["chunks"]):
        cards.append(
            {
                "rank": chunk["rank"],
                "title": f"Chunk {chunk['metadata'].get('chunk_index')}",
                "text": chunk["text"],
                "similarity": chunk["similarity"],
                "distance": chunk["distance"],
                "angle": round((360 / total) * index, 2),
                "depth": 360,
                "height": round(120 + (chunk["similarity"] * 180), 2),
            }
        )

    return {
        "query": query,
        "cards": cards,
        "collection_count": query_result["collection_count"],
        "embedding_model": query_result["embedding_model"],
    }


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[dict[str, Any]]:
    words = re.findall(r"\S+", text)
    if not words:
        return []

    chunks = []
    step = max(1, chunk_size - overlap)
    for start in range(0, len(words), step):
        selected_words = words[start : start + chunk_size]
        if not selected_words:
            break
        chunks.append(
            {
                "index": len(chunks),
                "start_word": start,
                "end_word": start + len(selected_words),
                "text": " ".join(selected_words),
            }
        )
        if start + chunk_size >= len(words):
            break
    return chunks


def local_hash_embedding(text: str, dimensions: int) -> list[float]:
    vector = [0.0] * dimensions
    tokens = expanded_embedding_tokens(text)
    if not tokens:
        return vector

    for token in tokens:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "little") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[index] += sign

    magnitude = math.sqrt(sum(value * value for value in vector))
    if magnitude == 0:
        return vector
    return [value / magnitude for value in vector]


def expanded_embedding_tokens(text: str) -> list[str]:
    tokens = tokenize(text)
    synonyms = {
        "admin": ("administracion", "panel", "moderacion"),
        "administracion": ("admin", "panel", "moderacion"),
        "moderacion": ("revision", "verificacion", "admin"),
        "moderador": ("revision", "verificacion", "admin"),
        "verificados": ("verified", "validado", "moderacion"),
        "verificadas": ("verified", "validado", "moderacion"),
        "pendientes": ("pending", "moderacion", "revision"),
        "mapa": ("geolocalizacion", "coordenadas", "radio"),
        "cerca": ("proximidad", "radio", "coordenadas"),
        "geolocalizadas": ("mapa", "coordenadas", "ubicacion"),
        "rag": ("chunks", "embeddings", "chromadb"),
        "chunks": ("fragmentos", "rag", "embeddings"),
        "embeddings": ("vectores", "similitud", "rag"),
        "chromadb": ("vectores", "base", "rag"),
        "ollama": ("modelo", "ia", "local"),
        "agente": ("autonomo", "mision", "acciones"),
        "mcp": ("herramientas", "peticion", "api"),
        "plantas": ("registros", "reportes", "vegetacion"),
        "registros": ("plantas", "reportes", "observaciones"),
    }
    expanded = []
    for token in tokens:
        expanded.append(token)
        expanded.extend(synonyms.get(token, ()))
    expanded.extend(f"{left}_{right}" for left, right in zip(tokens, tokens[1:]))
    return expanded


def list_ollama_models(base_url: str) -> dict[str, Any]:
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=4)
        response.raise_for_status()
    except requests.RequestException as exc:
        return {"models": [], "error": str(exc)}

    payload = response.json()
    models = []
    for item in payload.get("models", []):
        details = item.get("details") or {}
        size_bytes = int(item.get("size") or 0)
        models.append(
            {
                "name": item.get("name") or item.get("model") or "",
                "size": human_size(size_bytes),
                "size_bytes": size_bytes,
                "parameter_size": details.get("parameter_size", "No indicado"),
                "quantization": details.get("quantization_level", "No indicada"),
                "family": details.get("family", "No indicada"),
                "modified_at": item.get("modified_at", "No indicado"),
            }
        )

    models = [model for model in models if model["name"]]
    models.sort(key=lambda model: model["size_bytes"])

    return {"models": models, "error": None}


def preferred_model(models: list[dict[str, Any]]) -> str:
    preferred_names = (
        "qwen2.5:3b-instruct",
        "phi4-mini:latest",
        "phi3:mini",
        "tinyllama:latest",
        "qwen2.5-coder:7b",
    )
    installed_names = {model["name"] for model in models}
    for name in preferred_names:
        if name in installed_names:
            return name
    return models[0]["name"] if models else "llama3.2:1b"


def build_ollama_demo_prompt(user_prompt: str) -> str:
    return f"{OLLAMA_DEMO_CONTEXT}\n\nPregunta del usuario:\n{user_prompt.strip()}\n\nRespuesta en espanol:"


def generate_with_ollama(base_url: str, model: str, prompt: str) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=180,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        return {
            "ok": False,
            "error": str(exc),
            "elapsed_seconds": round(time.perf_counter() - started, 2),
        }

    payload = response.json()
    elapsed_seconds = round(time.perf_counter() - started, 2)
    total_duration_ns = payload.get("total_duration")
    eval_count = payload.get("eval_count")

    return {
        "ok": True,
        "response": payload.get("response", "").strip(),
        "elapsed_seconds": elapsed_seconds,
        "ollama_total_seconds": round(total_duration_ns / 1_000_000_000, 2) if total_duration_ns else None,
        "eval_count": eval_count,
        "eval_rate": round(eval_count / elapsed_seconds, 2) if eval_count and elapsed_seconds > 0 else None,
    }


def model_notes(model_name: str, model_info: dict[str, Any]) -> dict[str, str]:
    if model_name in MODEL_NOTES:
        return MODEL_NOTES[model_name]

    parameter_size = model_info.get("parameter_size", "tamano no indicado")
    size = model_info.get("size", "tamano no indicado")
    return {
        "potencia": f"Modelo local con {parameter_size}. Su potencia depende del numero de parametros y de la familia del modelo.",
        "rapidez": "La rapidez se mide ejecutando el prompt desde esta pantalla y observando la latencia real.",
        "memoria": f"El modelo ocupa {size} en disco; la RAM necesaria suele crecer con el tamano del modelo.",
        "generacion": "Sirve para demostrar generacion local sin enviar datos a una API externa.",
    }


def human_size(size_bytes: int) -> str:
    if size_bytes <= 0:
        return "No indicado"

    value = float(size_bytes)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.1f} {unit}"
        value /= 1024

    return f"{size_bytes} B"


def _section_view(section: LabSection):
    def view() -> str:
        return render_template(
            "section.html",
            active_key=section.key,
            section=section,
        )

    view.__name__ = f"{section.key}_view"
    return view


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("AI_LAB_DEBUG", "0") == "1",
    )
