// Pantalla Rankings y ciudades
iniciar('rankings', async (usuario) => {
  // MongoDB R4: top 10 rachas de una ciudad
  const ciudades = await catalogo('cities');
  const selCiudad = llenarSelect('ciudad', ciudades.map(c => [c, c]), usuario.city);
  const cargarTop = () => llenar('top-rachas',
    () => consulta('top_users_streak_by_city', { city: selCiudad.value }),
    filas => (filas.length
      ? `<div class="lista">${filas.map((u, i) => {
        const yo = u._id === usuario.id;
        return `<div class="fila-lista puesto ${yo ? 'yo' : ''}">`
          + `<span class="posicion ${i === 0 ? 'oro' : ''}">${i + 1}</span>${avatar(u.name)}`
          + `<span class="textos"><span class="titulo">${esc(u.name)}</span><span class="sub">${esc(u.city)}${yo ? ' · estás viendo sus datos' : ''}</span></span>`
          + `<span class="dias-racha">${icono('racha', 18)}${plural(u.current_streak, 'día')}</span></div>`;
      }).join('')}</div>`
      : vacio('No hay usuarios en esta ciudad.')));
  selCiudad.addEventListener('change', cargarTop);
  cargarTop();

  // MongoDB R8: ciudades con más actividad el mes pasado
  llenar('ciudades',
    () => consulta('top_cities_activity_last_month'),
    filas => {
      if (!filas.length) return vacio('No hubo actividad el mes pasado.');
      const maximo = Math.max(...filas.map(f => f.actividad));
      return `<div class="barras">${filas.map(f => `<div class="barra-fila"><div class="arriba">${icono('ubicacion', 16)}`
        + `<span class="titulo">${esc(f.ciudad)}</span><span class="sub">${num(f.actividad)} actividades</span></div>`
        + `${barra(f.actividad / maximo * 100)}</div>`).join('')}</div>`;
    });

  // Dgraph R6: personas que viven en la misma ciudad
  document.getElementById('ciudad-sub').textContent = `Usuarios que también viven en ${usuario.city}`;
  llenar('misma-ciudad',
    () => consulta('users_city', { username: usuario.name }),
    filas => (filas.length
      ? `<div class="personas-tarjetas">${filas.map(u => `<div class="persona-tarjeta">${persona(u.username, `Vive en ${usuario.city}`)}</div>`).join('')}</div>`
      : vacio('Nadie más vive en tu ciudad.')));
});
