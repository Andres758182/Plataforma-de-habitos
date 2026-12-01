// Pantalla Inicio
iniciar('inicio', async (usuario) => {
  document.getElementById('saludo').textContent = `Hola, ${capital(usuario.name)}`;

  // Hábitos del usuario (MongoDB): dan la meta y la categoría de cada entrada
  const habitos = await catalogo('habits', { user_id: usuario.id }).catch(() => []);
  const habito = Object.fromEntries(habitos.map(h => [h.title, h]));

  // Cassandra R6: entradas de una fecha
  const inputFecha = document.getElementById('fecha');
  inputFecha.value = hoyISO();
  const cargarEntradas = () => {
    if (!inputFecha.value) return;
    document.getElementById('subtitulo').textContent = `${fechaLarga(inputFecha.value)} · Así van tus hábitos y retos`;
    llenar('entradas-dia',
      () => consulta('get_entradas_por_fecha', { username: usuario.name, fecha: inputFecha.value }),
      filas => (filas.length
        ? tabla([{ texto: 'Hora', ancho: 64 }, 'Hábito', { texto: 'Cantidad / meta', ancho: 150 }, { texto: 'Estado', ancho: 110 }],
          filas.map(e => {
            const h = habito[e.nombre_habito] || {};
            return [
              `<span class="tenue">${esc(e.hora.slice(0, 5))}</span>`,
              `${punto(h.category)}${esc(capital(e.nombre_habito))}`,
              cantidad(e.cantidad_actualizada, h.goal),
              pastillaEstado(e.estado),
            ];
          }))
        : vacio('No registraste entradas en esta fecha. Prueba con otra.')));
  };
  inputFecha.addEventListener('change', cargarEntradas);
  cargarEntradas();

  // MongoDB R6: hábitos con menos entradas en el último mes
  llenar('menor-actividad',
    () => consulta('lowest_activity_habits', { user_id: usuario.id }),
    filas => {
      if (!filas.length) return vacio('No hay entradas en el último mes.');
      const maximo = Math.max(...filas.map(f => f.entradas));
      return lista(filas.map(f => {
        const categoria = habito[f.habito]?.category;
        return fila({
          lead: tileHabito(f.habito, categoria),
          titulo: capital(f.habito),
          sub: capital(categoria || ''),
          extra: `<div class="barra-fija">${barra(f.entradas / maximo * 100, categoria)}</div>`,
          derecha: `<span class="ancho-fijo">${plural(f.entradas, 'entrada')}</span>`,
        });
      }));
    });

  // Cassandra R4: logros del último mes
  llenar('logros',
    () => consulta('get_logros_ultimo_mes', { username: usuario.name }),
    filas => {
      if (filas.length) document.getElementById('logros-sub').textContent = `${plural(filas.length, 'logro')} en los últimos 30 días`;
      if (!filas.length) return vacio('No ganaste logros en el último mes.');
      return lista(filas.slice(0, 4).map(l => fila({
        lead: tile('logro', 'logro'),
        titulo: l.titulo,
        sub: l.descripcion,
        derecha: esc(fecha(l.fecha_hora)),
      })));
    });

  // Cassandra R3: últimos retos a los que se inscribió
  llenar('inscripciones',
    () => consulta('get_ultimas_inscripciones', { username: usuario.name }),
    filas => (filas.length
      ? lista(filas.map(r => fila({
        href: enlace('reto.html', { reto: r.nombre_reto }),
        lead: tile('retos', r.categoria),
        titulo: r.nombre_reto,
        sub: `${capital(r.categoria)} · ${r.duracion_dias} días`,
        derecha: esc(fecha(r.fecha_inscripcion)),
      })))
      : vacio('Todavía no te inscribes a ningún reto.')));
});
