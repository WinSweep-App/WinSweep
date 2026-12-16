const T = new URLSearchParams(location.search).get('t');
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const tam = b => { let i = 0; while (b >= 1024 && i < 4) { b /= 1024; i++ } return b.toFixed(i ? 1 : 0) + ' ' + ['B','KB','MB','GB','TB'][i] };
const ids = new Map(), cats = new Map();
let vista = 'resumen', turno = 0, dias = 180, dtemp = 1;
try {
  const temaGuardado = localStorage.getItem('winsweep_tema');
  if (temaGuardado === 'light' || temaGuardado === 'dark') document.documentElement.dataset.t = temaGuardado;
} catch {}
const TRAZOS = {resumen: 'M3 4h18v12H3zM8 20h8M12 16v4', limpieza: 'M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z', archivos: 'M6 3h8l4 4v14H6zM14 3v5h4', programas: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z', historial: 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0', escudo: 'M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z', papelera: 'M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14', rayo: 'M13 2L4 14h7l-1 8 9-12h-7z', globo: 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M3 12h18M12 3c5 5 5 13 0 18-5-5-5-13 0-18'};
const icono = n => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${TRAZOS[n]}"/></svg>`;
const PRESETS = [['Básico (recomendado)', 'Temporales e informes de errores', 'escudo', ['temp', 'errores']],
  ['Profundo', 'Añade miniaturas, navegadores y apps', 'rayo', ['temp', 'errores', 'miniaturas', 'navegadores', 'apps']],
  ['Solo análisis', 'Desmarca las categorías para revisar a mano', 'archivos', []]];
const META = {temp: ['papelera', 'Archivos temporales del usuario y de Windows.', 'Seguro'],
  miniaturas: ['archivos', 'Vistas previas del Explorador; se vuelven a generar.', 'Seguro'],
  errores: ['escudo', 'Volcados e informes de fallos antiguos.', 'Seguro'],
  navegadores: ['globo', 'Caché de Chrome, Edge, Brave, Opera y Firefox.', 'Cierra navegador'],
  apps: ['programas', 'Caché de Discord, Spotify y Teams.', 'Cierra la app'],
  shaders: ['rayo', 'Caché gráfica de DirectX, NVIDIA, AMD e Intel; se regenera al usar juegos o apps 3D.', 'Opcional'],
  dev: ['programas', 'Caché de paquetes de pip, uv y npm (no borra proyectos ni entornos).', 'Opcional'],
  wupdate: ['historial', 'Actualizaciones ya descargadas por Windows Update.', 'Requiere Admin'],
  prefetch: ['rayo', 'Datos de arranque de programas.', 'Solo lectura'],
  instaladores: ['archivos', 'Instaladores y comprimidos antiguos de Descargas.', 'Revisar'],
  sin_uso: ['historial', 'Archivos sin señales recientes de uso.', 'Revisar']};
document.addEventListener('visibilitychange', () => { if (!document.hidden) api('/heartbeat').catch(() => {}) });

async function api(ruta, datos = {}) {
  let r, j;
  try {
    r = await fetch(ruta, {method: 'POST', headers: {'X-Token': T}, body: JSON.stringify(datos)});
    j = await r.json();
  } catch (e) {
    aviso('No hay conexión con WinSweep. Cierra esta pestaña y vuelve a abrir la aplicación.');
    throw e;
  }
  if (!r.ok) { aviso(j.error || 'Petición rechazada'); throw new Error(j.error) }
  return j;
}
function aviso(t, ms = 5000) {
  const caja = $('#toast');
  if (!caja || [...caja.children].some(d => d.textContent === t)) return;
  const d = document.createElement('div'); d.textContent = t; caja.append(d);
  if (ms) setTimeout(() => d.remove(), ms);
  return d;
}
function confirmar(html) {
  const m = $('#modal');
  if (m.open) m.close();
  $('#texto').innerHTML = html; m.returnValue = ''; m.showModal();
  return new Promise(ok => m.onclose = () => ok(m.returnValue === 'si'));
}
const latido = new Worker(URL.createObjectURL(new Blob([`
  const enviar = () => fetch('${location.origin}/heartbeat', {method:'POST', headers:{'X-Token':'${T}'}}).catch(()=>{});
  enviar(); setInterval(enviar, 3000);`])));

function pie() {
  const suma = m => [...m.values()].reduce((a, x) => ({n: a.n + x.n, tam: a.tam + x.tam}), {n: 0, tam: 0});
  const r = suma(cats), s = suma(ids);
  $('footer').hidden = !['limpieza', 'archivos'].includes(vista);
  $('#sel').textContent = `Limpieza rápida: ${r.n} archivos (${tam(r.tam)}) | Archivos seleccionados: ${s.n} (${tam(s.tam)})`;
}

const vistas = {
  async resumen(v) {
    const [i, p] = await Promise.all([api('/info'), api('/papelera')]);
    $('#rol').textContent = i.admin ? 'Administrador' : 'Usuario estándar';
    const tarjeta = (t, d) => `<div class="tarjeta">${t}<b>${esc(d)}</b></div>`;
    v.innerHTML = `<h2>${esc(i.equipo)}</h2>${i.admin ? '' : '<p class="badge">Sin permisos de administrador: parte de los temporales del sistema, Prefetch e informes de errores puede fallar.</p>'}
    <div class="rejilla">${tarjeta('Sistema', i.os)}${tarjeta('Procesador', i.cpu)}${tarjeta('Gráfica', i.gpu || 'No detectada')}${tarjeta('RAM en uso', tam(i.ram_usada) + ' de ' + tam(i.ram))}${tarjeta('Encendido', i.horas + ' horas')}${tarjeta('Papelera', tam(p.tam) + ', ' + p.num + ' elementos')}</div>
    <div class="rejilla">${i.discos.map(d => `<div class="tarjeta">Disco ${esc(d.letra)}<b>${tam(d.libre)} libres</b><div class="barra"><i style="width:${100 - 100 * d.libre / d.total}%"></i></div><span class="${d.libre / d.total < .1 ? 'no' : 'ok'}">${d.libre / d.total < .1 ? 'Poco espacio' : 'Espacio suficiente'} (total ${tam(d.total)})</span></div>`).join('')}</div>
    <button id="vaciar" ${!p.num && !p.tam ? 'disabled' : ''}>Vaciar Papelera</button> ${i.admin ? '' : '<button id="elevar" class="primario">Reiniciar como Administrador</button>'}`;
    if (!i.admin) $('#elevar').onclick = async () => { await api('/admin'); latido.terminate(); document.body.textContent = 'WinSweep se está reiniciando como Administrador en una pestaña nueva. Puedes cerrar esta.' };
    $('#vaciar').onclick = async () => {
      if (await confirmar(`<h3>Vaciar la Papelera</h3><p class="no">Se borrarán para siempre ${p.num} elementos (${tam(p.tam)}).</p>`)) { await api('/papelera', {vaciar: true}); aviso('Papelera vaciada'); ir('resumen') }
    };
  },
  async limpieza(v) {
    const mio = turno, {resumen} = await api('/resultados', {resumen: true});
    if (mio !== turno) return;
    resumen.forEach(c => cats.has(c.id) && cats.set(c.id, {tam: c.tam, n: c.cantidad}));
    v.innerHTML = `<h2>Limpieza inteligente</h2><p>Elige un preset, escanea y revisa antes de limpiar.</p>
    <div class="rejilla">${PRESETS.map((p, i) => `<button class="tarjeta" data-p="${i}">${icono(p[2])}<b>${p[0]}</b>${p[1]}</button>`).join('')}</div>
    <div class="filtros"><label>Sin actividad (días) <input id="dias" type="number" value="${esc(dias)}" min="1"></label><label>Temporales de más de (días) <input id="dtemp" type="number" value="${esc(dtemp)}" min="0"></label><button id="escanear" class="primario">Escanear</button><button id="cancelar">Cancelar</button></div>
    <div class="barra"><i id="pct"></i></div><p id="estado"></p>
    ${resumen.map(c => { const [ico, desc, riesgo] = META[c.id] || ['archivos', '', 'Opcional']; return `<div class="fila">${icono(ico)}<div><b>${esc(c.titulo)}</b> <span class="badge ${riesgo === 'Seguro' ? 'ok' : ''}">${riesgo}</span><p>${desc}</p></div><span>${tam(c.tam)}<br><small>${c.cantidad} archivos</small></span>${c.modo === 'permanente' ? `<input type="checkbox" class="sw" aria-label="${esc(c.titulo)}" data-c="${c.id}" ${cats.has(c.id) ? 'checked' : ''}>` : c.modo === 'papelera' ? `<button data-ver="${c.id}">Revisar</button>` : ''}</div>` }).join('')}
    <details class="consola" open><summary>Consola de ejecución</summary><div id="log"></div></details>`;
    $('#dias').oninput = e => dias = e.target.value;
    $('#dtemp').oninput = e => dtemp = e.target.value;
    const igualSet = (a, b) => a.length === b.size && a.every(x => b.has(x));
    const pintarPresets = () => v.querySelectorAll('[data-p]').forEach(b => b.classList.toggle('activo', PRESETS[b.dataset.p][3].length > 0 && igualSet(PRESETS[b.dataset.p][3], cats)));
    const marcar = (id, si) => { const c = resumen.find(c => c.id === id); si ? cats.set(id, {tam: c.tam, n: c.cantidad}) : cats.delete(id) };
    v.querySelectorAll('[data-c]').forEach(s => s.onchange = () => { marcar(s.dataset.c, s.checked); pintarPresets(); pie() });
    v.querySelectorAll('[data-p]').forEach(b => b.onclick = () => {
      cats.clear(); PRESETS[b.dataset.p][3].forEach(id => marcar(id, true));
      v.querySelectorAll('[data-c]').forEach(s => s.checked = cats.has(s.dataset.c));
      v.querySelectorAll('[data-p]').forEach(x => x.classList.toggle('activo', x === b));
      pie();
    });
    v.querySelectorAll('[data-ver]').forEach(b => b.onclick = () => ir('archivos', b.dataset.ver));
    const seguir = async () => {
      const p = await api('/progreso');
      if (mio !== turno) return;
      $('#pct').style.width = p.pct + '%';
      $('#estado').textContent = `${p.estado}: ${p.revisados} archivos revisados`;
      $('#log').innerHTML = p.logs.map(l => `<div><span class="${l.n}">[${l.n}]</span> ${l.h} ${esc(l.t)}</div>`).join('');
      $('#log').scrollTop = 1e6;
      const antes = $('#escanear').disabled;
      $('#escanear').disabled = p.activo;
      if (p.activo) setTimeout(seguir, 500);
      else if (antes) ir('limpieza');
    };
    $('#escanear').onclick = async () => {
      const btn = $('#escanear');
      btn.disabled = true;
      ids.clear(); pie();
      try {
        await api('/escanear', {dias, dias_temp: dtemp});
        seguir();
      } catch (e) {
        btn.disabled = false;
      }
    };
    $('#cancelar').onclick = () => api('/cancelar');
    pintarPresets(); pie(); seguir();
  },
  async archivos(v, cat = 'sin_uso') {
    v.innerHTML = `<h2>Archivos grandes y sin uso</h2><p>Revísalos: lo que marques irá a la Papelera.</p>
    <div class="filtros"><select id="cat"><option value="sin_uso">Sin uso probable</option><option value="instaladores">Instaladores</option></select>
    <input id="texto2" placeholder="Buscar"><input id="ext" placeholder="Extensión" size="8"><input id="min_mb" type="number" placeholder="Mínimo MB" min="0"><input id="fdias" type="number" placeholder="Mínimo días" min="0">
    <select id="orden"><option value="tam">Mayor tamaño</option><option value="dias">Más antiguo</option></select></div>
    <p id="cuenta"></p><div class="tabla"><table><thead><tr><th><input type="checkbox" id="sel_todo" aria-label="Seleccionar todos los visibles" title="Seleccionar todos los visibles"></th><th>Archivo</th><th data-o="dias">Sin uso</th><th data-o="tam">Tamaño</th><th></th></tr></thead><tbody id="filas"></tbody></table></div>`;
    $('#cat').value = cat;
    let pedido = 0;
    const cargar = async () => {
      if (!v.isConnected) return;
      const n = ++pedido;
      const r = await api('/resultados', {cat: $('#cat').value, texto: $('#texto2').value, ext: $('#ext').value, min_mb: $('#min_mb').value, dias: $('#fdias').value, orden: $('#orden').value});
      if (n !== pedido || !$('#filas')) return;
      const tot = $('#sel_todo');
      const syncTodo = () => {
        const marcados = r.items.filter(x => ids.has(x.id)).length;
        tot.disabled = !r.items.length;
        tot.checked = Boolean(r.items.length && marcados === r.items.length);
        tot.indeterminate = marcados > 0 && marcados < r.items.length;
      };
      v.querySelectorAll('th[data-o]').forEach(h => {
        const base = h.dataset.o === 'dias' ? 'Sin uso' : 'Tamaño';
        h.textContent = base + ($('#orden').value === h.dataset.o ? ' ▼' : '');
      });
      $('#cuenta').textContent = r.total ? `${r.total} archivos (se muestran hasta 500)` : 'No hay archivos. Haz un escaneo en Limpieza inteligente o cambia los filtros.';
      $('#filas').innerHTML = r.items.map((x, i) => `<tr><td><input type="checkbox" data-i="${i}" ${ids.has(x.id) ? 'checked' : ''}></td><td class="ruta">${esc(x.ruta)} ${x.marcas.map(m => `<span class="badge">${esc(m)}</span>`).join(' ')}</td><td>${x.dias} días</td><td>${tam(x.tam)}</td><td><button data-a="${x.id}">Abrir carpeta</button></td></tr>`).join('');
      $('#filas').querySelectorAll('[data-i]').forEach(c => c.onchange = () => {
        const x = r.items[c.dataset.i];
        c.checked ? ids.set(x.id, {tam: x.tam, n: 1}) : ids.delete(x.id);
        syncTodo(); pie();
      });
      tot.onchange = () => {
        r.items.forEach(x => tot.checked ? ids.set(x.id, {tam: x.tam, n: 1}) : ids.delete(x.id));
        $('#filas').querySelectorAll('[data-i]').forEach(c => c.checked = tot.checked);
        tot.indeterminate = false; pie();
      };
      $('#filas').querySelectorAll('[data-a]').forEach(b => b.onclick = () => api('/abrir-ubicacion', {id: b.dataset.a}));
      syncTodo();
    };
    v.querySelectorAll('th[data-o]').forEach(h => h.onclick = () => { $('#orden').value = h.dataset.o; cargar(); });
    let pausa;
    v.querySelectorAll('.filtros > *').forEach(e => e.oninput = () => { clearTimeout(pausa); pausa = setTimeout(cargar, 250) });
    cargar();
  },
  async programas(v, forzar = false) {
    v.innerHTML = '<h2>Programas instalados</h2><p>Cargando…</p>';
    const mio = turno, lista = await api('/programas', {forzar: Boolean(forzar)});
    if (mio !== turno) return;
    v.innerHTML = `<h2>Programas instalados</h2><p>“Sin registro” es una pista, no una prueba de que no lo uses.</p>
    <div class="filtros"><input id="bp" placeholder="Buscar">
    <select id="fuso"><option value="">Todos los usos</option><option value="Sin registro">Sin registro</option><option value="Usado">Usado</option></select>
    <select id="forigen"><option value="">Todos los orígenes</option><option value="Win32">Win32</option><option value="Microsoft Store">Microsoft Store</option></select>
    <button id="recargar_p">Actualizar</button><button id="aj">Abrir ajustes de Windows</button></div>
    <p id="cuenta_p"></p>
    <div class="tabla"><table><thead><tr><th data-k="nombre">Nombre</th><th data-k="origen">Origen</th><th data-k="estado">Uso</th><th data-k="fecha">Instalado</th><th data-k="tam">Tamaño</th><th></th></tr></thead><tbody id="filas"></tbody></table></div>`;
    const CAB = {nombre: 'Nombre', origen: 'Origen', estado: 'Uso', fecha: 'Instalado', tam: 'Tamaño'};
    let clave = 'tam', sentido = -1;
    const pintar = () => {
      const q = $('#bp').value.toLowerCase(), uso = $('#fuso').value, orig = $('#forigen').value;
      const filtrados = lista.filter(p => (p.nombre + p.editor).toLowerCase().includes(q) && (!uso || p.estado === uso) && (!orig || p.origen === orig));
      $('#cuenta_p').textContent = `${filtrados.length} de ${lista.length} programas`;
      v.querySelectorAll('th[data-k]').forEach(h => {
        h.textContent = CAB[h.dataset.k] + (h.dataset.k === clave ? (sentido > 0 ? ' ▲' : ' ▼') : '');
      });
      $('#filas').innerHTML = filtrados
        .sort((a, b) => sentido * (clave === 'tam' ? a.tam - b.tam : String(a[clave] || '').localeCompare(String(b[clave] || ''), 'es', {sensitivity: 'base'})))
        .map(p => `<tr><td>${esc(p.nombre)} ${esc(p.version)}<br><small>${esc(p.editor)}</small></td><td>${p.origen}</td><td class="${p.estado === 'Usado' ? 'ok' : ''}">${p.estado}</td><td>${esc(p.fecha.replace(/^(\d{4})(\d\d)(\d\d)$/, '$3/$2/$1'))}</td><td>${p.tam ? tam(p.tam) : ''}</td><td>${p.desinstalable ? `<button data-d="${p.id}">Desinstalar</button>` : ''}</td></tr>`).join('');
      $('#filas').querySelectorAll('[data-d]').forEach(b => b.onclick = async () => {
        const p = lista.find(p => p.id === b.dataset.d);
        if (await confirmar(`<h3>Desinstalar ${esc(p.nombre)}</h3><p>Se abrirá su desinstalador.</p>`)) api('/desinstalar', {id: p.id});
      });
    };
    v.querySelectorAll('th[data-k]').forEach(h => h.onclick = () => { sentido = clave === h.dataset.k ? -sentido : 1; clave = h.dataset.k; pintar() });
    $('#bp').oninput = pintar; $('#fuso').onchange = pintar; $('#forigen').onchange = pintar;
    $('#recargar_p').onclick = () => ir('programas', true);
    $('#aj').onclick = () => api('/ajustes-apps'); pintar();
  },
  async historial(v) {
    const h = await api('/historial');
    v.innerHTML = `<h2>Historial</h2><p>Liberado en total: ${tam(h.reduce((a, r) => a + r.liberado, 0))}</p>` +
      (h.length ? h.map(r => `<div class="tarjeta"><b>${tam(r.liberado)} liberados</b>${esc(r.fecha)}: ${r.cantidad} archivos, ${tam(r.reciclado)} a la Papelera<details><summary>Detalles (${r.fallos.length} fallos)</summary>${[...r.fallos, ...r.archivos].map(x => `<div>${esc(x)}</div>`).join('')}</details></div><br>`).join('')
        : '<p>Aún no has realizado ninguna limpieza.</p>');
  }
};

function ir(nombre, extra) {
  vista = nombre; turno++;
  document.querySelectorAll('nav button').forEach(b => b.classList.toggle('activo', b.dataset.v === nombre));
  const v = document.createElement('div'); v.id = 'vista'; $('#vista').replaceWith(v);
  pie(); vistas[nombre](v, extra).catch(() => {});
}
document.querySelectorAll('nav button').forEach(b => b.onclick = () => ir(b.dataset.v));
$('#tema').onclick = () => {
  const r = document.documentElement;
  r.dataset.t = r.dataset.t === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('winsweep_tema', r.dataset.t); } catch {}
};

document.querySelectorAll('nav button').forEach(b => b.innerHTML = icono(b.dataset.v) + b.textContent);
$('#vaciarsel').onclick = () => { ids.clear(); cats.clear(); ir(vista) };
$('#limpiar').onclick = async () => {
  if (!ids.size && !cats.size) return aviso('No has seleccionado nada');
  const boton = $('#limpiar'), vaciar = $('#vaciarsel');
  let espera;
  boton.disabled = vaciar.disabled = true;
  try {
    if ((await api('/progreso')).activo) return aviso('Espera a que termine el escaneo');
    // cifras recién pedidas: las guardadas pueden ser anteriores al último escaneo
    const [{resumen}, abiertos] = await Promise.all([
      api('/resultados', {resumen: true}),
      api('/comprobar', {cats: [...cats.keys()]})
    ]);
    resumen.forEach(c => cats.has(c.id) && cats.set(c.id, {tam: c.tam, n: c.cantidad}));
    pie();
    const suma = m => tam([...m.values()].reduce((a, x) => a + x.tam, 0));
    const ok = await confirmar(`<h3>Confirmar limpieza</h3><p class="no">Borrado permanente: ${suma(cats)}</p><p>A la Papelera: ${suma(ids)} (si algo no cabe, Windows preguntará antes de borrarlo del todo)</p>${abiertos.length ? `<p class="badge">Abiertos: ${abiertos.join(', ')}. Ciérralos antes.</p>` : ''}`);
    if (!ok) return;
    espera = aviso('Limpiando… Si Windows pide confirmación, revisa la barra de tareas.', 0);
    const r = await api('/limpiar', {ids: [...ids.keys()], cats: [...cats.keys()]});
    ids.clear(); cats.clear();
    aviso(`${r.cantidad} archivos limpiados, ${r.fallos.length} fallos`); ir('historial');
  } finally { espera?.remove(); boton.disabled = vaciar.disabled = false }
};
ir('resumen');