async function solicitar(metodo, id, datos, signal) {
  const ruta = id == null ? '/api/vehiculos/' : '/api/vehiculos/' + id + '/'
  const respuesta = await fetch(ruta, {
    method: metodo,
    signal,
    headers: datos ? { 'Content-Type': 'application/json' } : undefined,
    body: datos ? JSON.stringify(datos) : undefined,
  })
  if (respuesta.status === 204) return
  const contenido = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    const detalle = contenido && Object.entries(contenido)
      .map(([campo, mensaje]) => campo + ': ' + mensaje).join(' · ')
    throw new Error(detalle || 'La API devolvió HTTP ' + respuesta.status)
  }
  return contenido
}

export const vehiculos = {
  listar: signal => solicitar('GET', null, null, signal),
  crear: datos => solicitar('POST', null, datos),
  actualizar: (id, datos) => solicitar('PUT', id, datos),
  eliminar: id => solicitar('DELETE', id),
}
