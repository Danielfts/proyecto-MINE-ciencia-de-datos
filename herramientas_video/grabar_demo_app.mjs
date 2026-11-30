// Graba la demostración de la aplicación (sección 11 del video final): un recorrido de 60 s,
// sin voz, por la aplicación desplegada. Maneja Chrome sin interfaz por el protocolo DevTools y
// toma una captura por cuadro: el tiempo del video es virtual, así que la latencia de la
// aplicación no se ve y el movimiento sale fluido aunque cada cálculo tarde. El cursor es un
// dibujo superpuesto (Chrome sin interfaz no pinta el del sistema); los clics y el teclado son
// eventos reales. Basado en tools/record_demo.mjs del prototipo de Estrategia de datos.
//
// Uso, desde la raíz del repositorio (Node 22 o posterior y ffmpeg):
//   node herramientas_video/grabar_demo_app.mjs <carpeta de salida> [URL]
// Deja los cuadros en <salida>/cuadros, la exportación descargada en <salida>/descargas y el
// video en <salida>/demo-aplicacion.mp4 (1920 x 1080, 25 cuadros por segundo, 60 s).
import { spawn, spawnSync } from "node:child_process";
import { existsSync, linkSync, mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

const SALIDA = resolve(process.argv[2] ?? "media/demo-aplicacion");
const URL_APP = process.argv[3] ?? "https://transicion-predial-vlpwhah4kq-ue.a.run.app/";
const PUERTO = 9361;
const FPS = 25;
const DURACION = 60; // segundos: el espacio que reserva el video (DURACION_GRABACION)
const W = 1440, H = 810, ESCALA = 4 / 3; // cuadros de 1920 x 1080

const CUADROS = `${SALIDA}/cuadros`;
const DESCARGAS = `${SALIDA}/descargas`;
for (const d of [CUADROS, DESCARGAS, `${SALIDA}/perfil`]) rmSync(d, { recursive: true, force: true });
mkdirSync(CUADROS, { recursive: true });
mkdirSync(DESCARGAS, { recursive: true });

const chrome = spawn("google-chrome", [
  "--headless=new", `--remote-debugging-port=${PUERTO}`, `--user-data-dir=${SALIDA}/perfil`,
  "--no-first-run", "--hide-scrollbars", "--lang=es-CO", `--window-size=${W},${H}`, "about:blank",
], { stdio: "ignore" });
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

// ------------------------------------------------------------------ conexión DevTools

async function conectar(urlWs) {
  const ws = new WebSocket(urlWs);
  await new Promise((r, e) => { ws.onopen = r; ws.onerror = e; });
  let seq = 0;
  const pendientes = new Map();
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pendientes.has(m.id)) {
      const { resolve: ok, reject: mal } = pendientes.get(m.id);
      pendientes.delete(m.id);
      m.error ? mal(new Error(m.error.message)) : ok(m.result);
    }
  };
  const enviar = (method, params = {}) => new Promise((ok, mal) => {
    const id = ++seq;
    pendientes.set(id, { resolve: ok, reject: mal });
    ws.send(JSON.stringify({ id, method, params }));
  });
  const js = async (expression) => {
    const r = await enviar("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  return { ws, enviar, js };
}

let objetivo;
for (let i = 0; i < 60 && !objetivo; i++) {
  await esperar(200);
  try { objetivo = (await (await fetch(`http://127.0.0.1:${PUERTO}/json`)).json()).find((t) => t.type === "page"); } catch {}
}
const app = await conectar(objetivo.webSocketDebuggerUrl);
await app.enviar("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: ESCALA, mobile: false });
await app.enviar("Browser.setDownloadBehavior", { behavior: "allow", downloadPath: DESCARGAS }).catch(() =>
  app.enviar("Page.setDownloadBehavior", { behavior: "allow", downloadPath: DESCARGAS }));
await app.enviar("Page.navigate", { url: URL_APP });

// Espera a que Dash termine todos sus callbacks (mientras calcula, el título es "Updating...").
async function quieto(pagina = app, maxMs = 60000) {
  let seguidos = 0;
  for (let t = 0; t < maxMs && seguidos < 4; t += 150) {
    await esperar(150);
    const ocupado = await pagina.js(`document.title === 'Updating...' || !!document.querySelector('[data-dash-is-loading="true"]')`);
    seguidos = ocupado ? 0 : seguidos + 1;
  }
  await esperar(250);
}

await app.js(`(async () => {
  for (let i = 0; i < 240; i++) {
    const listo = document.querySelector('#contenedor-kpis')?.children.length && document.querySelectorAll('.js-plotly-plot').length >= 3;
    if (listo) return true;
    await new Promise(r => setTimeout(r, 500));
  }
  return false;
})()`);
await quieto();

// Cursor dibujado, onda de clic y resaltado de paneles; ayudas para ubicar elementos.
await app.js(`(() => {
  const css = document.createElement('style');
  css.textContent = '#demo-cursor{position:fixed;left:0;top:0;width:28px;height:28px;z-index:99999;pointer-events:none;transform:translate(-3px,-2px);filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))}'
    + '.dash-spreadsheet td.cell--selected,.dash-spreadsheet td.focused{background-color:#FFF3A0!important;box-shadow:inset 0 0 0 2px #000!important}'
    + '#demo-onda{position:fixed;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;border:3px solid #FFE600;background:rgba(255,230,0,.25);z-index:99998;pointer-events:none;opacity:0}';
  document.head.appendChild(css);
  const c = document.createElement('div'); c.id = 'demo-cursor';
  c.innerHTML = '<svg viewBox="0 0 28 28" width="28" height="28"><path d="M3 2 L3 22 L8.5 17 L12.5 26 L16 24.5 L12 15.8 L19.5 15.8 Z" fill="#000" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>';
  document.body.appendChild(c);
  const o = document.createElement('div'); o.id = 'demo-onda'; document.body.appendChild(o);
  window.__cursor = (x, y) => { c.style.left = x + 'px'; c.style.top = y + 'px'; };
  window.__onda = (x, y, t) => { o.style.left = x + 'px'; o.style.top = y + 'px'; o.style.opacity = t < 1 ? String(1 - t) : '0'; o.style.transform = 'scale(' + (0.5 + t) + ')'; };
  window.__visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
  window.__porTexto = (texto, etiqueta) => [...document.querySelectorAll(etiqueta || '*')]
    .filter(el => el.textContent.trim() === texto && __visible(el) && ![...el.children].some(h => h.textContent.trim() === texto));
  window.__centro = (el, fx = 0.5, fy = 0.5) => { const r = el.getBoundingClientRect(); return [r.left + r.width * fx, r.top + r.height * fy]; };
  window.__resaltar = (el, a) => { if (el) el.style.boxShadow = a > 0 ? '0 0 0 4px rgba(255,230,0,' + a + '), 0 0 18px 4px rgba(255,230,0,' + (a * 0.6) + ')' : ''; };
  window.__pagY = (el) => el.getBoundingClientRect().top + document.scrollingElement.scrollTop;
})()`);

// ------------------------------------------------------------------ línea de tiempo virtual

let cuadro = 0;
let ultimo = null;
let cursor = [W * 0.55, H * 0.55];
const T = (s) => Math.max(1, Math.round(s * FPS));
const suave = (t) => t * t * (3 - 2 * t);

async function captura(pagina = app) {
  const r = await pagina.enviar("Page.captureScreenshot", { format: "jpeg", quality: 88, optimizeForSpeed: true });
  ultimo = `${CUADROS}/c_${String(++cuadro).padStart(5, "0")}.jpg`;
  writeFileSync(ultimo, Buffer.from(r.data, "base64"));
}
// Repite el último cuadro (enlace duro: no ocupa espacio) mientras no cambia nada en pantalla.
async function quedarse(s, pagina = app) {
  await captura(pagina);
  for (let i = 1; i < T(s); i++) linkSync(ultimo, `${CUADROS}/c_${String(++cuadro).padStart(5, "0")}.jpg`);
}
async function animar(s, porCuadro, pagina = app) {
  const n = T(s);
  for (let i = 0; i < n; i++) {
    await pagina.js(porCuadro(n > 1 ? i / (n - 1) : 1));
    await captura(pagina);
  }
}
async function mover(destino, s = 0.7) {
  const [x0, y0] = cursor, [x1, y1] = destino;
  await animar(s, (t) => { const e = suave(t); return `__cursor(${x0 + (x1 - x0) * e}, ${y0 + (y1 - y0) * e})`; });
  cursor = destino;
}
async function clic(punto, { clics = 1 } = {}) {
  const [x, y] = punto;
  for (let k = 1; k <= clics; k++) {
    await app.enviar("Input.dispatchMouseEvent", { type: "mousePressed", x, y, button: "left", clickCount: k });
    await app.enviar("Input.dispatchMouseEvent", { type: "mouseReleased", x, y, button: "left", clickCount: k });
  }
  await animar(0.32, (t) => `__onda(${x}, ${y}, ${t})`);
  await app.js(`__onda(0, 0, 1)`);
}
async function tecla(key, extra = {}) {
  await app.enviar("Input.dispatchKeyEvent", { type: "keyDown", key, ...extra });
  await app.enviar("Input.dispatchKeyEvent", { type: "keyUp", key, ...extra });
}
const ENTER = ["Enter", { code: "Enter", windowsVirtualKeyCode: 13, text: "\r" }];
async function seleccionarTodo() {
  await tecla("a", { code: "KeyA", windowsVirtualKeyCode: 65, modifiers: 2, commands: ["selectAll"] });
}
// Con `esperarDash`, espera a que Dash procese cada tecla antes de la siguiente: los campos que
// disparan un callback por tecla reescriben su valor y, si no, se comen letras.
async function escribir(texto, cps = 9, { esperarDash = false } = {}) {
  for (const ch of texto) {
    await app.enviar("Input.dispatchKeyEvent", { type: "keyDown", key: ch, text: ch, unmodifiedText: ch });
    await app.enviar("Input.dispatchKeyEvent", { type: "keyUp", key: ch });
    if (esperarDash) await quieto();
    await quedarse(1 / cps);
  }
}
async function desplazar(y, s = 1.0) {
  const y0 = await app.js(`document.scrollingElement.scrollTop`);
  await animar(s, (t) => `document.scrollingElement.scrollTop = ${y0 + (y - y0) * suave(t)}`);
}
// Resalta un panel (selector JS que devuelve el elemento) con un pulso amarillo.
async function resaltar(expr, s = 1.6) {
  await animar(s, (t) => `__resaltar(${expr}, ${Math.sin(Math.PI * Math.min(1, t * 1.15)).toFixed(3)})`);
  await app.js(`__resaltar(${expr}, 0)`);
}
const punto = (expr, fx = 0.5, fy = 0.5) => app.js(`__centro(${expr}, ${fx}, ${fy})`);
const cerca = (p) => [p[0] + 8, p[1] + 6]; // el cursor llega junto al punto, no encima del texto

// Elementos de la aplicación.
const DROPDOWN = `document.querySelector('#dropdown-escenario')`;
const OPCION_B = `__porTexto('Escenario B · Transición progresiva (recomendado)').filter(e => e.getBoundingClientRect().top > ${DROPDOWN}.getBoundingClientRect().bottom + 2)[0]`;
const PILDORA = (t) => `__porTexto('${t}', 'button')[0]`;
const CELDA_TARIFA_FINAL = `[...document.querySelectorAll('#tabla-tarifas td[data-dash-column="tarifa_2027"]')].pop()`;
const CELDA_LIMITE_1 = `[...document.querySelectorAll('#tabla-limites tbody tr')].filter(tr => tr.querySelector('td'))[0].querySelectorAll('td')[2]`;
const CELDA_LIMITE_FINAL = `[...document.querySelectorAll('#tabla-limites tbody tr')].filter(tr => tr.querySelector('td')).pop().querySelectorAll('td')[2]`;
const KPIS = `document.querySelector('#contenedor-kpis')`;
const META = `${KPIS}.children[0]?.children[2] || ${KPIS}`;
const ALERTAS = `document.querySelector('#contenedor-guardrails')`;
const ALERTA_VIVIENDA = `[...${ALERTAS}.querySelectorAll('div')].filter(d => d.textContent.trim().startsWith('✓ Vivienda') || d.textContent.trim().startsWith('⚠ Vivienda')).pop()`;
const NOMBRE = `document.querySelector('#input-nombre-escenario')`;
const PALABRAS = `document.querySelector('#texto-palabras-simples')`;
const GRAFICAS = `document.querySelector('#grafica-brecha')`;
const COMPARAR = `document.querySelector('#btn-comparar')`;
const PANEL_COMP = `document.querySelector('#panel-comparacion')`;
const FILA_PROPIA = `[...${PANEL_COMP}.querySelectorAll('tbody tr')].pop()`;
const EXPORTAR = `document.querySelector('#btn-exportar')`;
const PESTANA_2 = `__porTexto('2. Perfil de predio hipotético (determinista + modelo ML)')[0]`;
const AVALUO = `document.querySelector('#hip-avaluo-m')`;
const HISTORIAL = `document.querySelector('#hip-historial')`;
const SIMULAR = `document.querySelector('#btn-simular-hipotetico')`;
const RESULTADOS = `document.querySelector('#resultados-hipotetico')`;

const t0 = Date.now();
const marca = (nombre) => console.log(`${(cuadro / FPS).toFixed(1).padStart(5)} s  ${nombre}  (${((Date.now() - t0) / 1000).toFixed(0)} s reales)`);

// ------------------------------------------------------------------ guion de la demostración

await app.js(`__cursor(${cursor[0]}, ${cursor[1]})`);
await quedarse(1.2);

marca("1. escenario base");
let p = await punto(DROPDOWN, 0.82);
await mover(cerca(p), 0.8);
await clic(p);
await quieto();
await quedarse(0.6);
p = await punto(OPCION_B, 0.3);
await mover(cerca(p), 0.5);
await quedarse(0.5);
await tecla("Escape", { code: "Escape", windowsVirtualKeyCode: 27 });
await quieto();
await quedarse(0.4);

marca("2. tarifas por destino");
p = await punto(PILDORA("Industrial y comercial"));
await mover(cerca(p), 0.7);
await clic(p);
await quieto();
const primeraTarifa = () => app.js(`document.querySelector('#tabla-tarifas td[data-dash-column="tarifa_2027"]').textContent.trim()`);
for (let i = 0; i < 3 && (await primeraTarifa()) !== "2.1"; i++) {
  console.log("  la píldora no cambió la tabla; se repite el clic");
  await app.enviar("Input.dispatchMouseEvent", { type: "mousePressed", x: p[0], y: p[1], button: "left", clickCount: 1 });
  await app.enviar("Input.dispatchMouseEvent", { type: "mouseReleased", x: p[0], y: p[1], button: "left", clickCount: 1 });
  await quieto();
}
if ((await primeraTarifa()) !== "2.1") throw new Error("no se pudo pasar a Industrial y comercial");
await quedarse(0.7);
p = await punto(CELDA_TARIFA_FINAL);
await mover(cerca(p), 0.7);
await clic(p);
await quedarse(0.3);
await escribir("14", 6);
await tecla(...ENTER);
await quieto();
await quedarse(0.3);
p = await punto(META, 0.5, 0.35);
await mover(cerca(p), 0.7);
await resaltar(KPIS, 1.7);

marca("3. límites y alertas");
const yLimites = await app.js(`__pagY(document.querySelector('#tabla-limites')) - 150`);
await desplazar(yLimites, 1.0);
p = await punto(CELDA_LIMITE_1);
await mover(cerca(p), 0.6);
await clic(p);
await quedarse(0.25);
await escribir("40", 6);
await tecla(...ENTER);
await quieto();
await quedarse(0.2);
p = await punto(ALERTA_VIVIENDA, 0.5, 0.5);
await mover(cerca(p), 0.6);
await resaltar(ALERTA_VIVIENDA, 1.8);
p = await punto(CELDA_LIMITE_1);
await mover(cerca(p), 0.6);
await clic(p);
await quedarse(0.25);
await escribir("30", 6);
await tecla(...ENTER);
await quieto();
await quedarse(0.2);
p = await punto(ALERTA_VIVIENDA, 0.5, 0.5);
await mover(cerca(p), 0.6);
await resaltar(ALERTA_VIVIENDA, 1.4);
p = await punto(CELDA_LIMITE_FINAL);
await mover(cerca(p), 0.6);
await clic(p);
await quedarse(0.25);
await escribir("80", 6);
await tecla(...ENTER);
await quieto();
await quedarse(0.5);

marca("4. nombre y lectura");
await desplazar(0, 0.8);
p = await punto(NOMBRE, 0.75);
await mover(cerca(p), 0.6);
await clic(p);
await seleccionarTodo();
await escribir("Escenario B2 · Ajuste de la consultora", 20, { esperarDash: true });
await quieto();
await quedarse(0.3);
await desplazar(await app.js(`__pagY(${PALABRAS}) - 260`), 1.1);
p = await punto(PALABRAS, 0.62, 0.55);
await mover(cerca(p), 0.6);
await resaltar(`${PALABRAS}.parentElement`, 2.2);
await desplazar(await app.js(`__pagY(${GRAFICAS}) - 110`), 1.0);
await quedarse(1.8);

marca("5. comparar escenarios");
await desplazar(0, 0.9);
p = await punto(COMPARAR);
await mover(cerca(p), 0.6);
await clic(p);
await quieto();
await desplazar(await app.js(`__pagY(${PANEL_COMP}) - 90`), 1.1);
p = await punto(FILA_PROPIA, 0.3);
await mover(cerca(p), 0.6);
await resaltar(FILA_PROPIA, 2.2);

marca("6. exportar escenario congelado");
await desplazar(0, 0.9);
p = await punto(EXPORTAR);
await mover(cerca(p), 0.6);
await clic(p);
let archivo;
for (let i = 0; i < 120 && !archivo; i++) {
  await esperar(250);
  archivo = readdirSync(DESCARGAS).find((f) => f.endsWith(".html"));
}
if (archivo) {
  await quedarse(0.3);
  const nueva = await (await fetch(`http://127.0.0.1:${PUERTO}/json/new?${encodeURI(`file://${DESCARGAS}/${archivo}`)}`, { method: "PUT" })).json();
  const exp = await conectar(nueva.webSocketDebuggerUrl);
  await exp.enviar("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: ESCALA, mobile: false });
  await exp.enviar("Page.reload");
  await esperar(1200);
  await quedarse(1.6, exp);
  const yTabla = await exp.js(`(() => { const h = [...document.querySelectorAll('h2,h3')].find(e => e.textContent.includes('guardrails')); return h ? h.getBoundingClientRect().top + scrollY - 160 : 500; })()`);
  await animar(1.5, (t) => `scrollTo(0, ${yTabla * suave(t)})`, exp);
  await quedarse(1.4, exp);
  exp.ws.close();
  await fetch(`http://127.0.0.1:${PUERTO}/json/close/${nueva.id}`);
} else {
  console.log("aviso: no llegó la exportación; se sigue sin mostrarla");
  await quedarse(2);
}

marca("7. predio hipotético");
p = await punto(PESTANA_2);
await mover(cerca(p), 0.7);
await clic(p);
await quieto();
await quedarse(0.8);
p = await punto(AVALUO, 0.5);
await mover(cerca(p), 0.6);
await clic(p);
await seleccionarTodo();
// El campo tiene min=1 y step=5: solo acepta valores 1, 6, ..., 446, 451; con otro valor Dash
// recibe None y la aplicación usa 240. 451 es válido y cae en otro rango de tarifa y de límite.
await escribir("451", 8);
await quedarse(0.3);
p = await punto(HISTORIAL, 0.5);
await mover(cerca(p), 0.6);
await clic(p);
await quieto();
await quedarse(0.5);
p = await punto(`[...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim().startsWith('Sin registro 2025') && __visible(e)).filter(e => e.getBoundingClientRect().top > ${HISTORIAL}.getBoundingClientRect().bottom + 2)[0]`, 0.3);
await mover(cerca(p), 0.5);
await clic(p);
await quieto();
p = await punto(SIMULAR);
await mover(cerca(p), 0.6);
await clic(p);
await quieto();
const PARTE = (n) => `[...${RESULTADOS}.querySelectorAll('section')].find(d => d.firstElementChild?.textContent.trim().startsWith('Parte ${n}'))`;
p = await punto(PARTE(1), 0.985, 0.62);
await mover(p, 0.8);
await resaltar(PARTE(1), 2.6);
p = await punto(PARTE(2), 0.985, 0.55);
await mover(p, 0.7);
await resaltar(PARTE(2), 2.6);

const faltan = DURACION * FPS - cuadro;
marca(`8. cierre (faltan ${faltan} cuadros)`);
if (faltan > 0) await quedarse(faltan / FPS);
app.ws.close();
chrome.kill();

// ------------------------------------------------------------------ video

const total = cuadro;
console.log(`cuadros: ${total} = ${(total / FPS).toFixed(2)} s (objetivo ${DURACION} s)`);
if (total > DURACION * FPS) console.log(`aviso: se pasa por ${((total - DURACION * FPS) / FPS).toFixed(2)} s; se recorta el final`);
const video = `${SALIDA}/demo-aplicacion.mp4`;
const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", `${CUADROS}/c_%05d.jpg`,
  "-frames:v", String(Math.min(total, DURACION * FPS)), "-c:v", "libx264", "-preset", "slow", "-crf", "18",
  "-pix_fmt", "yuv420p", "-movflags", "+faststart", video], { stdio: "inherit" });
console.log(r.status === 0 && existsSync(video) ? `video: ${video}` : "ffmpeg falló");
