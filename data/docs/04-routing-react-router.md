# Routing con React Router

> Documento 4 de la base de conocimiento del asistente experto.
> Ámbito: navegación entre vistas dentro de una Single Page Application con React Router.
> Versión de referencia: React Router v8 (compatible con React 19 y Vite 7+). El enfoque descrito
> (modo declarativo) es estable y equivalente en las versiones 6, 7 y 8.

---

## 1. Qué problema resuelve el routing

Una aplicación React creada con Vite es una **Single Page Application** (SPA): existe un único archivo `index.html` y el contenido cambia sin recargar la página. El navegador, por defecto, no sabe mostrar distintas "páginas" (inicio, detalle, contacto) dentro de esa única página.

El **routing** (enrutado) resuelve esto: asocia cada **ruta** (la parte de la URL después del dominio, por ejemplo `/productos/42`) con un componente concreto, y cambia lo que se muestra según la URL, todo sin recargar. **React Router** es la librería estándar para hacerlo en React.

---

## 2. Instalación

React Router se instala como una dependencia más del proyecto:

```bash
npm install react-router
```

A partir de la versión 7, los componentes y hooks se importan directamente del paquete `react-router`. En proyectos y tutoriales antiguos se usaba `react-router-dom`; sigue funcionando por compatibilidad, pero en versiones actuales la referencia es `react-router`.

Este documento describe el **modo declarativo**, que es el más sencillo para una SPA y suficiente para el alcance del proyecto. React Router ofrece además modos más avanzados (con carga de datos por ruta), que quedan fuera de este alcance esencial.

---

## 3. Configuración básica: router, rutas y salida

El routing declarativo se apoya en cuatro piezas:

- **`BrowserRouter`**: componente que envuelve la aplicación y activa el enrutado basado en la URL del navegador. Se coloca en la raíz.
- **`Routes`**: contenedor que agrupa todas las rutas y muestra la que coincide con la URL actual.
- **`Route`**: define una correspondencia entre una ruta (`path`) y el componente a mostrar (`element`).
- **`Link`**: sustituye a la etiqueta `<a>` para navegar sin recargar la página.

Configuración típica en `App.jsx`:

```jsx
import { BrowserRouter, Routes, Route } from 'react-router'
import Inicio from './pages/Inicio'
import Productos from './pages/Productos'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/productos" element={<Productos />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
```

Con esto:

- La URL `/` muestra el componente `Inicio`.
- La URL `/productos` muestra el componente `Productos`.

> **Motivo de envolver todo en `BrowserRouter`:** cualquier componente que use funcionalidades de routing (enlaces, lectura de parámetros, navegación) debe estar "dentro" del router. Por eso `BrowserRouter` se coloca lo más arriba posible del árbol de componentes.

---

## 4. Navegación con Link y NavLink

Para pasar de una vista a otra **no** se usa la etiqueta `<a href>` habitual, porque provocaría una recarga completa de la página y se perdería el estado de la SPA. En su lugar se usa `Link`:

```jsx
import { Link } from 'react-router'

function Menu() {
  return (
    <nav>
      <Link to="/">Inicio</Link>
      <Link to="/productos">Productos</Link>
    </nav>
  )
}
```

La diferencia con `<a>`: `Link` intercepta el clic, cambia la URL y muestra el componente correspondiente **sin recargar** la página.

Existe una variante, **`NavLink`**, pensada para menús de navegación. Aplica automáticamente una clase o estilo al enlace de la ruta activa, lo que permite resaltar la sección en la que se encuentra el usuario:

```jsx
import { NavLink } from 'react-router'

<NavLink
  to="/productos"
  className={({ isActive }) => (isActive ? 'activo' : '')}
>
  Productos
</NavLink>
```

---

## 5. Parámetros de ruta

Muchas veces una misma vista sirve para distintos datos: por ejemplo, el detalle de un producto según su identificador. Para eso se usan **parámetros de ruta** (*route params*), definidos con dos puntos (`:`):

```jsx
<Route path="/productos/:id" element={<DetalleProducto />} />
```

Dentro del componente, el valor del parámetro se lee con el hook **`useParams`**:

```jsx
import { useParams } from 'react-router'

function DetalleProducto() {
  const { id } = useParams()
  return <h1>Detalle del producto {id}</h1>
}
```

Así, la URL `/productos/42` mostrará "Detalle del producto 42", y `/productos/7` mostrará el 7, reutilizando el mismo componente.

> **Motivo de los parámetros:** evitan tener que declarar una ruta por cada dato. Una sola ruta con `:id` cubre todos los productos, y el componente decide qué mostrar según el valor recibido.

---

## 6. Navegación programática

A veces hay que navegar como consecuencia de una acción, no de un clic en un enlace (por ejemplo, tras enviar un formulario). Para eso se usa el hook **`useNavigate`**, que devuelve una función para cambiar de ruta desde el código:

```jsx
import { useNavigate } from 'react-router'

function Formulario() {
  const navigate = useNavigate()

  function manejarEnvio(event) {
    event.preventDefault()
    // ... guardar datos ...
    navigate('/productos')   // redirige tras guardar
  }

  return <form onSubmit={manejarEnvio}>{/* campos */}</form>
}
```

La función `navigate` acepta una ruta de destino. También admite `navigate(-1)` para volver a la página anterior, imitando el botón "atrás" del navegador.

---

## 7. Rutas anidadas y layouts

Las **rutas anidadas** (*nested routes*) permiten que varias vistas compartan una estructura común (por ejemplo, una cabecera y un menú fijos) y solo cambie la parte interior. Se declara una ruta padre con rutas hijas dentro:

```jsx
import { BrowserRouter, Routes, Route, Outlet, Link } from 'react-router'

function Layout() {
  return (
    <div>
      <header>
        <Link to="/">Inicio</Link>
        <Link to="/productos">Productos</Link>
      </header>

      {/* Aquí se renderiza la ruta hija activa */}
      <main>
        <Outlet />
      </main>
    </div>
  )
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Inicio />} />
          <Route path="productos" element={<Productos />} />
          <Route path="productos/:id" element={<DetalleProducto />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```

Claves de este patrón:

- **`Outlet`**: es el hueco donde React Router inserta el componente de la ruta hija activa. El `Layout` (cabecera, menú) se mantiene fijo y solo cambia lo que hay dentro del `Outlet`.
- **`index`**: la ruta `index` es la que se muestra cuando la URL coincide exactamente con la ruta del padre (`/`), sin segmento adicional.

> **Motivo de usar layouts con `Outlet`:** evita repetir la cabecera y el menú en cada página. Se define una vez en el `Layout` y todas las rutas hijas lo heredan, cambiando solo el contenido interior.

---

## 8. Ruta "no encontrada" (404)

Para mostrar una vista cuando ninguna ruta coincide con la URL, se usa una ruta comodín con `path="*"`:

```jsx
<Route path="*" element={<NoEncontrado />} />
```

El asterisco coincide con cualquier ruta no definida previamente, por lo que se coloca la última. Es la forma habitual de implementar una página de error 404.

---

## 9. Resumen conceptual

```
BrowserRouter                (envuelve la app, activa el routing)
   └── Routes                (muestra la ruta que coincide con la URL)
         ├── Route "/"        → componente Inicio
         ├── Route "/productos"        → componente Productos
         ├── Route "/productos/:id"    → componente DetalleProducto (useParams)
         └── Route "*"        → componente NoEncontrado (404)

Navegar:
   Link / NavLink   → navegación por clic (sin recargar)
   useNavigate      → navegación desde código (tras un formulario, etc.)

Compartir estructura:
   Layout + <Outlet />   → cabecera/menú fijos, contenido variable
```

Piezas mínimas que hay que recordar: envolver la app en `BrowserRouter`, declarar las correspondencias con `Routes`/`Route`, navegar con `Link` (nunca con `<a>`), leer parámetros con `useParams` y redirigir desde código con `useNavigate`.
