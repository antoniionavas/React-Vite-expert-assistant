# Setup de un proyecto web con Vite + React

> Documento 1 de la base de conocimiento del asistente experto.
> Ámbito: creación, estructura y configuración de un proyecto React usando Vite como build tool.
> Versiones de referencia: React 19.2, Vite 8, Node.js 20.19+ / 22.12+.

---

## 1. Qué es Vite y por qué se usa con React

Vite (se pronuncia "vit", del francés *rápido*) es una herramienta de construcción (*build tool*) para aplicaciones web modernas. Cumple dos funciones principales:

1. **Servidor de desarrollo (dev server):** sirve el código mientras programas, con recarga instantánea de los cambios mediante *Hot Module Replacement* (HMR). Cuando guardas un archivo, solo se actualiza en el navegador la parte que cambió, sin recargar la página entera.
2. **Empaquetado para producción (build):** cuando la aplicación está lista, Vite genera una versión optimizada (minificada y agrupada) preparada para desplegar en un servidor.

**Por qué se usa con React:** React por sí solo es una librería para construir interfaces, pero no sabe transformar el código JSX (la sintaxis que mezcla JavaScript y marcado tipo HTML) ni servirlo al navegador. Vite se encarga de esa transformación y del servidor de desarrollo. La combinación React + Vite es hoy el punto de partida recomendado para *Single Page Applications* (SPA) porque el arranque del servidor es casi instantáneo y el HMR es muy rápido.

En Vite 8 el empaquetado interno utiliza **Rolldown**, un bundler escrito en Rust que acelera notablemente las construcciones respecto a versiones anteriores. Para el desarrollo del proyecto no necesitas configurar nada de esto: viene por defecto.

---

## 2. Requisitos previos

Antes de crear el proyecto necesitas:

- **Node.js** en una versión compatible con Vite 8: `20.19` o superior, o bien `22.12` o superior. Puedes comprobar tu versión con:

  ```bash
  node -v
  ```

- Un **gestor de paquetes**. Al instalar Node.js se instala `npm` automáticamente. También existen alternativas como `pnpm` o `yarn`, pero en esta base de conocimiento se usa `npm` por ser el estándar.

> **Motivo del requisito de versión:** Vite 8 usa características modernas de Node.js y del sistema de módulos ESM (*ECMAScript Modules*). Con una versión anterior de Node el comando de creación fallará o mostrará avisos de incompatibilidad.

---

## 3. Crear el proyecto

El comando recomendado utiliza el paquete `create-vite`, que genera la estructura inicial (*scaffolding*) a partir de una plantilla:

```bash
npm create vite@latest
```

El asistente interactivo pedirá tres datos:

1. **Nombre del proyecto** (crea una carpeta con ese nombre).
2. **Framework:** seleccionar `React`.
3. **Variante:** seleccionar `JavaScript` o `TypeScript`. Para empezar y aprender los fundamentos, `JavaScript` es suficiente; `TypeScript` añade tipado estático que ayuda en proyectos grandes.

Alternativa en una sola línea (sin menús), por ejemplo con la variante JavaScript:

```bash
npm create vite@latest mi-app -- --template react
```

Tras crear la carpeta, hay que entrar en ella, instalar las dependencias y arrancar el servidor de desarrollo:

```bash
cd mi-app
npm install
npm run dev
```

El comando `npm run dev` muestra en la terminal una URL local (habitualmente `http://localhost:5173`). Al abrirla en el navegador verás la aplicación de ejemplo.

> **Motivo de `npm install`:** el *scaffolding* solo crea los archivos y el listado de dependencias en `package.json`, pero no descarga las librerías. `npm install` lee ese listado y descarga todo en la carpeta `node_modules`. Sin este paso, `npm run dev` fallaría porque faltarían React y Vite.

---

## 4. Estructura de carpetas del proyecto

Un proyecto React + Vite recién creado tiene esta estructura típica:

```
mi-app/
├── node_modules/        Dependencias instaladas (no se toca ni se sube al repositorio)
├── public/              Archivos estáticos servidos tal cual (favicon, imágenes públicas)
├── src/                 Código fuente de la aplicación
│   ├── assets/          Recursos importados desde el código (imágenes, etc.)
│   ├── App.jsx          Componente raíz de la aplicación
│   ├── App.css          Estilos del componente App
│   ├── index.css        Estilos globales
│   └── main.jsx         Punto de entrada: monta React en el HTML
├── index.html           Página HTML base (la única de la SPA)
├── package.json         Metadatos, dependencias y scripts del proyecto
├── vite.config.js       Configuración de Vite
└── .gitignore           Archivos y carpetas que Git debe ignorar
```

Puntos clave para entender el flujo:

- **`index.html`** es el punto de partida real. A diferencia de otros setups, en Vite el HTML es el que "invoca" al JavaScript mediante una etiqueta `<script type="module" src="/src/main.jsx">`. Contiene un elemento vacío, normalmente `<div id="root"></div>`, donde React inyectará toda la interfaz.
- **`src/main.jsx`** es el punto de entrada de JavaScript. Aquí React toma el elemento `root` del HTML y renderiza dentro de él el componente `App`.
- **`src/App.jsx`** es el componente raíz que tú editas para construir la aplicación.
- **`public/`** frente a **`src/assets/`:** lo que va en `public/` se sirve sin procesar y se referencia por ruta absoluta; lo que va en `src/assets/` se importa desde el código y Vite lo optimiza durante el *build*.

Ejemplo del contenido de `src/main.jsx` en React 19:

```jsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './index.css'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```

Explicación línea a línea:

- `createRoot` (de `react-dom/client`) crea la raíz de renderizado de React sobre el `<div id="root">`. Es la API introducida en React 18 y vigente en React 19.
- `render(...)` indica qué componente dibujar dentro de esa raíz: en este caso `<App />`.
- `StrictMode` es un componente de ayuda al desarrollo: activa comprobaciones y avisos adicionales para detectar código problemático. No afecta a producción y no renderiza nada visible.

---

## 5. Scripts de npm

En `package.json` hay una sección `scripts` con los comandos habituales:

```json
{
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  }
}
```

Significado de cada uno:

- **`npm run dev`** — arranca el servidor de desarrollo con HMR. Es el que usas mientras programas.
- **`npm run build`** — genera la versión optimizada para producción en la carpeta `dist/`. Minifica el código y agrupa los archivos.
- **`npm run preview`** — sirve localmente el contenido de `dist/` para comprobar cómo se comportará la versión de producción antes de desplegarla. **No** es un servidor de producción real; solo sirve para verificar.

> **Motivo de tener `build` y `preview` separados:** `build` produce los archivos; `preview` los sirve. Separarlos permite revisar el resultado del empaquetado sin necesidad de subirlo a un servidor.

---

## 6. Configuración básica: vite.config.js

El archivo `vite.config.js` centraliza la configuración de Vite. Uno mínimo para React es:

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
```

Explicación:

- **`@vitejs/plugin-react`** es el plugin oficial que habilita el soporte de React: transformación de JSX y *Fast Refresh* (el HMR específico de React, que conserva el estado de los componentes al recargar).
- **`defineConfig`** es una función de ayuda que aporta autocompletado y validación de tipos al escribir la configuración. No es obligatoria, pero sí recomendable.

Opciones frecuentes que se añaden dentro del objeto de configuración:

```js
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,   // cambiar el puerto del dev server
    open: true,   // abrir el navegador automáticamente al arrancar
  },
})
```

Para el alcance de este proyecto no suele hacer falta más configuración; una de las ventajas de Vite es que funciona bien con valores por defecto (*convention over configuration*).

---

## 7. Variables de entorno

Vite gestiona las variables de entorno mediante archivos `.env`. Es el mecanismo correcto para guardar valores que no deben escribirse directamente en el código, como claves de API.

Reglas importantes:

- Las variables que quieras exponer al código del navegador **deben** empezar por el prefijo `VITE_`. Por ejemplo: `VITE_API_KEY=xxxx`.
- Se acceden desde el código con `import.meta.env.VITE_API_KEY`.
- El archivo `.env` debe listarse en `.gitignore` para no subir secretos al repositorio.

```
# archivo .env
VITE_API_URL=https://api.ejemplo.com
```

```jsx
const url = import.meta.env.VITE_API_URL
```

> **Motivo del prefijo `VITE_`:** por seguridad, Vite solo inyecta en el código del cliente las variables con ese prefijo. Así se evita filtrar accidentalmente al navegador secretos del servidor que no llevan el prefijo.

---

## 8. Resumen del flujo de arranque

Esquema conceptual de cómo se conecta todo al abrir la aplicación:

```
index.html
   └── <div id="root">            (contenedor vacío)
   └── <script src="/src/main.jsx">
              │
              ▼
        src/main.jsx
              │  createRoot(root).render(<App />)
              ▼
        src/App.jsx                (componente raíz)
              │
              ▼
     Árbol de componentes React    (el resto de la interfaz)
```

Pasos mínimos para tener un proyecto en marcha, de principio a fin:

1. Comprobar la versión de Node (`node -v`).
2. Crear el proyecto (`npm create vite@latest`).
3. Entrar en la carpeta (`cd mi-app`).
4. Instalar dependencias (`npm install`).
5. Arrancar el servidor (`npm run dev`).
6. Editar `src/App.jsx` y ver los cambios en el navegador al guardar.
