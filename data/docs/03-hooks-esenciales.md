# Hooks esenciales de React

> Documento 3 de la base de conocimiento del asistente experto.
> Ámbito: los hooks más usados para gestionar estado y efectos en componentes funcionales.
> Versión de referencia: React 19.2.

---

## 1. Qué es un hook

Un **hook** es una función especial de React que permite "engancharse" (*to hook into*) a funcionalidades internas de React, como el estado o el ciclo de vida, desde un componente funcional (una función). Todos los hooks tienen nombres que empiezan por `use` (por ejemplo, `useState`, `useEffect`).

Antes de los hooks, para usar estado había que escribir componentes como clases. Los hooks permitieron usar todas esas capacidades con simples funciones, que son más sencillas de leer y escribir. Hoy los componentes funcionales con hooks son el estándar.

---

## 2. Reglas de los hooks

Los hooks tienen dos reglas obligatorias. Incumplirlas produce errores difíciles de detectar, por lo que conviene entenderlas bien:

1. **Solo se llaman en el nivel superior del componente.** No se pueden llamar dentro de bucles, condiciones (`if`) ni funciones anidadas. Deben ejecutarse siempre en el mismo orden en cada render.

2. **Solo se llaman desde componentes de React o desde otros hooks.** No se llaman desde funciones normales de JavaScript.

> **Motivo de la regla del orden:** React identifica cada hook por el **orden** en que se llama durante el render, no por su nombre. Si un hook se llamara dentro de un `if`, ese orden cambiaría entre renders y React asociaría los estados equivocados. Por eso deben llamarse siempre, incondicionalmente, al principio del componente.

React incluye una regla de *linter* (`eslint-plugin-react-hooks`) que avisa automáticamente si se incumplen estas reglas. El proyecto creado con Vite ya la trae configurada.

---

## 3. useState — estado local

`useState` permite que un componente recuerde información entre renders. Ya se introdujo en el documento 2; aquí se profundiza.

```jsx
import { useState } from 'react'

function Formulario() {
  const [nombre, setNombre] = useState('')
  const [edad, setEdad] = useState(0)
  // ...
}
```

Aspectos importantes:

- **Valor inicial:** el argumento de `useState` solo se usa en el primer render. En los siguientes, React conserva el valor actual.
- **Actualización basada en el valor anterior:** cuando el nuevo estado depende del anterior, se debe pasar una **función actualizadora** en lugar del valor directo:

  ```jsx
  setCuenta((anterior) => anterior + 1)
  ```

  Esto evita errores cuando se hacen varias actualizaciones seguidas, porque React garantiza que `anterior` es el valor más reciente.

- **Estado con objetos o arrays:** el estado debe tratarse como **inmutable**. No se modifica el objeto existente, se crea uno nuevo. Por ejemplo, para añadir a un array:

  ```jsx
  setTareas((anteriores) => [...anteriores, nuevaTarea])
  ```

  Y para actualizar un campo de un objeto:

  ```jsx
  setUsuario((anterior) => ({ ...anterior, nombre: 'Nuevo' }))
  ```

> **Motivo de la inmutabilidad:** React decide si debe re-renderizar comparando si la referencia del estado ha cambiado. Si modificas el mismo objeto o array en su sitio (*in place*), la referencia no cambia y React puede no detectar la actualización. Crear un objeto/array nuevo con el operador *spread* (`...`) garantiza que React vea el cambio.

---

## 4. useEffect — efectos secundarios

`useEffect` sirve para ejecutar **efectos secundarios** (*side effects*): operaciones que ocurren fuera del renderizado puro, como llamadas a una API, suscripciones, temporizadores o manipulación directa del navegador.

```jsx
import { useState, useEffect } from 'react'

function Reloj() {
  const [hora, setHora] = useState(new Date())

  useEffect(() => {
    const id = setInterval(() => setHora(new Date()), 1000)

    // función de limpieza (cleanup)
    return () => clearInterval(id)
  }, [])

  return <p>{hora.toLocaleTimeString()}</p>
}
```

Estructura de `useEffect`, que recibe dos argumentos:

1. **Una función con el efecto.** Se ejecuta después de que el componente se haya renderizado.
2. **Un array de dependencias** (*dependency array*), que controla **cuándo** se vuelve a ejecutar el efecto:
   - `[]` (array vacío): el efecto se ejecuta **una sola vez**, tras el primer render. Útil para cargar datos iniciales.
   - `[a, b]`: el efecto se ejecuta tras el primer render y cada vez que cambie `a` o `b`.
   - **Sin array** (se omite el segundo argumento): el efecto se ejecuta tras **cada** render. Rara vez es lo que se quiere.

La **función de limpieza** (lo que devuelve el efecto) se ejecuta antes de volver a lanzar el efecto y cuando el componente se desmonta. Sirve para deshacer lo que hizo el efecto: cancelar temporizadores, cerrar conexiones, etc.

Ejemplo típico de carga de datos al montar el componente:

```jsx
useEffect(() => {
  fetch('https://api.ejemplo.com/datos')
    .then((respuesta) => respuesta.json())
    .then((datos) => setDatos(datos))
}, [])
```

> **Motivo del array de dependencias:** sin él, un efecto que actualiza el estado podría provocar un bucle infinito (efecto → cambia estado → re-render → efecto → ...). El array le dice a React exactamente de qué valores depende el efecto para no ejecutarlo de más.

> **Nota sobre StrictMode:** en desarrollo, `StrictMode` monta, desmonta y vuelve a montar cada componente una vez para ayudar a detectar efectos mal limpiados. Por eso puede parecer que un efecto con `[]` se ejecuta dos veces en desarrollo. En producción se ejecuta una sola vez. Es un comportamiento intencionado.

---

## 5. useRef — referencias persistentes

`useRef` crea una "caja" (*ref*) cuyo valor se conserva entre renders y cuya modificación **no** provoca un re-render. Tiene dos usos principales.

**Uso 1: acceder a un elemento del DOM.**

```jsx
import { useRef } from 'react'

function CampoConFoco() {
  const inputRef = useRef(null)

  function enfocar() {
    inputRef.current.focus()
  }

  return (
    <>
      <input ref={inputRef} />
      <button onClick={enfocar}>Enfocar</button>
    </>
  )
}
```

Al asignar `ref={inputRef}` a un elemento, `inputRef.current` pasa a apuntar a ese nodo del DOM, y se pueden usar sus métodos nativos (como `focus()`).

**Uso 2: guardar un valor mutable que no afecta a la interfaz**, por ejemplo el identificador de un temporizador o un contador interno que no debe mostrarse.

**Diferencia clave con `useState`:**

| Aspecto                     | useState        | useRef                 |
|-----------------------------|-----------------|------------------------|
| Cambiar el valor re-renderiza | Sí            | No                     |
| Uso principal               | Datos de la UI  | DOM o valores auxiliares |

> **Motivo de tener `useRef` aparte de `useState`:** hay valores que deben persistir pero que no forman parte de lo que se ve en pantalla. Guardarlos en el estado provocaría re-renders innecesarios; `useRef` los conserva sin ese coste.

---

## 6. Custom hooks — hooks propios

Un **custom hook** (hook personalizado) es una función propia cuyo nombre empieza por `use` y que reutiliza lógica basada en otros hooks. Sirve para extraer y compartir lógica de estado entre varios componentes sin repetir código.

Ejemplo: un hook que gestiona un valor booleano que se puede alternar.

```jsx
import { useState } from 'react'

function useToggle(inicial = false) {
  const [activo, setActivo] = useState(inicial)
  const alternar = () => setActivo((anterior) => !anterior)
  return [activo, alternar]
}
```

Uso en un componente:

```jsx
function Panel() {
  const [abierto, alternarAbierto] = useToggle()

  return (
    <div>
      <button onClick={alternarAbierto}>
        {abierto ? 'Ocultar' : 'Mostrar'}
      </button>
      {abierto && <p>Contenido del panel</p>}
    </div>
  )
}
```

> **Motivo de crear custom hooks:** si dos componentes necesitan la misma lógica (por ejemplo, cargar datos, gestionar un formulario o leer el tamaño de la ventana), extraerla a un custom hook evita duplicarla y mantiene los componentes centrados en la interfaz. Un custom hook debe empezar por `use` para que las reglas de los hooks se apliquen y el linter pueda comprobarlas.

---

## 7. Resumen de cuándo usar cada hook

```
¿Necesito guardar un dato que, al cambiar, actualiza la interfaz?
        → useState

¿Necesito ejecutar código en respuesta a que el componente se
  renderiza o a que un dato cambia (API, temporizadores, suscripciones)?
        → useEffect

¿Necesito acceder a un elemento del DOM, o guardar un valor que
  persiste pero NO debe re-renderizar?
        → useRef

¿Estoy repitiendo la misma lógica de hooks en varios componentes?
        → crear un custom hook (useAlgo)
```

Recordatorio de las dos reglas que aplican a todos ellos: llamarlos siempre en el nivel superior del componente y solo desde componentes o desde otros hooks.
