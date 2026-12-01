// Piezas que comparten todas las pantallas: barra lateral, "Ver como", formato y tarjetas

// ---------- Iconos (Lucide) ----------
const ICONOS = {
  inicio: '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  habitos: '<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8"/><path d="M13 12h8"/><path d="M13 18h8"/>',
  retos: '<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>',
  estadisticas: '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
  amigos: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  rankings: '<path d="M11.562 3.266a.5.5 0 0 1 .876 0L15.39 8.87a1 1 0 0 0 1.516.294L21.183 5.5a.5.5 0 0 1 .798.519l-2.834 10.246a1 1 0 0 1-.956.734H5.81a1 1 0 0 1-.957-.734L2.02 6.02a.5.5 0 0 1 .798-.519l4.276 3.664a1 1 0 0 0 1.516-.294z"/><path d="M5 21h14"/>',
  racha: '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>',
  logro: '<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>',
  'chevron-abajo': '<path d="m6 9 6 6 6-6"/>',
  'chevron-izquierda': '<path d="m15 18-6-6 6-6"/>',
  flecha: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  check: '<path d="M20 6 9 17l-5-5"/>',
  reloj: '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
  calendario: '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
  ubicacion: '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
  meta: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  agua: '<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>',
  dormir: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
  higiene: '<path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>',
  correr: '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
  pasos: '<path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 8.68V16a2 2 0 1 1-4 0Z"/><path d="M20 20v-2.38c0-2.12 1.03-3.12 1-5.62-.03-2.72-1.49-6-4.5-6C14.63 6 14 7.8 14 9.5c0 3.11 2 5.66 2 8.68V20a2 2 0 1 0 4 0Z"/><path d="M16 17h4"/><path d="M4 13h4"/>',
  fruta: '<path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06Z"/><path d="M10 2c1 .5 2 2 2 5"/>',
  corazon: '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
  cerrar: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  tendencia: '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
};

function icono(nombre, tam = 18) {
  return `<svg class="icono" width="${tam}" height="${tam}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONOS[nombre] || ''}</svg>`;
}

// Icono de cada hábito; si no está, se usa el de su categoría
const ICONO_HABITO = { agua: 'agua', dormir: 'dormir', fruta: 'fruta', correr: 'correr', gimnasio: 'correr', pasos: 'pasos', 'lavar dientes': 'higiene', 'bañarse': 'higiene', 'hacer la cama': 'higiene' };
const ICONO_CATEGORIA = { ejercicio: 'correr', bienestar: 'corazon', higiene: 'higiene' };

// ---------- Formato ----------
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];

function esc(texto) {
  return String(texto ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function capital(texto) {
  texto = String(texto ?? '');
  return texto.charAt(0).toUpperCase() + texto.slice(1);
}

function num(n) {
  return Number(n).toLocaleString('es-MX', { maximumFractionDigits: 1 });
}

function plural(n, palabra) {
  return `${n} ${palabra}${n === 1 ? '' : 's'}`;
}

// "2026-11-29 21:13:00" -> "29 nov" (o "29 nov · 21:13" con hora)
function fecha(texto, conHora = false) {
  const [dia, hora] = String(texto).split(/[ T]/);
  const [, mes, d] = dia.split('-').map(Number);
  const corta = `${d} ${MESES[mes - 1]}`;
  return conHora && hora ? `${corta} · ${hora.slice(0, 5)}` : corta;
}

function isoLocal(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function hoyISO() {
  return isoLocal(new Date());
}

function sumarDias(iso, dias) {
  const d = new Date(`${iso}T12:00:00`);
  d.setDate(d.getDate() + dias);
  return isoLocal(d);
}

// "2026-11-29" -> "Domingo 29 de noviembre de 2026"
function fechaLarga(iso) {
  const texto = new Date(`${iso}T12:00:00`).toLocaleDateString('es-MX', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  return capital(texto.replace(',', ''));
}

// ---------- Piezas de las tarjetas ----------
function tile(nombreIcono, clase, tam = 36) {
  return `<span class="tile ${clase || 'verde'}" style="width:${tam}px;height:${tam}px">${icono(nombreIcono, Math.round(tam * 0.56))}</span>`;
}

function tileHabito(titulo, categoria) {
  return tile(ICONO_HABITO[titulo] || ICONO_CATEGORIA[categoria] || 'habitos', categoria);
}

function punto(categoria) {
  return `<span class="punto ${categoria || ''}"></span>`;
}

// El color sale del lugar del usuario en el catálogo, así cada persona tiene el mismo color en todas las pantallas
function avatar(nombre) {
  let color = app.usuarios.findIndex(u => u.name === nombre);
  if (color < 0) {
    color = 0;
    for (const letra of String(nombre)) color += letra.charCodeAt(0);
  }
  return `<span class="avatar c${color % 5}">${esc(String(nombre).charAt(0).toUpperCase())}</span>`;
}

function barra(porcentaje, clase = '') {
  const ancho = Math.max(3, Math.min(100, porcentaje));
  return `<div class="barra"><span class="${clase}" style="width:${ancho}%"></span></div>`;
}

function chip(texto, nombreIcono = 'calendario') {
  return `<span class="chip">${icono(nombreIcono, 14)}${esc(texto)}</span>`;
}

function pastillaEstado(estado) {
  const e = String(estado).toLowerCase();
  const [clase, nombreIcono] = e.startsWith('cumplid') ? ['exito', 'check']
    : e === 'pendiente' ? ['pendiente', 'reloj']
    : e === 'no cumplido' ? ['neutral', 'cerrar']
    : ['info', 'meta'];
  return `<span class="estado ${clase}">${icono(nombreIcono, 14)}${esc(capital(estado))}</span>`;
}

function cantidad(valor, meta) {
  return `<strong>${num(valor)}</strong>${meta != null ? ` <span class="tenue">/ ${num(meta)}</span>` : ''}`;
}

function dato(valor, etiqueta, clase = '') {
  return `<div class="dato ${clase}"><strong>${esc(valor)}</strong><span>${esc(etiqueta)}</span></div>`;
}

function vacio(texto) {
  return `<p class="vacio">${esc(texto)}</p>`;
}

// Fila de lista: icono, título, subtítulo, algo en medio (extra) y algo a la derecha
function fila({ titulo, sub = '', lead = '', extra = '', derecha = '', href = '', clase = '' }) {
  const etiqueta = href ? 'a' : 'div';
  return `<${etiqueta} class="fila-lista ${clase}"${href ? ` href="${esc(href)}"` : ''}>${lead}`
    + `<span class="textos"><span class="titulo">${esc(titulo)}</span>${sub ? `<span class="sub">${esc(sub)}</span>` : ''}</span>`
    + `${extra}${derecha ? `<span class="derecha">${derecha}</span>` : ''}</${etiqueta}>`;
}

function persona(nombre, detalle, derecha = '') {
  return `<div class="fila-lista persona">${avatar(nombre)}<span class="textos"><span class="titulo">${esc(nombre)}</span>`
    + `<span class="sub recorte">${esc(detalle)}</span></span>${derecha ? `<span class="derecha">${derecha}</span>` : ''}</div>`;
}

function lista(items) {
  return `<div class="lista">${items.join('')}</div>`;
}

function miniReto(titulo, descripcion, dias) {
  return `<a class="mini-reto" href="${esc(enlace('reto.html', { reto: titulo }))}">${tile('retos', 'verde')}`
    + `<span class="textos"><span class="titulo">${esc(titulo)}</span><span class="sub">${esc(descripcion)}</span></span>`
    + `<span class="pie">${chip(`${dias} días`)}<span class="enlace">Ver reto${icono('flecha', 14)}</span></span></a>`;
}

// columnas: textos o { texto, ancho, derecha }; filas: arreglos de HTML
function tabla(columnas, filas) {
  const cols = columnas.map(c => (typeof c === 'string' ? { texto: c } : c));
  const th = cols.map(c => `<th${c.ancho ? ` style="width:${c.ancho}px"` : ''}${c.derecha ? ' class="a-la-derecha"' : ''}>${esc(c.texto)}</th>`).join('');
  const tr = filas.map(f => `<tr>${f.map((celda, i) => `<td${cols[i].derecha ? ' class="a-la-derecha"' : ''}>${celda}</td>`).join('')}</tr>`).join('');
  return `<table class="tabla"><thead><tr>${th}</tr></thead><tbody>${tr}</tbody></table>`;
}

// Llena una tarjeta con lo que regresa la API (o un mensaje si falla)
async function llenar(id, cargar, pintar) {
  const el = document.getElementById(id);
  if (!el) return;
  el.innerHTML = '<p class="cargando">Cargando…</p>';
  try {
    el.innerHTML = pintar(await cargar());
  } catch (error) {
    console.error(error);
    el.innerHTML = vacio('No se pudo cargar esta consulta. Revisa que la API esté corriendo.');
  }
}

function llenarSelect(id, opciones, valor) {
  const select = document.getElementById(id);
  select.innerHTML = opciones.map(([v, texto]) => `<option value="${esc(v)}">${esc(texto)}</option>`).join('');
  if (valor != null && opciones.some(([v]) => v === valor)) select.value = valor;
  return select;
}

// ---------- Usuario de "Ver como" ----------
const app = { usuarios: [], usuario: null };

function parametro(nombre) {
  return new URLSearchParams(location.search).get(nombre);
}

function idGuardado() {
  const enUrl = parametro('u');
  if (enUrl) return enUrl;
  try { return localStorage.getItem('twd-usuario') || 'u1'; } catch { return 'u1'; }
}

function guardarId(id) {
  try { localStorage.setItem('twd-usuario', id); } catch { /* sin almacenamiento, se usa la URL */ }
}

// Liga a otra pantalla conservando el usuario elegido
function enlace(pagina, extra = {}) {
  const params = new URLSearchParams({ u: app.usuario ? app.usuario.id : '', ...extra });
  return `${pagina}?${params}`;
}

// ---------- Barra lateral ----------
const SECCIONES = [
  { id: 'inicio', texto: 'Inicio', pagina: 'index.html' },
  { id: 'habitos', texto: 'Hábitos', pagina: 'habitos.html' },
  { id: 'retos', texto: 'Retos', pagina: 'retos.html' },
  { id: 'estadisticas', texto: 'Estadísticas', pagina: 'estadisticas.html' },
  { id: 'amigos', texto: 'Amigos', pagina: 'amigos.html' },
  { id: 'rankings', texto: 'Rankings', pagina: 'rankings.html' },
];

function pintarBarra(seccion) {
  const u = app.usuario;
  document.getElementById('barra-lateral').innerHTML = `
    <div class="logo"><span class="marca">${icono('check', 18)}</span>tiny wins daily</div>
    <nav class="nav">${SECCIONES.map(s => `<a href="${esc(enlace(s.pagina))}" class="${s.id === seccion ? 'activo' : ''}">${icono(s.id)}${s.texto}</a>`).join('')}</nav>
    <div class="ver-como">
      <span class="etiqueta-lateral">Ver como</span>
      <button class="selector-usuario" id="abrir-ver-como" type="button" ${u ? '' : 'disabled'}>
        ${u ? avatar(u.name) : '<span class="avatar c0">?</span>'}
        <span class="textos"><span class="titulo">${u ? esc(u.name) : 'Sin conexión'}</span><span class="sub">${u ? esc(u.city || '') : 'API apagada'}</span></span>
        ${icono('chevron-abajo', 16)}
      </button>
      <p class="nota-lateral">Todas las pantallas muestran los datos de este usuario</p>
    </div>`;
  if (u) document.getElementById('abrir-ver-como').addEventListener('click', abrirVerComo);
}

function abrirVerComo() {
  const capa = document.createElement('div');
  capa.className = 'capa';
  capa.innerHTML = `
    <div class="modal" role="dialog" aria-modal="true" aria-labelledby="titulo-ver-como">
      <div class="modal-cabecera">
        <div><h2 id="titulo-ver-como">Ver como</h2><p>Elige de quién ver los datos. La app solo consulta, no modifica nada.</p></div>
        <button class="cerrar" type="button" aria-label="Cerrar">${icono('cerrar', 18)}</button>
      </div>
      <div class="opciones">${app.usuarios.map(u => {
        const activa = u.id === app.usuario.id;
        return `<button type="button" class="opcion ${activa ? 'activa' : ''}" data-id="${esc(u.id)}">${avatar(u.name)}`
          + `<span class="textos"><span class="titulo">${esc(u.name)}</span><span class="sub">${esc(u.city || '')}</span></span>`
          + `${activa ? `<span class="palomita">${icono('check', 14)}</span>` : ''}</button>`;
      }).join('')}</div>
    </div>`;
  const cerrar = () => { capa.remove(); document.removeEventListener('keydown', tecla); };
  const tecla = e => { if (e.key === 'Escape') cerrar(); };
  capa.addEventListener('click', e => {
    if (e.target === capa || e.target.closest('.cerrar')) return cerrar();
    const opcion = e.target.closest('.opcion');
    if (opcion) {
      guardarId(opcion.dataset.id);
      const params = new URLSearchParams(location.search);
      params.set('u', opcion.dataset.id);
      location.search = params.toString();
    }
  });
  document.addEventListener('keydown', tecla);
  document.body.appendChild(capa);
  capa.querySelector('.opcion.activa')?.focus();
}

// ---------- Arranque de cada pantalla ----------
async function iniciar(seccion, cargarPagina) {
  pintarBarra(seccion);
  try {
    app.usuarios = await catalogo('users');
  } catch (error) {
    console.error(error);
    document.querySelector('.contenido').insertAdjacentHTML('afterbegin',
      `<div class="aviso">No se pudo conectar con la API en ${esc(API_URL)}. Prende los contenedores y corre <code>uvicorn app:app</code> desde <code>src</code>.</div>`);
    return;
  }
  const id = idGuardado();
  app.usuario = app.usuarios.find(u => u.id === id) || app.usuarios[0];
  guardarId(app.usuario.id);
  pintarBarra(seccion);
  await cargarPagina(app.usuario);
}
