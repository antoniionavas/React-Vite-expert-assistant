# Asistente Experto en React + Vite 

Proyecto Final — IA Generativa realizado por Antonio Navas Barbado

##### URL: https://react-flow-ai.streamlit.app/

## Descripción del dominio elegido

Este proyecto implementa un **asistente experto en desarrollo web con React y Vite**, capaz de responder preguntas sobre:

- Setup y configuración inicial de un proyecto con Vite + React
- Fundamentos de React: componentes y props
- Hooks esenciales (`useState`, y gestión de estado)
- Routing con React Router
- Formularios en React

El agente utiliza **Retrieval-Augmented Generation (RAG)**: en lugar de responder únicamente con el conocimiento general del modelo, recupera fragmentos relevantes de una base de conocimiento propia (5 documentos en Markdown, ~47.000 caracteres en total) antes de generar cada respuesta, y mantiene **memoria de conversación** para poder responder preguntas que hacen referencia a turnos anteriores.

### Stack utilizado

- **LLM y Embeddings**: Google Gemini (`gemini-2.5-flash` para generación, `gemini-embedding-001` para embeddings)
- **Base de conocimiento vectorial**: ChromaDB (persistente en disco)
- **Framework de agente**: LangGraph (sobre LangChain)
- **Entorno de trabajo**: Jupyter Notebook, ejecutado en un entorno virtual de Python local

### Estructura del proyecto

```
ia-generativa-project/
├── .env                        
├── .gitignore
├── README.md
├── ia_generativa_venv/        
├── notebooks/
│   └── asistente_react_vite.ipynb
└── data/
    ├── docs/                  
    │   ├── 01-setup-vite-react.md
    │   ├── 02-fundamentos-react.md
    │   ├── 03-hooks-esenciales.md
    │   ├── 04-routing-react-router.md
    │   └── 05-formularios-react.md
    └── chroma_db/               
```

## Instrucciones de instalación y ejecución

### 1. Clonar/descargar el proyecto y crear el entorno virtual

```powershell
cd ia-generativa-project
python -m venv ia_generativa_venv
.\ia_generativa_venv\Scripts\Activate.ps1
```

> El entorno virtual debe **crearse directamente en esta ubicación** (no copiarse ni moverse desde otra carpeta), ya que los ejecutables de pip/python quedan enlazados a la ruta original.

### 2. Instalar las dependencias

```powershell
pip install -q -U google-genai langchain langgraph langchain-google-genai langchain-chroma chromadb python-dotenv notebook ipykernel
```

### 3. Configurar la API key

Crea un archivo `.env` en la raíz del proyecto (mismo nivel que `ia_generativa_venv/`) con el siguiente contenido:

```
GEMINI_API_KEY=tu_api_key_aqui
```

Añade `.env` a tu `.gitignore` para no subir la key a ningún repositorio:

```powershell
Add-Content .gitignore "`n.env"
```

### 4. Registrar el entorno virtual como kernel de Jupyter

```powershell
python -m ipykernel install --user --name=ia_generativa_venv --display-name "Python (ia_generativa_venv)"
```

### 5. Preparar los documentos de la base de conocimiento

Coloca tus documentos `.md` (contenido sobre React y Vite) en `data/docs/`.

### 6. Ejecutar el notebook

Abre `notebooks/asistente_react_vite.ipynb` (en VS Code o Jupyter), selecciona el kernel **"Python (ia_generativa_venv)"**, y ejecuta las celdas en orden:

1. Carga de la API key y comprobación de conexión con Gemini
2. Carga, chunking e indexación de documentos en ChromaDB
3. Consulta de prueba sobre la base vectorial
4. Definición del system prompt del agente
5. Construcción del agente en LangGraph (recuperación + generación)
6. Extensión del agente con memoria de conversación (checkpointer)
7. Chat interactivo y preguntas de ejemplo documentadas

> **Nota:** las rutas dentro del notebook son relativas a la carpeta `notebooks/` (por ejemplo, `../data/docs`), ya que el notebook se ejecuta desde ahí.

## Justificación del System Prompt

El system prompt del asistente se diseñó siguiendo estas decisiones:

**1. Rol y tono didáctico.** Se define explícitamente que el agente actúa como un mentor,
no como un simple buscador de documentación. Esto es importante porque el público objetivo
está aprendiendo a programar: un tono excesivamente técnico o telegráfico dificultaría el
aprendizaje, mientras que un tono didáctico con ejemplos de código facilita la comprensión
progresiva de los conceptos.

**2. Límite de dominio explícito.** Sin esta instrucción, un LLM tiende a responder cualquier
pregunta usando su conocimiento general, aunque esté fuera del alcance del proyecto. Acotar
el dominio a React/Vite asegura que el agente se mantenga fiel al propósito del proyecto (un
asistente *experto* en un tema concreto, no un chatbot genérico) y evita respuestas
irrelevantes o de baja calidad sobre temas para los que no se indexó documentación.

**3. Instrucción anti-alucinación sobre el contexto RAG.** Esta es la instrucción más crítica
del prompt: le indica al modelo que debe basarse en el CONTEXTO recuperado por la búsqueda
vectorial y que, si ese contexto no contiene la respuesta, debe **reconocerlo explícitamente**
en vez de inventar información (alucinar). Sin esta instrucción, Gemini podría generar
respuestas plausibles pero incorrectas basándose únicamente en su conocimiento pre-entrenado,
lo cual socava la fiabilidad del sistema RAG: el objetivo de recuperar contexto es precisamente
que el modelo responda con información verificada de la base de conocimiento, no con
suposiciones.

**4. Separación entre contexto verificado y conocimiento general.** Se le pide al modelo que,
si añade información que no proviene del CONTEXTO, lo señale. Esto da transparencia al
usuario sobre qué parte de la respuesta está respaldada por la base de conocimiento indexada
y cuál no, algo especialmente relevante en un proyecto académico donde se evalúa la
"recuperación precisa" del RAG.

**5. Instrucción de memoria conversacional.** Se incluye explícitamente porque el agente debe
mantener coherencia entre turnos (requisito del MVP): el prompt le indica que debe interpretar
referencias a mensajes anteriores del usuario, apoyándose en el historial de conversación que
se le pasará como parte del estado del agente en LangGraph.

**6. Formato de código.** Dado que el dominio es desarrollo web, es previsible que la mayoría
de respuestas incluyan fragmentos de código. Pedir explícitamente el uso de bloques de código
con el lenguaje especificado mejora la legibilidad de las respuestas en el notebook.

## Requisitos

### Software

- Python 3.10 o superior
- pip

### Dependencias

Instalables con pip dentro del entorno virtual:

```
google-genai
langchain
langgraph
langchain-google-genai
langchain-chroma
chromadb
langchain-community
langchain-text-splitters
python-dotenv
notebook
ipykernel
```

### API key de Gemini

El proyecto requiere una API key de Google Gemini:

1. Ve a **https://aistudio.google.com/app/apikey**
2. Inicia sesión con tu cuenta de Google
3. Pulsa **"Create API key"**
4. Copia la key generada

La key **nunca se escribe directamente en el código**: se gestiona mediante un archivo `.env` (ver sección "Instrucciones de instalación y ejecución").