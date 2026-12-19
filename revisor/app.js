/* Revisor de correcciones: lee las evaluaciones de la carpeta a traves del
   servidor local (scripts/revisor.py) y guarda ahi cada decision del profesor. */
(() => {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const main = $("#contenido"), migas = $("#migas"), barraFin = $("#barraFin"), aviso = $("#aviso");
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (n) => (n == null ? "–" : String(n).replace(".", ","));
  const CATS = [
    ["lectura", "Leyó mal la hoja"], ["criterio", "Aplicó distinto la pauta"], ["matematica", "Verificó mal un cálculo"],
    ["omision", "No vio algo escrito"], ["pauta", "La pauta estaba mal"], ["otro", "Otro"],
  ];
  const ESTADO = {
    sin_corregir: ["Sin corregir", ""], borrador: ["En corrección", ""], invalida: ["Con errores", "chip--error"],
    verificada: ["Por revisar", "chip--duda"], revisada_humano: ["Aprobada", "chip--ok"],
  };
  const S = { eval: null, alumno: null, datos: null, zoom: 1, marcas: true, pestana: "criterios", filtro: "todos", editando: null,
    filtroCrit: "todo", abiertos: new Set(), citas: new Set() };

  // ------------------------------------------------------------------ red
  async function api(ruta, cuerpo) {
    const r = await fetch("/api/" + ruta, cuerpo === undefined ? {} : {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo),
    });
    const j = await r.json().catch(() => ({ error: "Respuesta ilegible del servidor" }));
    if (!r.ok) throw new Error(j.error || "Error " + r.status);
    return j;
  }
  let tAviso;
  function avisar(texto, error) {
    aviso.textContent = texto;
    aviso.className = "aviso ver" + (error ? " error" : "");
    clearTimeout(tAviso);
    tAviso = setTimeout(() => (aviso.className = "aviso"), error ? 5200 : 2400);
  }
  function mates(raiz) {
    // matematica en LaTeX entre $...$ (KaTeX local, sin internet)
    if (!window.renderMathInElement) return;
    try {
      window.renderMathInElement(raiz || main, { throwOnError: false, strict: "ignore",
        delimiters: [{ left: "$$", right: "$$", display: true }, { left: "\\[", right: "\\]", display: true },
          { left: "$", right: "$", display: false }, { left: "\\(", right: "\\)", display: false }] });
    } catch (e) { /* si una formula viene mal escrita se muestra tal cual */ }
  }
  const TIPO_ERROR = { calculo: "Error de cálculo", procedimiento: "Error de procedimiento", conceptual: "Error conceptual",
    notacion: "Error de notación", lectura_enunciado: "Leyó mal el enunciado", omision: "Falta en la respuesta" };
  const ir = (h) => (location.hash = h);
  const u = encodeURIComponent;

  // -------------------------------------------------------------- vista 1
  async function vistaInicio() {
    migas.innerHTML = ""; barraFin.innerHTML = botonAyuda();
    const evs = await api("evaluaciones");
    const filas = evs.map((e) => `
      <a class="fila fila--eval" href="#/e/${u(e.nombre)}">
        <span><span class="fila__titulo">${esc(e.nombre)}</span><br><span class="fila__meta">${esc(e.asignatura || "Sin asignatura")} · ${e.alumnos} ${e.alumnos === 1 ? "alumno" : "alumnos"}</span></span>
        <span class="etiquetas">${e.por_revisar ? `<span class="chip chip--duda">${e.por_revisar} ${e.por_revisar === 1 ? "duda" : "dudas"}</span>` : ""}
          ${!e.pauta_ok ? '<span class="chip chip--error">Pauta sin validar</span>' : ""}</span>
        <span class="fila__meta num">${e.revisados}/${e.alumnos} aprobadas</span><span></span>
      </a>`).join("");
    main.innerHTML = `<section class="pagina entra"><div class="wrap">
      <div class="pagina__cab"><div><h1>Evaluaciones</h1>
        <p class="pagina__sub">Cada prueba ya fue corregida dos veces por el modelo. Aquí revisas los puntajes, miras dónde está cada error y dejas la nota definitiva.</p></div></div>
      ${evs.length ? `<div class="lista">${filas}</div>` : `<div class="lista"><div class="vacio">Todavía no hay evaluaciones corregidas.<br>Pídele al agente que corrija una prueba y vuelve a esta página.</div></div>`}
    </div></section>`;
  }

  // -------------------------------------------------------------- vista 2
  async function vistaEvaluacion(nombre) {
    const e = await api("eval/" + u(nombre));
    S.eval = e;
    migas.innerHTML = `<span class="sep">/</span><span class="actual">${esc(e.nombre)}</span>`;
    const als = e.alumnos, corr = als.filter((a) => a.puntaje != null);
    const prom = corr.length ? (corr.reduce((s, a) => s + a.puntaje, 0) / corr.length) : null;
    const aprob = als.filter((a) => a.estado === "revisada_humano").length;
    const dudas = als.reduce((s, a) => s + a.por_revisar, 0);
    barraFin.innerHTML = progreso(aprob, als.length) + botonAyuda();
    const ver = als.filter((a) => S.filtro === "todos" || (S.filtro === "dudas" ? a.por_revisar > 0 : a.estado !== "revisada_humano"));
    const filas = ver.map((a) => {
      const [t, c] = ESTADO[a.estado] || [a.estado, ""];
      return `<a class="fila fila--alumno" href="#/e/${u(e.nombre)}/a/${u(a.alumno)}">
        <span class="fila__titulo">${esc(a.alumno)}</span>
        <span><span class="chip ${c}">${t}</span></span>
        <span class="puntos">${fmt(a.puntaje)}<small> / ${fmt(a.puntaje_max ?? e.pauta.puntaje_total)}</small></span>
        <span class="puntos">${fmt(a.nota)}</span>
        <span class="etiquetas">${a.por_revisar ? `<span class="chip chip--duda">${a.por_revisar} ${a.por_revisar === 1 ? "duda" : "dudas"}</span>` : ""}
          ${a.cambios ? `<span class="chip chip--liso">${a.cambios} ${a.cambios === 1 ? "cambio tuyo" : "cambios tuyos"}</span>` : ""}</span><span></span></a>`;
    }).join("");
    const sig = als.find((a) => a.estado === "verificada") || als[0];
    main.innerHTML = `<section class="pagina entra"><div class="wrap">
      <div class="pagina__cab"><div><h1>${esc(e.nombre)}</h1>
        <p class="pagina__sub">${esc(e.config.asignatura || "")}${e.config.asignatura ? " · " : ""}${e.pauta.puntaje_total} puntos · escala ${esc(textoEscala(e.config.escala))}</p></div>
        ${sig ? `<a class="btn btn--primario" href="#/e/${u(e.nombre)}/a/${u(sig.alumno)}">${aprob ? "Seguir revisando" : "Empezar a revisar"}</a>` : ""}</div>
      <div class="cifras">
        <div class="cifra"><div class="cifra__n num">${als.length}</div><div class="cifra__t">Pruebas</div></div>
        <div class="cifra"><div class="cifra__n num">${prom == null ? "–" : fmt(prom.toFixed(1))}</div><div class="cifra__t">Puntaje promedio</div></div>
        <div class="cifra"><div class="cifra__n num">${dudas}</div><div class="cifra__t">Dudas por resolver</div></div>
        <div class="cifra"><div class="cifra__n num">${aprob}<small style="font-size:15px;color:var(--muted)"> / ${als.length}</small></div><div class="cifra__t">Aprobadas por ti</div></div>
      </div>
      <div class="filtros" role="group" aria-label="Filtrar pruebas">
        ${[["todos", "Todas"], ["pendientes", "Sin aprobar"], ["dudas", "Con dudas"]].map(([k, t]) => `<button class="filtro" data-filtro="${k}" aria-pressed="${S.filtro === k}">${t}</button>`).join("")}
      </div>
      <div class="lista">
        <div class="fila fila--alumno fila--cab"><span>Alumno</span><span>Estado</span><span>Puntaje</span><span>Nota</span><span>Para mirar</span><span></span></div>
        ${filas || '<div class="vacio">Ninguna prueba coincide con este filtro.</div>'}
      </div></div></section>`;
    $$(".filtro", main).forEach((b) => b.addEventListener("click", () => { S.filtro = b.dataset.filtro; vistaEvaluacion(nombre); }));
  }
  function textoEscala(es = {}) {
    const r = `${fmt(es.nota_min ?? 0)} a ${fmt(es.nota_max ?? 100)}`;
    return es.tipo === "exigencia" ? `${r}, ${Math.round((es.exigencia ?? 0.6) * 100)}% de exigencia` : r;
  }
  const progreso = (n, t) => `<div class="progreso" title="Pruebas aprobadas"><span class="num">${n} de ${t}</span><div class="progreso__riel"><div class="progreso__barra" style="width:${t ? (100 * n) / t : 0}%"></div></div></div>`;
  const botonAyuda = () => `<button class="btn btn--fantasma btn--chico" id="btnAyuda" aria-label="Atajos de teclado">Atajos <kbd>?</kbd></button>`;

  // -------------------------------------------------------------- vista 3
  async function vistaAlumno(nombre, alumno) {
    if (!S.eval || S.eval.nombre !== nombre) S.eval = await api("eval/" + u(nombre));
    S.alumno = alumno; S.editando = null;
    S.datos = await api(`eval/${u(nombre)}/alumno/${u(alumno)}`);
    pintarAlumno(true);
  }

  function numerar(corr) {
    // numero correlativo por criterio que tiene marcas (para enlazar hoja y panel)
    let n = 0; const m = {};
    corr.criterios.forEach((c) => { if ((c.marcas || []).length) m[c.id] = ++n; });
    return m;
  }
  const valorFinal = (c) => (c.puntaje_humano != null ? c.puntaje_humano : c.puntaje);
  const tipoMarca = (c) => (c.marcas || []).some((m) => m.tipo === "error") ? "error" : (c.marcas || []).some((m) => m.tipo === "duda") ? "duda" : "correcto";

  function pintarAlumno(entrada) {
    const e = S.eval, d = S.datos, corr = d.correccion, res = corr.resultado || {};
    const als = e.alumnos, i = als.findIndex((a) => a.alumno === S.alumno);
    const nums = numerar(corr), porId = Object.fromEntries(corr.criterios.map((c) => [c.id, c]));
    const aprob = als.filter((a) => a.estado === "revisada_humano").length;
    migas.innerHTML = `<span class="sep">/</span><a href="#/e/${u(e.nombre)}">${esc(e.nombre)}</a><span class="sep">/</span><span class="actual">${esc(S.alumno)}</span>`;
    barraFin.innerHTML = progreso(aprob, als.length) + botonAyuda();
    const [et, ec] = ESTADO[corr.estado] || [corr.estado, ""];
    const dudas = corr.criterios.filter((c) => c.revisar && c.puntaje_humano == null).length;

    const hojas = d.paginas.map((p, k) => {
      const ms = corr.criterios.flatMap((c) => (c.marcas || []).filter((m) => m.pagina === p).map((m) => ({ ...m, cid: c.id })));
      return `<div class="hoja" data-pag="${esc(p)}" style="width:${S.zoom * 100}%">
        <span class="hoja__num">Página ${k + 1} de ${d.paginas.length}</span>
        <img src="/img/${u(e.nombre)}/${u(S.alumno)}/${u(p)}" alt="Página ${k + 1} de la prueba de ${esc(S.alumno)}" draggable="false">
        ${ms.map((m) => `<button class="marca-e marca-e--${esc(m.tipo)}" data-cid="${esc(m.cid)}"
            style="left:${m.x0 * 100}%;top:${m.y0 * 100}%;width:${(m.x1 - m.x0) * 100}%;height:${(m.y1 - m.y0) * 100}%"
            aria-label="Marca ${nums[m.cid]}: ${esc(m.nota || porId[m.cid].justificacion || "")}">
            <span class="marca-e__n">${nums[m.cid]}</span>${m.nota ? `<span class="marca-e__nota">${esc(m.nota)}</span>` : ""}</button>`).join("")}
      </div>`;
    }).join("");

    const grupos = e.pauta.preguntas.map((p, k) => {
      const rp = (res.por_pregunta || [])[k] || {};
      const tarjetas = p.criterios.map((pc) => tarjeta(pc, porId[pc.id] || {}, nums[pc.id])).join("");
      if (!tarjetas) return "";
      return `<section class="grupo" id="g-${esc(p.id)}"><div class="grupo__t"><span><b>${esc(p.id)}</b>${p.titulo ? " · " + esc(p.titulo) : ""}</span>
        <span class="num">${fmt(rp.puntaje)} / ${fmt(p.puntaje)}</span></div>
        ${tarjetas}</section>`;
    }).join("");
    const cuenta = { revisar: 0, descuento: 0, ok: 0 };
    e.pauta.preguntas.forEach((p) => p.criterios.forEach((pc) => { cuenta[estadoDe(pc, porId[pc.id] || {})]++; }));
    const barraCrit = `<div class="filtros filtros--crit" role="group" aria-label="Qué criterios mostrar">
        <button class="filtro filtro--revisar" data-fc="revisar" aria-pressed="${S.filtroCrit === "revisar"}">Por revisar <b>${cuenta.revisar}</b></button>
        <button class="filtro" data-fc="descuento" aria-pressed="${S.filtroCrit === "descuento"}">Con descuento <b>${cuenta.descuento}</b></button>
        <button class="filtro" data-fc="todo" aria-pressed="${S.filtroCrit === "todo"}">Todo <b>${cuenta.revisar + cuenta.descuento + cuenta.ok}</b></button>
      </div>`;

    main.innerHTML = `<div class="mesa${entrada ? " entra" : ""}">
      <div class="visor${S.marcas ? "" : " sin-marcas"}" id="visor">
        <div class="visor__herr" role="toolbar" aria-label="Herramientas de la hoja">
          <button class="btn icono" data-z="-1" aria-label="Alejar">−</button>
          <button class="btn num" data-z="0" aria-label="Ajustar al ancho">${Math.round(S.zoom * 100)}%</button>
          <button class="btn icono" data-z="1" aria-label="Acercar">+</button><span class="sepv"></span>
          <button class="btn" id="btnMarcas" aria-pressed="${S.marcas}">Marcas</button>
        </div>
        <div class="visor__lienzo" id="lienzo">${hojas || '<p class="visor__vacio">Esta prueba no tiene fotos en su carpeta.</p>'}</div>
      </div>
      <aside class="panel" aria-label="Corrección">
        <div class="panel__cab">
          <div class="panel__fila"><span class="panel__alumno">${esc(S.alumno)} · ${i + 1} de ${als.length}</span><span class="chip ${ec}">${et}</span></div>
          <div class="total"><span class="total__n num">${fmt(res.puntaje)}</span><span class="total__de">/ ${fmt(res.puntaje_max ?? e.pauta.puntaje_total)} puntos</span>
            <span class="total__nota">Nota<b>${fmt(res.nota)}</b></span></div>
          <div class="preguntas">${(res.por_pregunta || []).map((p) => `<button class="preg${p.puntaje === p.max ? " preg--lleno" : ""}" data-g="${esc(p.id)}">${esc(p.id)} ${fmt(p.puntaje)}/${fmt(p.max)}</button>`).join("")}</div>
          ${d.errores.length ? `<div class="crit__duda" style="margin-top:12px"><b>Corrección incompleta</b>${esc(d.errores[0])}${d.errores.length > 1 ? ` (y ${d.errores.length - 1} más)` : ""}</div>` : ""}
        </div>
        <div class="pestanas" role="tablist">
          <button class="pestana" role="tab" data-p="criterios" aria-selected="${S.pestana === "criterios"}">Criterios${dudas ? ` · ${dudas} ${dudas === 1 ? "duda" : "dudas"}` : ""}</button>
          <button class="pestana" role="tab" data-p="transcripcion" aria-selected="${S.pestana === "transcripcion"}">Transcripción</button>
        </div>
        <div class="panel__cuerpo" id="cuerpo">${S.pestana === "criterios"
          ? barraCrit + (grupos || `<p class="vacio">${S.filtroCrit === "revisar" ? "Nada pendiente de revisar en esta prueba." : "Ningún criterio con descuento."}</p>`) + (corr.comentario_general ? `<div class="general"><b>Comentario general</b>${esc(corr.comentario_general)}</div>` : "")
          : `<div class="trans">${esc(d.transcripcion || "Esta prueba no tiene transcripción guardada.")}</div>`}</div>
        <div class="panel__pie">
          <button class="btn btn--chico icono" id="btnAnt" ${i <= 0 ? "disabled" : ""} aria-label="Alumno anterior" title="Alumno anterior (←)">←</button>
          <button class="btn btn--chico icono" id="btnSig" ${i >= als.length - 1 ? "disabled" : ""} aria-label="Alumno siguiente" title="Alumno siguiente (→)">→</button>
          <span class="crecer"></span>
          ${corr.estado === "revisada_humano"
            ? `<button class="btn btn--chico btn--fantasma" id="btnDes">Quitar aprobación</button>`
            : `<button class="btn btn--primario" id="btnApr" ${d.errores.length ? "disabled" : ""}>${dudas ? `Aprobar con ${dudas} ${dudas === 1 ? "duda" : "dudas"}` : "Aprobar"} <kbd>A</kbd></button>`}
        </div>
      </aside></div>`;
    mates(main);
    conectar();
  }

  function comparacion(c) {
    // lo que el alumno escribio frente a lo que correspondia, por cada marca
    const ms = (c.marcas || []).filter((m) => m.escribio || m.debia);
    return ms.map((m) => `<div class="dif dif--${esc(m.tipo)}">
        ${m.escribio ? `<div class="dif__f dif__f--mal"><span class="dif__e">Escribió</span><span class="dif__v">${esc(m.escribio)}</span></div>` : ""}
        ${m.debia ? `<div class="dif__f dif__f--bien"><span class="dif__e">${m.tipo === "duda" ? "Otra lectura" : "Correspondía"}</span><span class="dif__v">${esc(m.debia)}</span></div>` : ""}
      </div>`).join("");
  }

  const estadoDe = (pc, c) => (c.revisar && c.puntaje_humano == null) ? "revisar" : (valorFinal(c) !== pc.puntaje ? "descuento" : "ok");

  function tarjeta(pc, c, n) {
    const max = pc.puntaje, v = valorFinal(c), cambiado = c.puntaje_humano != null && c.puntaje_humano !== c.puntaje;
    const enBlanco = String(c.evidencia || "").trim().toLowerCase().startsWith("sin respuesta");
    const est = estadoDe(pc, c);
    if (S.filtroCrit === "revisar" && est !== "revisar") return "";
    if (S.filtroCrit === "descuento" && est === "ok") return "";
    const ed = S.editando && S.editando.cid === pc.id ? S.editando : null;
    const abierto = est !== "ok" || S.abiertos.has(pc.id) || ed || c.puntaje_humano != null;
    const niveles = [...new Set([0, ...(pc.niveles || []).map((x) => x.puntaje), max])].sort((a, b) => a - b);
    const otro = v != null && !niveles.includes(v);
    const tipo = (c.marcas || []).length ? tipoMarca(c) : "";
    const cab = `<div class="crit__cab"${est === "ok" ? ` data-abrir="${esc(pc.id)}" role="button" tabindex="0" aria-expanded="${!!abierto}"` : ""}>
        ${n ? `<button class="crit__n crit__n--${tipo === "error" ? "" : tipo === "duda" ? "duda" : "ok"}" data-ver="${esc(pc.id)}" aria-label="Ver la marca ${n} en la hoja">${n}</button>` : ""}
        <div class="crit__desc"><span class="crit__id">${esc(pc.id)}</span>${esc(pc.descripcion)}</div>
        <div class="crit__pts">${cambiado ? `<del>${fmt(c.puntaje)}</del>` : ""}${fmt(v)}<small> / ${fmt(max)}</small></div>
      </div>`;
    if (!abierto) return `<article class="crit crit--ok crit--cerrado" id="c-${esc(pc.id)}" data-cid="${esc(pc.id)}">${cab}</article>`;
    const rotulo = est === "revisar" ? "Tienes que mirarlo" : est === "descuento" ? (enBlanco ? "Sin respuesta" : (TIPO_ERROR[c.tipo_error] || "Con descuento")) : "Correcto";
    const alt = c.puntaje_alternativo;
    return `<article class="crit crit--${est}" id="c-${esc(pc.id)}" data-cid="${esc(pc.id)}">
      <div class="crit__estado crit__estado--${est}">${rotulo}</div>
      ${cab}
      ${est === "revisar" ? `<div class="crit__duda"><b>Qué mirar</b>${esc(c.motivo_revision || "")}
          ${!ed ? `<div class="crit__alt">
            <button class="btn btn--chico btn--primario" data-confirmar="${esc(pc.id)}">Dejar en ${fmt(c.puntaje)}</button>
            ${alt != null && alt !== c.puntaje ? `<button class="btn btn--chico" data-alt="${esc(pc.id)}" data-pt="${alt}">Cambiar a ${fmt(alt)}</button>` : ""}
          </div>` : ""}</div>` : ""}
      ${c.justificacion ? `<p class="crit__just">${esc(c.justificacion)}</p>` : ""}
      ${comparacion(c)}
      ${c.puntaje_humano != null ? `<div class="crit__prof"><b>${cambiado ? "Tu corrección" : "Confirmado por ti"}</b>${esc(c.justificacion_humana || "")}</div>` : ""}
      ${S.citas.has(pc.id) && c.evidencia ? `<p class="crit__evid">${esc(c.evidencia)}</p>` : ""}
      <div class="crit__pie">
        <div class="opciones" role="group" aria-label="Puntaje de ${esc(pc.id)}">
          ${niveles.map((x) => `<button class="opcion" data-pt="${x}" aria-pressed="${(ed ? ed.puntaje : v) === x}" title="${esc(nivelTexto(pc, x))}">${fmt(x)}</button>`).join("")}
          <button class="opcion opcion--otro" data-pt="otro" aria-pressed="${ed ? ed.otro : otro}">Otro</button>
        </div>
        ${c.evidencia && !enBlanco ? `<button class="btn btn--chico btn--fantasma" data-cita="${esc(pc.id)}" aria-pressed="${S.citas.has(pc.id)}">${S.citas.has(pc.id) ? "Ocultar cita" : "Ver cita"}</button>` : ""}
        ${c.puntaje_humano != null && !ed ? `<button class="btn btn--chico btn--fantasma" data-restaurar="${esc(pc.id)}">Deshacer</button>` : ""}
        ${est === "ok" && !ed ? `<button class="btn btn--chico btn--fantasma" data-abrir="${esc(pc.id)}">Cerrar</button>` : ""}
      </div>
      ${ed ? formulario(pc, ed) : ""}
    </article>`;
  }
  const nivelTexto = (pc, x) => x === pc.puntaje ? "Puntaje completo" : x === 0 ? "Sin puntaje" : ((pc.niveles || []).find((n) => n.puntaje === x) || {}).descripcion || "";

  function formulario(pc, ed) {
    return `<form class="editar" data-form="${esc(pc.id)}">
      ${ed.otro ? `<div><label for="f-pt">Puntaje (0 a ${fmt(pc.puntaje)})</label><input id="f-pt" type="number" min="0" max="${pc.puntaje}" step="0.5" value="${ed.puntaje ?? ""}" required></div>` : ""}
      <div><label for="f-mot">¿Por qué cambia? Queda guardado para que el modelo aprenda.</label>
        <textarea id="f-mot" rows="2" required placeholder="Ej.: sí justifica el paso, está al margen de la página 2">${esc(ed.motivo || "")}</textarea></div>
      <div><label>¿En qué falló el modelo?</label><div class="editar__cats">
        ${CATS.map(([k, t]) => `<button type="button" class="cat" data-cat="${k}" aria-pressed="${ed.categoria === k}">${t}</button>`).join("")}</div></div>
      <div class="editar__acc"><span class="editar__err" id="f-err" role="alert"></span>
        <button type="button" class="btn btn--chico btn--fantasma" data-cancelar>Cancelar</button>
        <button class="btn btn--chico btn--primario">Guardar cambio</button></div>
    </form>`;
  }

  // --------------------------------------------------------- interacciones
  function conectar() {
    const visor = $("#visor"), lienzo = $("#lienzo"), cuerpo = $("#cuerpo");
    const activar = (cid, desde) => {
      $$(".activa").forEach((x) => x.classList.remove("activa"));
      if (!cid) return visor.classList.remove("atenuar");
      const ms = $$(`.marca-e[data-cid="${CSS.escape(cid)}"]`), t = $(`#c-${CSS.escape(cid)}`);
      ms.forEach((m) => m.classList.add("activa")); if (t) t.classList.add("activa");
      visor.classList.toggle("atenuar", ms.length > 0);
      if (desde === "panel" && ms[0]) {
        // si las fotos aun cargan, sus alturas cambian: esperar antes de desplazar
        const falta = $$(".hoja img").filter((i) => !i.complete);
        Promise.all(falta.map((i) => new Promise((r) => { i.addEventListener("load", r, { once: true }); i.addEventListener("error", r, { once: true }); })))
          .then(() => centrar(ms[0], lienzo));
      }
      if (desde === "hoja" && t && S.pestana === "criterios") centrar(t, cuerpo);
    };
    $$(".marca-e").forEach((m) => {
      m.addEventListener("click", () => activar(m.dataset.cid, "hoja"));
      m.addEventListener("mouseenter", () => { const t = $(`#c-${CSS.escape(m.dataset.cid)}`); if (t) t.classList.add("activa"); });
      m.addEventListener("mouseleave", () => { if (!m.classList.contains("activa")) { const t = $(`#c-${CSS.escape(m.dataset.cid)}`); if (t) t.classList.remove("activa"); } });
    });
    $$("[data-ver]").forEach((b) => b.addEventListener("click", (ev) => { ev.stopPropagation(); activar(b.dataset.ver, "panel"); }));
    $$("[data-fc]").forEach((b) => b.addEventListener("click", () => { S.filtroCrit = b.dataset.fc; pintarAlumno(); }));
    $$("[data-abrir]").forEach((b) => {
      const alternar = () => { const id = b.dataset.abrir; S.abiertos.has(id) ? S.abiertos.delete(id) : S.abiertos.add(id); repintar(id); };
      b.addEventListener("click", alternar);
      b.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); alternar(); } });
    });
    $$("[data-cita]").forEach((b) => b.addEventListener("click", () => { const id = b.dataset.cita; S.citas.has(id) ? S.citas.delete(id) : S.citas.add(id); repintar(id); }));
    $$("[data-alt]").forEach((b) => b.addEventListener("click", () => {
      S.editando = { cid: b.dataset.alt, puntaje: +b.dataset.pt, otro: false, motivo: "", categoria: "criterio" }; repintar(b.dataset.alt, "#f-mot");
    }));
    // al pasar a un criterio con marcas, la hoja lo sigue
    $$(".crit").forEach((t) => t.addEventListener("click", (ev) => {
      if (ev.target.closest("button, textarea, input, form, [data-abrir]")) return;
      const tiene = $(`.marca-e[data-cid="${CSS.escape(t.dataset.cid)}"]`);
      if (tiene) activar(t.dataset.cid, "panel"); else irAPregunta(t.closest(".grupo").id.slice(2));
    }));
    lienzo.addEventListener("click", (ev) => { if (ev.target === lienzo || ev.target.tagName === "IMG") activar(null); });

    $$("[data-z]").forEach((b) => b.addEventListener("click", () => zoom(+b.dataset.z)));
    lienzo.addEventListener("wheel", (ev) => { if (ev.ctrlKey) { ev.preventDefault(); zoom(ev.deltaY < 0 ? 1 : -1); } }, { passive: false });
    $("#btnMarcas").addEventListener("click", alternarMarcas);
    $$(".pestana").forEach((p) => p.addEventListener("click", () => { S.pestana = p.dataset.p; pintarAlumno(); }));
    $$(".preg").forEach((p) => p.addEventListener("click", () => {
      const g = $(`#g-${CSS.escape(p.dataset.g)}`); if (g) cuerpo.scrollTo({ top: g.offsetTop - cuerpo.offsetTop, behavior: "smooth" });
      irAPregunta(p.dataset.g);
    }));

    $$(".opcion").forEach((o) => o.addEventListener("click", () => {
      const cid = o.closest(".crit").dataset.cid, c = S.datos.correccion.criterios.find((x) => x.id === cid) || {};
      const otro = o.dataset.pt === "otro", pt = otro ? null : +o.dataset.pt;
      if (!otro && pt === valorFinal(c) && !(S.editando && S.editando.cid === cid)) return;
      const previo = S.editando && S.editando.cid === cid ? S.editando : {};
      S.editando = { cid, puntaje: pt, otro, motivo: previo.motivo || "", categoria: previo.categoria || "criterio" };
      repintar(cid, otro ? "#f-pt" : "#f-mot");
    }));
    $$("[data-cat]").forEach((b) => b.addEventListener("click", () => { guardarBorrador(); S.editando.categoria = b.dataset.cat; repintar(S.editando.cid, "#f-mot"); }));
    $$("[data-cancelar]").forEach((b) => b.addEventListener("click", () => { const cid = S.editando.cid; S.editando = null; repintar(cid); }));
    $$("[data-form]").forEach((f) => f.addEventListener("submit", async (ev) => {
      ev.preventDefault(); guardarBorrador();
      const ed = S.editando, err = $("#f-err");
      if (ed.puntaje == null || Number.isNaN(ed.puntaje)) return (err.textContent = "Indica el puntaje.");
      if (!ed.motivo.trim()) return (err.textContent = "Escribe el motivo: es lo que el modelo aprende.");
      await enviar(`criterio/${u(ed.cid)}`, { puntaje: ed.puntaje, motivo: ed.motivo.trim(), categoria: ed.categoria }, "Cambio guardado");
    }));
    $$("[data-confirmar]").forEach((b) => b.addEventListener("click", () => {
      const c = S.datos.correccion.criterios.find((x) => x.id === b.dataset.confirmar);
      enviar(`criterio/${u(c.id)}`, { puntaje: c.puntaje, motivo: "Confirmado sin cambios.", categoria: "otro" }, "Puntaje confirmado");
    }));
    $$("[data-restaurar]").forEach((b) => b.addEventListener("click", () => enviar(`restaurar/${u(b.dataset.restaurar)}`, {}, "Volvió el puntaje del modelo")));
    const ant = $("#btnAnt"), sig = $("#btnSig"), apr = $("#btnApr"), des = $("#btnDes");
    ant.addEventListener("click", () => mover(-1)); sig.addEventListener("click", () => mover(1));
    if (apr) apr.addEventListener("click", aprobar);
    if (des) des.addEventListener("click", () => enviar("aprobar", { aprobado: false }, "Aprobación quitada"));
    cuerpo.scrollTop = S.scroll || 0; S.scroll = 0;
  }
  function irAPregunta(pid) {
    // mueve la hoja a donde el alumno responde esa pregunta: ubicacion declarada, o su primera marca, o la pagina citada
    const corr = S.datos.correccion, lienzo = $("#lienzo"), preg = S.eval.pauta.preguntas.find((p) => p.id === pid);
    if (!preg || !lienzo) return;
    let pag = null, y = 0;
    const u = (corr.ubicaciones || {})[pid];
    if (u && u.pagina) { pag = u.pagina; y = +u.y || 0; }
    else {
      const ids = new Set(preg.criterios.map((c) => c.id));
      const ms = corr.criterios.filter((c) => ids.has(c.id)).flatMap((c) => c.marcas || []).sort((a, b) => a.pagina.localeCompare(b.pagina) || a.y0 - b.y0);
      if (ms[0]) { pag = ms[0].pagina; y = Math.max(0, ms[0].y0 - 0.08); }
      else {
        const ev = corr.criterios.filter((c) => ids.has(c.id)).map((c) => /p[aá]g(?:ina)?\.?\s*(\d+)/i.exec(c.evidencia || "")).find(Boolean);
        if (ev) pag = S.datos.paginas[+ev[1] - 1];
      }
    }
    const hoja = pag && $(`.hoja[data-pag="${CSS.escape(pag)}"]`);
    if (!hoja) return;
    const a = hoja.getBoundingClientRect(), b = lienzo.getBoundingClientRect();
    lienzo.scrollTo({ top: lienzo.scrollTop + a.top - b.top + a.height * y - 70, behavior: "smooth" });
  }
  function centrar(el, cont) {
    // desplaza solo el contenedor indicado (scrollIntoView mueve varios a la vez y se cancelan)
    const a = el.getBoundingClientRect(), b = cont.getBoundingClientRect();
    // si el elemento no cabe centrado, se alinea arriba dejando libre el encabezado fijo del grupo
    const arriba = a.height > b.height - 140 ? 64 : (b.height - a.height) / 2;
    cont.scrollTo({ top: cont.scrollTop + a.top - b.top - arriba,
      left: cont.scrollLeft + a.left - b.left - (b.width - a.width) / 2, behavior: "smooth" });
  }
  function guardarBorrador() {
    if (!S.editando) return;
    const m = $("#f-mot"), p = $("#f-pt");
    if (m) S.editando.motivo = m.value;
    if (p) S.editando.puntaje = p.value === "" ? null : +p.value;
  }
  function repintar(cid, foco) {
    S.scroll = $("#cuerpo").scrollTop; const lz = $("#lienzo"), x = lz.scrollLeft, y = lz.scrollTop;
    pintarAlumno();
    const l2 = $("#lienzo"); l2.style.scrollBehavior = "auto"; l2.scrollLeft = x; l2.scrollTop = y; l2.style.scrollBehavior = "";
    if (foco) { const el = $(foco); if (el) el.focus(); }
  }
  async function enviar(ruta, cuerpo, mensaje) {
    try {
      S.datos = await api(`eval/${u(S.eval.nombre)}/alumno/${u(S.alumno)}/${ruta}`, cuerpo);
      const a = S.eval.alumnos.find((x) => x.alumno === S.alumno); if (a) Object.assign(a, S.datos.resumen);
      S.editando = null; repintar(); avisar(mensaje);
    } catch (e) { avisar(e.message, true); }
  }
  async function aprobar() {
    if (S.datos.errores.length || S.datos.correccion.estado === "revisada_humano") return;
    await enviar("aprobar", { aprobado: true }, "Prueba aprobada");
    const als = S.eval.alumnos, i = als.findIndex((a) => a.alumno === S.alumno);
    const sig = als.slice(i + 1).concat(als.slice(0, i)).find((a) => a.estado !== "revisada_humano");
    if (sig) ir(`#/e/${u(S.eval.nombre)}/a/${u(sig.alumno)}`);
    else { avisar("Listo: todas las pruebas están aprobadas"); ir(`#/e/${u(S.eval.nombre)}`); }
  }
  function mover(paso) {
    const als = S.eval.alumnos, i = als.findIndex((a) => a.alumno === S.alumno), d = als[i + paso];
    if (d) ir(`#/e/${u(S.eval.nombre)}/a/${u(d.alumno)}`);
  }
  function zoom(dir) {
    S.zoom = dir === 0 ? 1 : Math.min(3, Math.max(0.5, +(S.zoom + dir * 0.25).toFixed(2)));
    $$(".hoja").forEach((h) => (h.style.width = S.zoom * 100 + "%"));
    const b = $('[data-z="0"]'); if (b) b.textContent = Math.round(S.zoom * 100) + "%";
  }
  function alternarMarcas() {
    S.marcas = !S.marcas; $("#visor").classList.toggle("sin-marcas", !S.marcas); $("#btnMarcas").setAttribute("aria-pressed", S.marcas);
  }
  function siguienteDuda() {
    const ds = $$(".crit--revisar"); if (!ds.length) return avisar("No quedan dudas en esta prueba");
    const act = ds.findIndex((x) => x.classList.contains("activa")), t = ds[(act + 1) % ds.length], b = $("[data-ver]", t);
    if (b) b.click(); else { $$(".activa").forEach((x) => x.classList.remove("activa")); t.classList.add("activa"); }
    centrar(t, $("#cuerpo"));
  }

  document.addEventListener("click", (ev) => { if (ev.target.closest("#btnAyuda")) $("#ayuda").showModal(); });
  document.addEventListener("keydown", (ev) => {
    if (ev.target.matches("input, textarea, select") || ev.ctrlKey || ev.metaKey || ev.altKey || $("#ayuda").open) {
      if (ev.key === "Escape" && S.editando) { const cid = S.editando.cid; S.editando = null; repintar(cid); }
      return;
    }
    if (ev.key === "?") return $("#ayuda").showModal();
    if (!$(".mesa")) return;
    const k = ev.key.toLowerCase();
    if (k === "arrowright" || k === "j") mover(1);
    else if (k === "arrowleft" || k === "k") mover(-1);
    else if (k === "a") aprobar();
    else if (k === "n") siguienteDuda();
    else if (k === "m") alternarMarcas();
    else if (k === "t") { S.pestana = S.pestana === "criterios" ? "transcripcion" : "criterios"; pintarAlumno(); }
    else if (k === "+" || k === "=") zoom(1);
    else if (k === "-") zoom(-1);
    else if (k === "0") zoom(0);
    else if (k === "escape") { $$(".activa").forEach((x) => x.classList.remove("activa")); $("#visor").classList.remove("atenuar"); }
    else return;
    ev.preventDefault();
  });

  // ------------------------------------------------------------------ ruta
  async function ruta() {
    const p = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
    try {
      document.body.dataset.vista = p[0] === "e" && p[2] === "a" && p[3] ? "prueba" : "lista";
      if (p[0] === "e" && p[2] === "a" && p[3]) {
        await vistaAlumno(p[1], p[3]);
        if (p[4] === "c" && p[5]) {  // enlace directo a un criterio: #/e/<eval>/a/<alumno>/c/<criterio>
          const t = document.getElementById("c-" + p[5]), b = t && t.querySelector("[data-ver]");
          if (b) b.click();
          if (t) { t.classList.add("activa"); centrar(t, $("#cuerpo")); }
        }
      }
      else if (p[0] === "e" && p[1]) await vistaEvaluacion(p[1]);
      else await vistaInicio();
      document.title = (p[3] ? p[3] + " · " : "") + (p[1] ? p[1] + " · " : "") + "Revisor de correcciones";
    } catch (e) {
      main.innerHTML = `<section class="pagina"><div class="wrap"><div class="lista"><div class="vacio">${esc(e.message)}<br><br><a class="btn" href="#/">Volver a las evaluaciones</a></div></div></div></section>`;
    }
  }
  window.addEventListener("hashchange", ruta);
  ruta();
})();
