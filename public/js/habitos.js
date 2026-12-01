// Pantalla Hábitos
iniciar('habitos', async (usuario) => {
  // Hábitos del usuario (MongoDB)
  const habitos = await catalogo('habits', { user_id: usuario.id });
  document.getElementById('total-habitos').textContent = `${plural(habitos.length, 'hábito')} · elige uno para ver su historial`;
  if (!habitos.length) {
    document.getElementById('lista-habitos').innerHTML = vacio('Este usuario no tiene hábitos.');
    return;
  }

  let elegido = parametro('habito');
  if (!habitos.some(h => h.title === elegido)) elegido = habitos[0].title;

  const listaHabitos = document.getElementById('lista-habitos');
  const pintarLista = () => {
    listaHabitos.innerHTML = habitos.map(h => {
      const activo = h.title === elegido;
      return `<button type="button" class="habito ${activo ? 'activo' : ''}" data-titulo="${esc(h.title)}">${tileHabito(h.title, h.category)}`
        + `<span class="textos"><span class="titulo">${esc(capital(h.title))}</span><span class="sub">${esc(h.description)} · meta ${num(h.goal)}</span>`
        + `${h.status === 'cumplido' ? '<span class="sub verde">Cumplido</span>' : ''}</span>`
        + `${activo ? '<span class="viendo">Viendo</span>' : ''}</button>`;
    }).join('');
  };

  const cargarHistorial = () => {
    const h = habitos.find(x => x.title === elegido);
    document.getElementById('entradas-sub').textContent = `${capital(h.title)} · cada entrada suma a la cantidad del día`;
    document.getElementById('rachas-sub').textContent = `${capital(h.title)} · días seguidos cumpliendo la meta`;
    // Cassandra R2
    llenar('entradas-mes',
      () => consulta('get_entradas_habito_ultimo_mes', { username: usuario.name, nombre_habito: h.title }),
      entradas => pintarEntradas(entradas, h));
    // Cassandra R5
    llenar('rachas',
      () => consulta('get_rachas_pasadas', { username: usuario.name, nombre_habito: h.title }),
      pintarRachas);
  };

  listaHabitos.addEventListener('click', e => {
    const boton = e.target.closest('.habito');
    if (!boton) return;
    elegido = boton.dataset.titulo;
    const params = new URLSearchParams(location.search);
    params.set('habito', elegido);
    history.replaceState(null, '', `?${params}`);
    pintarLista();
    cargarHistorial();
  });

  pintarLista();
  cargarHistorial();
});

function pintarEntradas(entradas, h) {
  if (!entradas.length) return vacio('No hay entradas de este hábito en el último mes.');

  // La cantidad de cada día es la acumulada más alta de ese día
  const dias = {};
  for (const e of entradas) {
    const dia = e.fecha_hora.slice(0, 10);
    const d = dias[dia] || { total: 0, cumplida: false };
    d.total = Math.max(d.total, e.cantidad_actualizada);
    d.cumplida = d.cumplida || e.estado === 'cumplida';
    dias[dia] = d;
  }
  const valores = Object.values(dias);
  const cumplidos = valores.filter(d => d.cumplida).length;
  const promedio = valores.reduce((suma, d) => suma + d.total, 0) / valores.length;

  const resumen = `<div class="resumen">`
    + `<span class="pastilla verde">${icono('meta', 14)}Meta: ${num(h.goal)} al día</span>`
    + `<span class="pastilla verde">${icono('check', 14)}${cumplidos} de ${valores.length} días cumplidos</span>`
    + `<span class="pastilla ${h.category}">${icono(ICONO_HABITO[h.title] || 'habitos', 14)}Promedio: ${num(promedio)} al día</span></div>`;

  const ultimos30 = Array.from({ length: 30 }, (_, i) => sumarDias(hoyISO(), i - 29));
  const grafica = graficaBarras(ultimos30.map(d => ({ fecha: d, valor: dias[d]?.total ?? null, cumplida: dias[d]?.cumplida })), h.goal);

  const filas = entradas.slice(0, 5).map(e => [esc(fecha(e.fecha_hora, true)), cantidad(e.cantidad_actualizada, h.goal), pastillaEstado(e.estado)]);
  return resumen + grafica + tabla(['Fecha y hora', { texto: 'Cantidad / meta', ancho: 160 }, { texto: 'Estado', ancho: 110 }], filas);
}

// Barras de la cantidad registrada por día, con una línea en la meta
function graficaBarras(dias, meta) {
  const W = 720, H = 150, gx = 44, arriba = 8, alto = 106, base = arriba + alto;
  const escala = Math.max(meta, ...dias.map(d => d.valor || 0)) * 1.15;
  const y = v => arriba + alto * (1 - v / escala);
  const espacio = (W - gx) / dias.length;
  const ancho = Math.min(12, espacio * 0.6);
  let svg = `<line x1="${gx}" x2="${W}" y1="${base}" y2="${base}" class="guia"/>`;
  dias.forEach((d, i) => {
    const x = gx + espacio * i + (espacio - ancho) / 2;
    if (d.valor == null) {
      svg += `<rect x="${x}" y="${base - 3}" width="${ancho}" height="3" rx="1.5" class="sin-dato"/>`;
    } else {
      const h = Math.max(3, base - y(d.valor));
      svg += `<rect x="${x}" y="${base - h}" width="${ancho}" height="${h}" rx="3" class="${d.cumplida ? 'cumplida' : 'pendiente'}"><title>${fecha(d.fecha)}: ${num(d.valor)}</title></rect>`;
    }
    const ultimo = i === dias.length - 1;
    if ((i % 7 === 0 && i < dias.length - 4) || ultimo) svg += `<text x="${x + ancho / 2}" y="${H - 4}" text-anchor="${ultimo ? 'end' : 'middle'}">${fecha(d.fecha)}</text>`;
  });
  svg += `<line x1="${gx}" x2="${W}" y1="${y(meta)}" y2="${y(meta)}" class="meta"/>`;
  svg += `<text x="0" y="${y(meta) + 4}" class="texto-meta">${num(meta)}</text><text x="0" y="${base + 4}">0</text>`;
  return `<svg class="grafica" viewBox="0 0 ${W} ${H}" role="img" aria-label="Cantidad registrada por día">${svg}</svg>`;
}

function pintarRachas(rachas) {
  if (!rachas.length) return vacio('Todavía no hay rachas de este hábito.');
  const maximo = Math.max(...rachas.map(r => r.duracion_dias));
  const ayer = sumarDias(hoyISO(), -1);
  return lista(rachas.map(r => fila({
    lead: tile('racha', 'racha'),
    titulo: `${fecha(r.fecha_inicio)} – ${fecha(r.fecha_fin)}`,
    sub: r.fecha_fin >= ayer ? 'Sigue activa' : `Se cortó el ${fecha(sumarDias(r.fecha_fin, 1))}`,
    extra: `<div class="barra-fija ancha">${barra(r.duracion_dias / maximo * 100, 'racha')}</div>`,
    derecha: `<strong>${plural(r.duracion_dias, 'día')}</strong>`,
  })));
}
