// Pantalla Amigos
iniciar('amigos', async (usuario) => {
  // Dgraph R1: retos de los amigos en la categoría principal del usuario
  llenar('retos-amigos',
    () => consulta('challenge_friends_recom', { username: usuario.name }),
    filas => (filas.length
      ? `<div class="mini-retos">${filas.map(r => miniReto(r.titulo, r.descripcion, r.duracion)).join('')}</div>`
      : vacio('Tus amigos no están en retos de tu categoría principal.')));

  // Dgraph R2: amigos que tienen un hábito
  const habitos = await catalogo('habits');
  const selHabito = llenarSelect('habito', habitos.map(h => [h, capital(h)]), 'agua');
  const cargarHabito = () => llenar('amigos-habito',
    () => consulta('habits_friends', { username: usuario.name, habit_name: selHabito.value }),
    filas => (filas.length
      ? lista(filas.map(f => persona(f.username, `Tiene el hábito ${f.habito}`)))
      : vacio('Ninguno de tus amigos tiene este hábito.')));
  selHabito.addEventListener('change', cargarHabito);
  cargarHabito();

  // Dgraph R3: logros en los hábitos de los amigos (solo los hábitos que tienen logros)
  llenar('logros-amigos',
    () => consulta('achivement_friends', { username: usuario.name }),
    filas => {
      const logros = filas.flatMap(f => f.logros.map(l => ({ amigo: f.amigo, habito: f.habito, titulo: l.titulo })));
      return logros.length
        ? lista(logros.slice(0, 5).map(l => persona(l.amigo, `${l.titulo} en ${l.habito}`, tile('logro', 'logro', 28))))
        : vacio('Tus amigos todavía no tienen logros.');
    });

  // Dgraph R4: usuarios con más hábitos en la categoría principal del usuario
  llenar('afines',
    () => consulta('users_recom_category', { username: usuario.name }),
    filas => (filas.length
      ? lista(filas.slice(0, 5).map(f => persona(f.username, `${plural(f.coincidencias, 'hábito')} en tu categoría principal`)))
      : vacio('No hay personas afines por ahora.')));

  // Dgraph R8: amigos de amigos con retos en común
  llenar('amigos-de-amigos',
    () => consulta('friends_challenge', { username: usuario.name }),
    filas => (filas.length
      ? lista(filas.slice(0, 5).map(f => persona(f.username, f.retos_en_comun.join(', '), esc(`${f.retos_en_comun.length} en común`))))
      : vacio('No hay amigos de amigos en tus retos.')));
});
