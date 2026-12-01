// Pantalla Retos
iniciar('retos', async (usuario) => {
  const categorias = await catalogo('categories');

  // MongoDB R7: retos de una categoría con mayor tasa de cumplimiento
  const selTasa = llenarSelect('categoria-tasa', categorias.map(c => [c.id, capital(c.name)]));
  const cargarTasa = () => {
    const categoria = categorias.find(c => c.id === selTasa.value)?.name;
    llenar('tasa',
      () => consulta('top_challenges_completion_rate', { category_id: selTasa.value }),
      filas => (filas.length
        ? tabla(['Reto', { texto: 'Inscritos', ancho: 76 }, { texto: 'Cumplidos', ancho: 86 }, { texto: 'Tasa', ancho: 170 }, { texto: '', ancho: 48, derecha: true }],
          filas.map(r => [
            `<span class="con-icono">${tile('retos', categoria, 32)}${esc(r.titulo)}</span>`,
            r.inscritos,
            r.cumplidos,
            `<span class="tasa">${barra(r.tasa_cumplimiento)}<strong>${num(r.tasa_cumplimiento)}%</strong></span>`,
            `<a class="enlace" href="${esc(enlace('reto.html', { reto: r.titulo }))}">Ver${icono('flecha', 14)}</a>`,
          ]))
        : vacio('No hay retos con inscritos en esta categoría.')));
  };
  selTasa.addEventListener('change', cargarTasa);
  cargarTasa();

  // Cassandra R1: retos cumplidos en un año
  const anio = new Date().getFullYear();
  const selAnio = llenarSelect('anio', [anio, anio - 1, anio - 2].map(a => [String(a), String(a)]));
  const cargarCumplidos = () => llenar('cumplidos',
    () => consulta('get_retos_cumplidos', { username: usuario.name, anio: Number(selAnio.value) }),
    filas => {
      document.getElementById('cumplidos-sub').textContent = `${plural(filas.length, 'reto')} cumplido${filas.length === 1 ? '' : 's'} en ${selAnio.value}`;
      return filas.length
        ? lista(filas.map(r => fila({
          href: enlace('reto.html', { reto: r.nombre_reto }),
          lead: tile('retos', 'logro'),
          titulo: r.nombre_reto,
          sub: `${fecha(r.fecha_inicio)} – ${fecha(r.fecha_fin)} · ${capital(r.nombre_habito)}`,
          derecha: chip(`${r.duracion_dias} días`),
        })))
        : vacio('No cumpliste retos en este año.');
    });
  selAnio.addEventListener('change', cargarCumplidos);
  cargarCumplidos();

  // Dgraph R5: retos de la categoría del último hábito
  llenar('relacionados',
    () => consulta('challenge_habit_category', { username: usuario.name }),
    filas => (filas.length
      ? `<div class="mini-retos">${filas.map(r => miniReto(r.titulo, r.descripcion, r.objetivo)).join('')}</div>`
      : vacio('No hay retos relacionados con tu último hábito.')));

  // Dgraph R7: retos de una categoría con inscritos de la ciudad del usuario
  document.getElementById('ciudad-sub').textContent = `Retos de la categoría con inscritos de ${usuario.city}`;
  const selCiudad = llenarSelect('categoria-ciudad', categorias.map(c => [c.name, capital(c.name)]));
  const cargarCiudad = () => llenar('retos-ciudad',
    () => consulta('challenge_city_recom', { username: usuario.name, category_name: selCiudad.value }),
    filas => (filas.length
      ? lista(filas.map(r => fila({
        href: enlace('reto.html', { reto: r.titulo }),
        lead: tile('retos', selCiudad.value),
        titulo: r.titulo,
        sub: r.descripcion,
        derecha: chip(`${r.duracion} días`),
      })))
      : vacio('Nadie de tu ciudad está en retos de esta categoría.')));
  selCiudad.addEventListener('change', cargarCiudad);
  cargarCiudad();
});
