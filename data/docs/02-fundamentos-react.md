# Fundamentos de React

> Documento 2 de la base de conocimiento del asistente experto.
> Ámbito: conceptos base de React necesarios para construir la interfaz de una aplicación web.
> Versión de referencia: React 19.2.

---

## 1. Qué es React

React es una librería de JavaScript para construir interfaces de usuario (*user interfaces*, UI). Su idea central es dividir la interfaz en piezas reutilizables llamadas **componentes** (*components*), y describir *qué* debe mostrarse en cada estado de la aplicación, dejando que React se encargue de actualizar el navegador cuando los datos cambian.

Este enfoque se llama **declarativo**: en lugar de dar instrucciones paso a paso al navegador ("crea este elemento, añádelo aquí, cámbialo cuando pase esto"), describes el resultado deseado para cada situación y React calcula los cambios mínimos necesarios en el DOM (*Document Object Model*, la representación de la página que maneja el navegador).

---

## 2. Componentes

Un **componente** es una función de JavaScript que devuelve la descripción de una parte de la interfaz. Por convención, el nombre de un componente empieza siempre por **mayúscula**.

```jsx
function Saludo() {
  return <h1>Hola, mundo</h1>
}

export default Saludo
```

Puntos importantes:

- El nombre en mayúscula no es un capricho de estilo: React distingue entre etiquetas HTML normales (en minúscula, como `<div>`) y componentes propios (en mayúscula, como `<Saludo>`). Si lo escribes en minúscula, React lo tratará como una etiqueta HTML y no funcionará.
- `export default` permite que el componente se importe desde otros archivos. Es lo que hace posible que `main.jsx` importe `App`.

Los componentes se combinan anidándolos unos dentro de otros, formando un **árbol de componentes** (*component tree*):

```jsx
function App() {
  return (
    <div>
      <Saludo />
      <Saludo />
    </div>
  )
}
```

> **Motivo de reutilizar componentes:** al encapsular una pieza de interfaz en un componente, puedes usarla tantas veces como quieras y cambiarla en un único sitio. Esto reduce la duplicación de código y los errores.

---

## 3. JSX

**JSX** (*JavaScript XML*) es la sintaxis que permite escribir marcado parecido a HTML dentro del código JavaScript. No es HTML real: es azúcar sintáctico que Vite (con el plugin de React) transforma en llamadas a funciones de React.

Reglas fundamentales de JSX:

1. **Un componente debe devolver un único elemento raíz.** Si necesitas devolver varios elementos hermanos, envuélvelos en un `<div>` o en un *Fragment* (`<>...</>`), que agrupa sin añadir un nodo extra al DOM:

   ```jsx
   function Lista() {
     return (
       <>
         <li>Uno</li>
         <li>Dos</li>
       </>
     )
   }
   ```

2. **Todas las etiquetas deben cerrarse.** Incluso las que en HTML se dejan abiertas, como `<img>` o `<br>`, en JSX se escriben cerradas: `<img />`, `<br />`.

3. **Algunos atributos cambian de nombre** porque `class` y `for` son palabras reservadas en JavaScript. Se escriben:
   - `class` → `className`
   - `for` → `htmlFor`

4. **Para insertar JavaScript dentro del marcado se usan llaves `{ }`.** Dentro de las llaves puede ir cualquier expresión de JavaScript (una variable, una operación, una llamada a función):

   ```jsx
   function Perfil() {
     const nombre = 'Annie'
     return <p>Usuario: {nombre}</p>
   }
   ```

> **Motivo de las llaves:** JSX separa claramente el marcado estático del contenido dinámico. Todo lo que va entre llaves se evalúa como JavaScript; el resto se trata como texto o etiquetas.

---

## 4. Props

Las **props** (abreviatura de *properties*) son los datos que un componente recibe de su componente padre. Permiten configurar un componente desde fuera y son la vía principal para pasar información **de padre a hijo**.

```jsx
function Saludo(props) {
  return <h1>Hola, {props.nombre}</h1>
}

function App() {
  return <Saludo nombre="Annie" />
}
```

Es habitual usar **desestructuración** (*destructuring*) para leer las props de forma más limpia:

```jsx
function Saludo({ nombre }) {
  return <h1>Hola, {nombre}</h1>
}
```

Características clave de las props:

- Son de **solo lectura** (*read-only*). Un componente **nunca** debe modificar sus propias props. Este principio se resume en que los componentes deben comportarse como funciones puras respecto a sus props.
- Pueden ser de cualquier tipo: texto, números, booleanos, objetos, arrays e incluso funciones.
- Existe una prop especial, **`children`**, que contiene todo lo que se escribe entre las etiquetas de apertura y cierre del componente:

  ```jsx
  function Tarjeta({ children }) {
    return <div className="tarjeta">{children}</div>
  }

  function App() {
    return (
      <Tarjeta>
        <p>Contenido dentro de la tarjeta</p>
      </Tarjeta>
    )
  }
  ```

> **Motivo de que las props sean inmutables:** garantizar que un componente no cambie sus props hace que el flujo de datos sea predecible. Los datos fluyen en una sola dirección (de padre a hijo), lo que se conoce como *one-way data flow* y facilita razonar sobre la aplicación.

---

## 5. State (estado)

El **state** (estado) son los datos que un componente gestiona internamente y que pueden **cambiar con el tiempo**, normalmente en respuesta a acciones del usuario. Mientras las props vienen de fuera y no se modifican, el state es interno y sí cambia.

El estado se declara con el hook `useState` (los hooks se tratan en detalle en el documento 3):

```jsx
import { useState } from 'react'

function Contador() {
  const [cuenta, setCuenta] = useState(0)

  return (
    <button onClick={() => setCuenta(cuenta + 1)}>
      Has pulsado {cuenta} veces
    </button>
  )
}
```

Explicación:

- `useState(0)` declara una variable de estado con valor inicial `0`.
- Devuelve un array de dos elementos: el **valor actual** (`cuenta`) y una **función para actualizarlo** (`setCuenta`).
- Al llamar a `setCuenta`, React vuelve a renderizar (*re-render*) el componente con el nuevo valor, y la interfaz se actualiza automáticamente.

**Diferencia esencial entre props y state:**

| Aspecto        | Props                          | State                             |
|----------------|--------------------------------|-----------------------------------|
| Origen         | Vienen del componente padre    | Se gestiona dentro del componente |
| Modificable    | No (solo lectura)              | Sí (con su función `set...`)      |
| Propósito      | Configurar el componente       | Guardar datos que cambian         |

> **Motivo de no modificar el estado directamente:** nunca se debe hacer `cuenta = cuenta + 1`. React solo detecta un cambio y vuelve a renderizar cuando usas la función `set...`. Modificar la variable a mano no dispara la actualización de la interfaz.

---

## 6. Manejo de eventos

React gestiona los eventos del usuario (clics, escritura, envío de formularios) mediante atributos en camelCase, como `onClick`, `onChange` o `onSubmit`. Se les pasa una **función** que se ejecutará cuando ocurra el evento.

```jsx
function Boton() {
  function manejarClic() {
    alert('Botón pulsado')
  }

  return <button onClick={manejarClic}>Púlsame</button>
}
```

Detalle importante: se pasa la **referencia a la función** (`onClick={manejarClic}`), no su llamada (`onClick={manejarClic()}`). Si escribes los paréntesis, la función se ejecutaría inmediatamente al renderizar, no al hacer clic.

Para eventos que necesitan datos, se suele usar una función flecha (*arrow function*):

```jsx
<button onClick={() => borrar(id)}>Borrar</button>
```

Los formularios y campos de entrada usan `onChange` para reaccionar a cada cambio, leyendo el valor con `event.target.value`:

```jsx
function Campo() {
  const [texto, setTexto] = useState('')
  return (
    <input
      value={texto}
      onChange={(event) => setTexto(event.target.value)}
    />
  )
}
```

Este patrón, en el que el valor del `input` está controlado por el estado de React, se llama **componente controlado** (*controlled component*).

---

## 7. Renderizado condicional

Mostrar u ocultar partes de la interfaz según una condición se hace con las herramientas normales de JavaScript.

Con el operador ternario (elegir entre dos opciones):

```jsx
function Estado({ conectado }) {
  return <p>{conectado ? 'En línea' : 'Desconectado'}</p>
}
```

Con el operador `&&` (mostrar algo solo si se cumple la condición):

```jsx
function Aviso({ hayMensajes }) {
  return (
    <div>
      {hayMensajes && <span>Tienes mensajes nuevos</span>}
    </div>
  )
}
```

> **Cuidado con `&&` y los números:** si la condición a la izquierda de `&&` es el número `0`, React mostrará ese `0` en pantalla. Por eso, con contadores, es más seguro comparar de forma explícita, por ejemplo `cantidad > 0 && ...`.

---

## 8. Renderizado de listas

Para mostrar una colección de elementos se recorre un array con el método `map`, devolviendo un elemento JSX por cada dato:

```jsx
function ListaTareas({ tareas }) {
  return (
    <ul>
      {tareas.map((tarea) => (
        <li key={tarea.id}>{tarea.texto}</li>
      ))}
    </ul>
  )
}
```

El atributo **`key`** es obligatorio en los elementos de una lista y debe ser un valor **único y estable** para cada elemento (habitualmente un identificador del dato).

> **Motivo de `key`:** React usa la `key` para identificar qué elementos han cambiado, se han añadido o se han eliminado entre renders, y así actualizar el DOM de forma eficiente. Usar el índice del array como `key` está desaconsejado cuando la lista puede reordenarse o modificarse, porque puede provocar errores sutiles de renderizado.

---

## 9. Resumen conceptual

```
Componente
   ├── recibe PROPS (datos de fuera, solo lectura)
   ├── gestiona STATE (datos internos que cambian)
   ├── devuelve JSX (descripción de la interfaz)
   └── responde a EVENTOS (onClick, onChange...)
                │
                ▼
        cambia el STATE
                │
                ▼
        React re-renderiza
                │
                ▼
     el DOM se actualiza solo
```

Ideas para recordar:

1. La interfaz se construye componiendo **componentes**.
2. Los datos fluyen de padre a hijo mediante **props** (solo lectura).
3. Los datos que cambian viven en el **state** y se actualizan con la función `set...`.
4. Cambiar el estado provoca un nuevo render, y React actualiza el DOM automáticamente.
