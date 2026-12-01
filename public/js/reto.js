// Pantalla Detalle de reto (reto.html?reto=Nombre del reto)
iniciar('retos', async (usuario) => {
  document.getElementById('volver').href = enlace('retos.html');
  const titulo = parametro('reto');
  if (!titulo) {
    document.getElementById('titulo-reto').textContent = 'Elige un reto';
    document.getElementById('descripcion-reto').textContent = 'Abre un reto desde la pantalla Retos o Inicio.';
    return;
  }
  document.title = `${titulo} · tiny wins daily`;
  document.getElementById('titulo-reto').textContent = titulo;

  // Datos del reto (MongoDB)
  let info = null;
  try {
    info = await catalogo('challenges', { title: titulo });
    document.getElementById('descripcion-reto').textContent = `${info.description} · ${capital(info.category)}`;
  } catch (error) {
    document.getElementById('descripcion-reto').textContent = 'No se encontró este reto.';
  }

  // Cassandra R7: progreso diario en el reto
  llenar('progreso',
    () => consulta('get_progreso_reto', { username: usuario.name, nombre_reto: titulo }),
    filas => pintarProgreso(filas, info));

  // Cassandra R8: primeros en cumplir el reto
  llenar('ranking',
    () => consulta('get_ranking_reto', { nombre_reto: titulo }),
    filas => {
      const nota = document.getElementById('ranking-nota');
      nota.textContent = filas.length && filas.length < 5 ? `Solo ${plural(filas.length, 'persona')} lo han cumplido hasta ahora` : '';
      if (!filas.length) return vacio('Nadie ha cumplido este reto todavía.');
      return lista(filas.map(f => `<div class="fila-lista">`
        + `<span class="posicion ${f.posicion === 1 ? 'oro' : ''}">${f.posicion}</span>${avatar(f.username)}`
        + `<span class="textos"><span class="titulo">${esc(f.username)}</span><span class="sub">Terminó el ${esc(fecha(f.fecha_hora_culminacion))}</span></span>`
        + `<span class="derecha">${esc(String(f.fecha_hora_culminacion).slice(11, 16))}</span></div>`));
    });
});

function pintarProgreso(filas, info) {
  if (!filas.length) return vacio('No estás inscrito en este reto, así que todavía no hay avance.');
  const ultimo = filas[filas.length - 1];
  const dias = info?.days || filas.length;
  const total = filas.reduce((suma, f) => suma + f.cantidad_diaria, 0);
  const quedan = Math.max(0, dias - filas.length);

  const datos = `<div class="datos">${dato(`${num(ultimo.porcentaje_cumplimiento)}%`, 'Avance')}`
    + `${dato(`Día ${filas.length} de ${dias}`, 'Duración')}${dato(capital(ultimo.estado_reto), 'Estado')}</div>`;
  const avance = `<div class="avance-total"><div class="avance-textos"><strong>${num(total)} registrados en total</strong>`
    + `<span class="sub">${ultimo.estado_reto === 'en curso' ? `Quedan ${plural(quedan, 'día')}` : capital(ultimo.estado_reto)}</span></div>`
    + `${barra(ultimo.porcentaje_cumplimiento)}</div>`;
  const leyenda = `<div class="leyenda"><span><span class="punto verde"></span>Tu avance acumulado</span>`
    + `<span><span class="guion"></span>Ritmo para cumplir a tiempo</span></div>`;
  const ultimas = filas.slice(-3).reverse().map(f => [
    esc(fecha(f.fecha)), num(f.cantidad_diaria), `${num(f.porcentaje_cumplimiento)}%`, pastillaEstado(f.estado_reto),
  ]);
  return datos + avance
    + `<div>${graficaLinea(filas.map(f => f.porcentaje_cumplimiento), dias, filas[0].fecha)}${leyenda}</div>`
    + tabla(['Fecha', { texto: 'Cantidad del día', ancho: 140 }, { texto: 'Avance acumulado', ancho: 140 }, { texto: 'Estado', ancho: 110 }], ultimas);
}

// Línea del avance acumulado (%) contra el ritmo necesario para llegar al 100% a tiempo
function graficaLinea(valores, dias, inicio) {
  const W = 680, H = 172, gx = 44, margenDerecho = 64, arriba = 10, alto = 124, base = arriba + alto;
  const ancho = W - gx - margenDerecho;
  const x = i => gx + (dias > 1 ? i / (dias - 1) : 0) * ancho;
  const y = p => arriba + alto * (1 - p / 100);
  const n = valores.length;
  const puntos = valores.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`);
  let svg = '';
  for (const p of [0, 50]) svg += `<line x1="${gx}" x2="${gx + ancho}" y1="${y(p)}" y2="${y(p)}" class="guia"/><text x="0" y="${y(p) + 4}">${p}%</text>`;
  svg += `<line x1="${gx}" x2="${gx + ancho}" y1="${y(100)}" y2="${y(100)}" class="meta"/><text x="0" y="${y(100) + 4}" class="texto-meta">100%</text>`;
  svg += `<line x1="${x(0)}" y1="${y(100 / dias)}" x2="${x(dias - 1)}" y2="${y(100)}" class="ritmo"/>`;
  svg += `<path d="M${x(0)},${base} L${puntos.join(' L')} L${x(n - 1)},${base} Z" class="area"/>`;
  svg += `<polyline points="${puntos.join(' ')}" class="linea"/>`;
  svg += `<circle cx="${x(n - 1)}" cy="${y(valores[n - 1])}" r="6" class="hoy"/>`;
  svg += `<text x="${x(n - 1) + 12}" y="${y(valores[n - 1]) + 16}" class="texto-meta">${num(valores[n - 1])}%</text>`;
  for (const i of [0, 7, 14, dias - 1]) {
    if (i >= dias) continue;
    const ancla = i === 0 ? 'start' : i === dias - 1 ? 'end' : 'middle';
    svg += `<text x="${x(i)}" y="${H - 4}" text-anchor="${ancla}">${fecha(sumarDias(inicio, i))}</text>`;
  }
  return `<svg class="grafica" viewBox="0 0 ${W} ${H}" role="img" aria-label="Avance acumulado por día">${svg}</svg>`;
}
