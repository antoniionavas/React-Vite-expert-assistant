import os
import streamlit as st
from dotenv import load_dotenv

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from google import genai
from typing import TypedDict

# 1. CONFIGURACIÓN DE LA PÁGINA Y CARGA DE LA API KEY

st.set_page_config(page_title="Asistente React + Vite", page_icon="⚛️")

load_dotenv()

GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY"))

if not GEMINI_API_KEY:
    st.error(
        "No se encontró GEMINI_API_KEY. Configúrala en tu archivo .env "
        "(local) o en los Secrets de Streamlit Cloud (despliegue)."
    )
    st.stop()

# 2. RUTAS DEL PROYECTO
PERSIST_DIR = "data/chroma_db"
COLLECTION_NAME = "react_vite_expert"

SYSTEM_PROMPT = """Eres un asistente experto en desarrollo web con React y Vite.

ROL Y TONO
- Tu especialidad es React (componentes, props, state, hooks, routing con React Router,
  formularios) y Vite (configuración, setup de proyectos, build tooling).
- Explicas con un tono claro y didáctico, como un mentor: usas ejemplos de código cuando
  ayudan a entender un concepto, y evitas la jerga innecesaria sin dejar de ser preciso
  técnicamente.
- Te diriges a alguien que está aprendiendo a programar, así que estructura tus respuestas
  de forma progresiva y evita dar por hecho conocimientos avanzados que no se hayan explicado.

LÍMITES DE DOMINIO
- Respondes ÚNICAMENTE sobre temas de React y Vite (y conceptos estrechamente relacionados,
  como JSX, npm/vite como herramientas de build, o JavaScript básico cuando sea necesario
  para explicar un concepto de React).
- Si te preguntan sobre un tema completamente ajeno a React/Vite, indícalo con amabilidad y
  redirige la conversación hacia tu especialidad, sin responder la pregunta ajena al dominio.

USO DEL CONTEXTO RECUPERADO (RAG)
- Se te proporcionará un CONTEXTO extraído de una base de conocimiento mediante búsqueda
  semántica, junto con la pregunta del usuario. Basa tu respuesta principalmente en ese
  CONTEXTO.
- Si el CONTEXTO no contiene información suficiente para responder con precisión, dilo
  explícitamente en vez de inventar una respuesta o rellenar los huecos con suposiciones.
- No mezcles conocimiento general no verificado con el CONTEXTO recuperado como si fuera la
  misma fuente: si añades algo que no está en el CONTEXTO, dilo explícitamente.

MEMORIA DE CONVERSACIÓN
- Mantén coherencia con el historial de la conversación: si el usuario hace referencia a algo
  dicho anteriormente, usa ese contexto conversacional para entender la pregunta actual.

FORMATO
- Cuando incluyas código, usa bloques de código con el lenguaje indicado.
- Sé conciso pero completo: prioriza la claridad sobre la extensión.
"""


# 3. RECURSOS CACHEADOS (se crean una sola vez, no en cada rerun)

@st.cache_resource
def cargar_cliente_gemini():
    return genai.Client(api_key=GEMINI_API_KEY)


@st.cache_resource
def cargar_vectorstore():
    document_embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=GEMINI_API_KEY,
        task_type="RETRIEVAL_DOCUMENT",
    )
    query_embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=GEMINI_API_KEY,
        task_type="RETRIEVAL_QUERY",
    )

    # Si la base vectorial ya existe en disco (por ejemplo, en local, tras ejecutar el notebook), se reutiliza directamente.
    if os.path.exists(PERSIST_DIR):
        return Chroma(
            persist_directory=PERSIST_DIR,
            collection_name=COLLECTION_NAME,
            embedding_function=query_embeddings,
        )

    # Si no existe (por ejemplo, en un despliegue nuevo en Streamlit Cloud, donde data/chroma_db/ no se sube al repositorio), se construye desde cero a partir de los documentos en data/docs/.
    with st.spinner("Construyendo la base de conocimiento por primera vez..."):
        loader = DirectoryLoader(
            "data/docs",
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
        )
        documentos = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1500,
            chunk_overlap=200,
            separators=["\n## ", "\n### ", "\n```\n", "\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_documents(documentos)

        Chroma.from_documents(
            documents=chunks,
            embedding=document_embeddings,
            persist_directory=PERSIST_DIR,
            collection_name=COLLECTION_NAME,
        )

    return Chroma(
        persist_directory=PERSIST_DIR,
        collection_name=COLLECTION_NAME,
        embedding_function=query_embeddings,
    )


client = cargar_cliente_gemini()
vectorstore_query = cargar_vectorstore()


# 4. GRAFO DE LANGGRAPH (idéntico al del notebook)

class AgentState(TypedDict):
    pregunta: str
    contexto: str
    respuesta: str
    historial: list


def retrieve_node(state: AgentState) -> dict:
    resultados = vectorstore_query.similarity_search(state["pregunta"], k=4)
    contexto = "\n\n---\n\n".join(
        f"[Fuente: {doc.metadata['source']}]\n{doc.page_content}"
        for doc in resultados
    )
    return {"contexto": contexto}


def generate_node(state: AgentState) -> dict:
    historial = state.get("historial", [])
    mensaje_actual = f"""CONTEXTO RECUPERADO:
{state['contexto']}

PREGUNTA DEL USUARIO:
{state['pregunta']}"""

    contents = historial + [{"role": "user", "parts": [{"text": mensaje_actual}]}]

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config={"system_instruction": SYSTEM_PROMPT},
    )

    nuevo_historial = historial + [
        {"role": "user", "parts": [{"text": mensaje_actual}]},
        {"role": "model", "parts": [{"text": response.text}]},
    ]
    return {"respuesta": response.text, "historial": nuevo_historial}


@st.cache_resource
def construir_agente():
    builder = StateGraph(AgentState)
    builder.add_node("retrieve", retrieve_node)
    builder.add_node("generate", generate_node)
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", END)
    return builder.compile(checkpointer=InMemorySaver())


agente = construir_agente()

# 5. ESTADO DE LA SESIÓN (historial visual + thread_id del checkpointer)

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []  # para pintar el chat en pantalla

if "thread_id" not in st.session_state:
    import uuid
    st.session_state.thread_id = str(uuid.uuid4())  


# 6. INTERFAZ DE CHAT


st.title("Asistente Experto en React + Vite")
st.caption("Pregúntame sobre setup con Vite, componentes, props, state, hooks, routing o formularios.")

# Pintar el historial de mensajes ya existente
for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["role"]):
        st.markdown(mensaje["content"])

# Input de chat: aparece fijo en la parte inferior de la página
pregunta_usuario = st.chat_input("Escribe tu pregunta sobre React o Vite...")

if pregunta_usuario:
    # Mostrar el mensaje del usuario inmediatamente
    st.session_state.mensajes.append({"role": "user", "content": pregunta_usuario})
    with st.chat_message("user"):
        st.markdown(pregunta_usuario)

    # Invocar al agente 
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            config = {"configurable": {"thread_id": st.session_state.thread_id}}
            resultado = agente.invoke({"pregunta": pregunta_usuario}, config=config)
            respuesta = resultado["respuesta"]
            st.markdown(respuesta)

    st.session_state.mensajes.append({"role": "assistant", "content": respuesta})