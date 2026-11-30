import { useEffect, useState } from 'react'
import { vehiculos } from './services/vehiculos'

const inicial = { patente: '', marca: '', modelo: '', anio: '', precio: '', disponible: true }
const moneda = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' })

export default function App() {
  const [lista, setLista] = useState([])
  const [datos, setDatos] = useState(inicial)
  const [editando, setEditando] = useState(null)
  const [error, setError] = useState('')
  const [cargando, setCargando] = useState(true)
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    const control = new AbortController()
    vehiculos.listar(control.signal)
      .then(setLista)
      .catch(fallo => { if (!control.signal.aborted) setError(fallo.message) })
      .finally(() => { if (!control.signal.aborted) setCargando(false) })
    return () => control.abort()
  }, [])

  function cancelar() {
    setDatos(inicial)
    setEditando(null)
  }

  async function guardar(evento) {
    evento.preventDefault()
    setGuardando(true)
    setError('')
    try {
      const guardado = editando === null
        ? await vehiculos.crear(datos)
        : await vehiculos.actualizar(editando, datos)
      setLista(actual => [...actual.filter(item => item.id !== guardado.id), guardado]
        .sort((a, b) => a.patente.localeCompare(b.patente)))
      cancelar()
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setGuardando(false)
    }
  }

  async function eliminar(item) {
    if (!window.confirm('¿Eliminar ' + item.patente + ' del inventario?')) return
    setGuardando(true)
    setError('')
    try {
      await vehiculos.eliminar(item.id)
      setLista(actual => actual.filter(fila => fila.id !== item.id))
      if (editando === item.id) cancelar()
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      setGuardando(false)
    }
  }

  return (
    <main>
      <header>
        <p>Automotora</p>
        <h1>Inventario de vehículos</h1>
      </header>
      {error && <p role="alert" className="error">{error}</p>}
      <div className="panel">
        <section aria-label="Vehículos registrados">
          <h2>Vehículos registrados</h2>
          {cargando && <p role="status">Cargando inventario…</p>}
          {!cargando && !error && lista.length === 0 && <p>El inventario está vacío.</p>}
          <ul>
            {lista.map(item => (
              <li key={item.id}>
                <strong>{item.marca} {item.modelo}</strong>
                <p>{item.patente} · {item.anio} · {moneda.format(item.precio)}</p>
                <p>{item.disponible ? 'Disponible' : 'No disponible'}</p>
                <div className="acciones">
                  <button disabled={guardando} onClick={() => { setDatos(item); setEditando(item.id) }}>Editar</button>
                  <button disabled={guardando} onClick={() => eliminar(item)}>Eliminar</button>
                </div>
              </li>
            ))}
          </ul>
        </section>
        <form onSubmit={guardar}>
          <h2>{editando === null ? 'Registrar vehículo' : 'Editar vehículo'}</h2>
          <fieldset disabled={cargando || guardando}>
            {[
              ['patente', 'Patente', 'text', undefined, 12],
              ['marca', 'Marca', 'text', undefined, 60],
              ['modelo', 'Modelo', 'text', undefined, 80],
              ['anio', 'Año', 'number', 1886],
              ['precio', 'Precio (CLP)', 'number', 0],
            ].map(([campo, etiqueta, tipo, minimo, longitud]) => (
              <label key={campo}>
                {etiqueta}
                <input required type={tipo} min={minimo} max={campo === 'anio' ? 2100 : undefined}
                  maxLength={longitud} value={datos[campo]}
                  onChange={evento => setDatos({ ...datos, [campo]: evento.target.value })} />
              </label>
            ))}
            <label className="check">
              <input type="checkbox" checked={datos.disponible}
                onChange={evento => setDatos({ ...datos, disponible: evento.target.checked })} />
              Disponible
            </label>
            <div className="acciones">
              <button className="principal" type="submit">{guardando ? 'Procesando…' : 'Guardar'}</button>
              {editando !== null && <button type="button" onClick={cancelar}>Cancelar</button>}
            </div>
          </fieldset>
        </form>
      </div>
    </main>
  )
}
