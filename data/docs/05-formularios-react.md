# Manejo de formularios en React

> Documento 5 de la base de conocimiento del asistente experto.
> Ámbito: captura y validación de datos del usuario mediante formularios en una aplicación React.
> Versión de referencia: React 19.2.

---

## 1. Por qué los formularios se tratan de forma especial

Los formularios son la vía principal por la que el usuario introduce datos en una aplicación web:
campos de texto, selectores, casillas, botones de envío. En una página HTML tradicional el
navegador gestiona el estado de cada campo por su cuenta y, al enviar el formulario, recarga la
página. En una aplicación React (una *Single Page Application*) queremos evitar esa recarga y que
sea React quien controle los valores, para poder validarlos, transformarlos o enviarlos a una API.

Por eso en React existen dos formas de trabajar con formularios: **componentes controlados** y
**componentes no controlados**. Entender la diferencia es la base de todo el documento.

---

## 2. Componentes controlados (controlled components)

Un **componente controlado** es un campo de formulario cuyo valor está gobernado por el estado
(*state*) de React. El campo no guarda su propio valor: lo lee del estado, y cualquier cambio pasa
por una función que actualiza ese estado.

```jsx
import { useState } from 'react'

function CampoNombre() {
  const [nombre, setNombre] = useState('')

  return (
    <input
      type="text"
      value={nombre}
      onChange={(event) => setNombre(event.target.value)}
    />
  )
}
```

El flujo es un ciclo cerrado:

```
Usuario escribe
      │  dispara onChange
      ▼
setNombre(event.target.value)   → actualiza el state
      │
      ▼
React re-renderiza
      │
      ▼
value={nombre}   → el input muestra el nuevo valor
```

Dos props hacen posible el control:

- **`value`**: fija lo que muestra el campo, tomándolo del estado.
- **`onChange`**: se dispara en cada pulsación y actualiza el estado con `event.target.value`.

> **Motivo de usar componentes controlados:** al tener el valor en el estado de React, en todo
> momento se conoce el contenido del campo. Esto permite validar mientras se escribe, deshabilitar
> el botón de envío si algo no es válido, formatear el texto o rellenar el campo desde código. Es el
> enfoque recomendado por defecto.

---

## 3. Distintos tipos de campo

Todos los campos siguen el mismo patrón (`value` + `onChange`), con pequeñas particularidades.

**Área de texto (`textarea`):** en HTML el texto va entre etiquetas; en React se usa `value`, igual
que en un `input`.

```jsx
<textarea value={mensaje} onChange={(e) => setMensaje(e.target.value)} />
```

**Selector (`select`):** el valor seleccionado se controla con `value` en el propio `<select>`.

```jsx
<select value={pais} onChange={(e) => setPais(e.target.value)}>
  <option value="es">España</option>
  <option value="fr">Francia</option>
</select>
```

**Casilla (`checkbox`):** no usa `value`, sino `checked`, y su estado es un booleano. El valor se
lee de `event.target.checked`, no de `.value`.

```jsx
<input
  type="checkbox"
  checked={acepta}
  onChange={(e) => setAcepta(e.target.checked)}
/>
```

> **Motivo de la diferencia en el checkbox:** una casilla no tiene un texto como valor, sino un
> estado de marcado/desmarcado. Por eso React usa `checked` (booleano) en lugar de `value` (texto).

---

## 4. Formularios con varios campos

Cuando hay muchos campos, declarar un `useState` por cada uno es tedioso. Un patrón habitual es
guardar todos los valores en un **único objeto de estado** y actualizarlo de forma inmutable usando
el atributo `name` de cada campo.

```jsx
import { useState } from 'react'

function FormularioContacto() {
  const [datos, setDatos] = useState({ nombre: '', email: '' })

  function manejarCambio(event) {
    const { name, value } = event.target
    setDatos((anterior) => ({ ...anterior, [name]: value }))
  }

  return (
    <form>
      <input name="nombre" value={datos.nombre} onChange={manejarCambio} />
      <input name="email" value={datos.email} onChange={manejarCambio} />
    </form>
  )
}
```

Claves de este patrón:

- Cada `input` tiene un atributo `name` que coincide con una propiedad del objeto de estado.
- El manejador usa `[name]` (una **clave computada**, *computed property name*) para actualizar
  solo la propiedad correspondiente.
- Se copia el objeto anterior con el operador *spread* (`...anterior`) para respetar la
  inmutabilidad del estado (ver documento 3).

> **Motivo de un único objeto de estado:** un solo manejador (`manejarCambio`) sirve para todos los
> campos, lo que reduce mucho el código repetido cuando el formulario crece.

---

## 5. Envío del formulario

El envío se gestiona con el evento `onSubmit` del elemento `<form>`. El paso imprescindible es
llamar a `event.preventDefault()` para **evitar que el navegador recargue la página**, que es su
comportamiento por defecto al enviar un formulario.

```jsx
function Formulario() {
  const [email, setEmail] = useState('')

  function manejarEnvio(event) {
    event.preventDefault()          // evita la recarga de la página
    console.log('Enviar:', email)   // aquí iría la llamada a la API
  }

  return (
    <form onSubmit={manejarEnvio}>
      <input value={email} onChange={(e) => setEmail(e.target.value)} />
      <button type="submit">Enviar</button>
    </form>
  )
}
```

Detalles importantes:

- El evento `onSubmit` se pone en el `<form>`, no en el botón.
- Un `<button type="submit">` (o pulsar Enter dentro de un campo) dispara el envío del formulario.
- Sin `event.preventDefault()`, la página se recargaría y se perdería el estado de la aplicación.

> **Motivo de `preventDefault`:** el envío de formularios nació para recargar la página con la
> respuesta del servidor. En una SPA no queremos eso: preferimos manejar los datos con JavaScript y
> actualizar la interfaz sin recargar. Por eso se cancela el comportamiento por defecto.

---

## 6. Validación básica

Como el valor de cada campo está en el estado, validar es simplemente comprobar ese estado. Se puede
validar en el envío o mientras se escribe, y mostrar mensajes de error de forma condicional.

```jsx
function FormularioEmail() {
  const [email, setEmail] = useState('')
  const [error, setError] = useState('')

  function manejarEnvio(event) {
    event.preventDefault()
    if (!email.includes('@')) {
      setError('El email no es válido')
      return
    }
    setError('')
    // ... enviar datos ...
  }

  return (
    <form onSubmit={manejarEnvio}>
      <input value={email} onChange={(e) => setEmail(e.target.value)} />
      {error && <p style={{ color: 'red' }}>{error}</p>}
      <button type="submit">Enviar</button>
    </form>
  )
}
```

Buenas prácticas de validación:

- Mostrar los errores de forma clara y junto al campo afectado.
- Se puede deshabilitar el botón de envío mientras el formulario no sea válido
  (`<button disabled={!esValido}>`), para guiar al usuario.
- Para reglas complejas o formularios grandes existen librerías especializadas (por ejemplo,
  *React Hook Form*), pero para casos sencillos el estado propio es suficiente.

---

## 7. Componentes no controlados (uncontrolled components)

Un **componente no controlado** deja que el DOM gestione el valor del campo, y React lo lee solo
cuando lo necesita (habitualmente en el envío) mediante una *ref* (ver documento 3).

```jsx
import { useRef } from 'react'

function FormularioSimple() {
  const nombreRef = useRef(null)

  function manejarEnvio(event) {
    event.preventDefault()
    console.log(nombreRef.current.value)
  }

  return (
    <form onSubmit={manejarEnvio}>
      <input ref={nombreRef} defaultValue="" />
      <button type="submit">Enviar</button>
    </form>
  )
}
```

Diferencias frente al controlado:

- Se usa `defaultValue` (valor inicial) en vez de `value`, y no hace falta `onChange`.
- El valor se lee del DOM con `ref.current.value` solo cuando se necesita.

**Cuándo usar cada uno:**

| Situación                                             | Enfoque recomendado      |
|-------------------------------------------------------|--------------------------|
| Validar o reaccionar mientras se escribe              | Controlado               |
| Formulario sencillo, leer el valor solo al enviar     | No controlado (aceptable)|
| Necesitar el valor en el estado para otra lógica      | Controlado               |

> **Motivo de conocer ambos:** el enfoque controlado es el estándar y el más flexible, pero el no
> controlado es más simple para formularios triviales o al integrar con código que no usa React. Por
> defecto, y salvo motivo concreto, se recomienda el controlado.

---

## 8. Resumen conceptual

```
Componente CONTROLADO (recomendado por defecto)
   input: value={estado}  +  onChange={actualiza estado}
        → React conoce el valor en todo momento → fácil validar/transformar

Componente NO CONTROLADO
   input: defaultValue  +  ref
        → el DOM guarda el valor → React lo lee solo al enviar

Envío
   <form onSubmit={...}>  +  event.preventDefault()  → sin recarga de página

Validación
   comprobar el estado → mostrar error condicional → (opcional) deshabilitar botón
```

Ideas para recordar:

1. Un campo controlado vincula `value` al estado y lo actualiza en `onChange`.
2. En formularios grandes, guardar todos los valores en un objeto de estado y usar el `name` del
   campo para actualizar la propiedad correcta.
3. En el envío, `event.preventDefault()` evita la recarga de la página.
4. La validación se reduce a comprobar el estado y mostrar mensajes de forma condicional.
