// Conexión con la API (se corre con: uvicorn app:app desde la carpeta src)
const API_URL = 'http://localhost:8000';

// GET /catalogs/{nombre}: listas de usuarios, categorías, hábitos, retos y ciudades
async function catalogo(nombre, params = {}) {
  const url = new URL(`${API_URL}/catalogs/${nombre}`);
  for (const [clave, valor] of Object.entries(params)) url.searchParams.set(clave, valor);
  const respuesta = await fetch(url);
  if (!respuesta.ok) throw new Error(`Error ${respuesta.status} en el catálogo ${nombre}`);
  return (await respuesta.json()).values;
}

// POST /queries/{nombre}: cualquiera de las 24 consultas, con sus parámetros en JSON
async function consulta(nombre, params = {}) {
  const respuesta = await fetch(`${API_URL}/queries/${nombre}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });
  if (!respuesta.ok) throw new Error(`Error ${respuesta.status} en la consulta ${nombre}`);
  return respuesta.json();
}
