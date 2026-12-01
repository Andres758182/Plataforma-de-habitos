// Pantalla Estadísticas
const NOMBRES_DATO = {
  habitos_empezados: 'Hábitos empezados',
  habitos_cumplidos: 'Hábitos cumplidos',
  retos_empezados: 'Retos empezados',
  retos_cumplidos: 'Retos cumplidos',
  actividades_realizadas: 'Actividades',
};

iniciar('estadisticas', async (usuario) => {
  const categorias = await catalogo('categories');
  const opcionesCategoria = categorias.map(c => [c.id, capital(c.name)]);

  // MongoDB R1: resumen del mes elegido
  const mes = document.getElementById('mes');
  mes.value = hoyISO().slice(0, 7);
  const cargarResumen = () => {
    if (!mes.value) return;
    const [anio, numMes] = mes.value.split('-').map(Number);
    llenar('resumen',
      () => consulta('monthly_user_stats', { user_id: usuario.id, year: anio, month: numMes }),
      r => (r && r.periodo
        ? `<div class="datos">${dato(plural(r.racha_actual, 'día'), 'Racha actual', 'racha')}`
          + `${dato(r.habitos_empezados, 'Hábitos empezados')}${dato(r.habitos_cumplidos, 'Hábitos cumplidos')}`
          + `${dato(r.retos_empezados, 'Retos empezados')}${dato(r.retos_cumplidos, 'Retos cumplidos')}`
          + `${dato(num(r.actividades_realizadas), 'Actividades')}</div>`
        : vacio('No hay datos de este mes.')));
  };
  mes.addEventListener('change', cargarResumen);
  cargarResumen();

  // MongoDB R5: este mes contra el mes pasado en una categoría
  const selComparativa = llenarSelect('categoria-comparativa', opcionesCategoria);
  const cargarComparativa = () => llenar('comparativa',
    () => consulta('monthly_comparison_by_category', { user_id: usuario.id, category_id: selComparativa.value }),
    filas => (filas.length
      ? tabla(['Dato', { texto: 'Este mes', ancho: 66 }, { texto: 'Mes pasado', ancho: 92 }, { texto: 'Diferencia', ancho: 84 }],
        filas.map(f => [
          esc(NOMBRES_DATO[f.dato] || f.dato),
          `<strong>${num(f.mes_actual)}</strong>`,
          `<span class="tenue">${num(f.mes_pasado)}</span>`,
          diferencia(f.diferencia),
        ]))
      : vacio('No hay datos para comparar.')));
  selComparativa.addEventListener('change', cargarComparativa);
  cargarComparativa();

  // MongoDB R3: categorías con más hábitos del usuario
  llenar('categorias',
    () => consulta('top_categories_by_user_habits', { user_id: usuario.id }),
    filas => {
      if (!filas.length) return vacio('Este usuario no tiene hábitos.');
      const maximo = Math.max(...filas.map(f => f.total_habitos));
      return `<div class="barras">${filas.map(f => `<div class="barra-fila"><div class="arriba">${punto(f.name)}`
        + `<span class="titulo">${esc(capital(f.name))}</span><span class="sub">${plural(f.total_habitos, 'hábito')}</span></div>`
        + `${barra(f.total_habitos / maximo * 100, f.name)}</div>`).join('')}</div>`;
    });

  // MongoDB R2: hábitos más populares del mes pasado en una categoría
  const selPopulares = llenarSelect('categoria-populares', opcionesCategoria);
  const cargarPopulares = () => {
    const categoria = categorias.find(c => c.id === selPopulares.value)?.name;
    llenar('populares',
      () => consulta('top_habits_last_month_by_category', { category_id: selPopulares.value }),
      filas => (filas.length
        ? lista(filas.map((h, i) => fila({
          lead: tileHabito(h.habito, categoria),
          titulo: `${i + 1}. ${capital(h.habito)}`,
          sub: `${num(h.interacciones)} interacciones`,
        })))
        : vacio('No hubo actividad en esta categoría el mes pasado.')));
  };
  selPopulares.addEventListener('change', cargarPopulares);
  cargarPopulares();
});

function diferencia(valor) {
  if (valor > 0) return `<span class="pastilla verde">${icono('tendencia', 14)}+${num(valor)}</span>`;
  if (valor < 0) return `<span class="pastilla ejercicio">${num(valor)}</span>`;
  return '<span class="pastilla neutral">Igual</span>';
}
