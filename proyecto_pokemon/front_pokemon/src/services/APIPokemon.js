const URL_API_POKEMON = '/api/pokemon/'

const APIPokemon = {
  async buscar(nombrePokemon) {
    const nombre = encodeURIComponent(nombrePokemon.trim().toLowerCase())
    const respuesta = await fetch(`${URL_API_POKEMON}${nombre}/`)

    if (!respuesta.ok) {
      if (respuesta.status === 404) throw new Error('Pokémon no encontrado')
      throw new Error('No se pudo consultar el servicio Pokémon')
    }

    return respuesta.json()
  },
}

export default APIPokemon
