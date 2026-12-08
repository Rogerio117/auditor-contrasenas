const NIVELES = {
  "muy débil":  { clase: "nivel-muy-debil",  pct: 10 },
  "débil":      { clase: "nivel-debil",      pct: 30 },
  "media":      { clase: "nivel-media",      pct: 55 },
  "fuerte":     { clase: "nivel-fuerte",     pct: 80 },
  "muy fuerte": { clase: "nivel-muy-fuerte", pct: 100 },
};

const $ = (id) => document.getElementById(id);

async function auditar(passwords, ruta = "/api/auditar") {
  const resp = await fetch(ruta, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ passwords: passwords }),
  });
  if (resp.status === 401) {
    window.location.href = "/login";      // sin sesión: manda a la pantalla de login
    throw new Error("Inicia sesión para auditar lotes.");
  }
  if (resp.status === 429) {
    throw new Error("Demasiadas peticiones. Espera un minuto.");
  }
  if (!resp.ok) {
    throw new Error("El servidor respondió con el código " + resp.status);
  }
  const datos = await resp.json();
  return datos.resultados;
}

function mostrarError(mensaje) {
  const caja = $("error");
  caja.textContent = mensaje;            // textContent nunca interpreta HTML (defensa contra XSS)
  caja.classList.toggle("d-none", !mensaje);
}

$("btn-ver").addEventListener("click", () => {
  const campo = $("password");
  const estaOculto = campo.type === "password";
  campo.type = estaOculto ? "text" : "password";
  $("btn-ver").textContent = estaOculto ? "Ocultar" : "Mostrar";
});

$("form-uno").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  mostrarError("");
  try {
    const resultados = await auditar([$("password").value]);
    const r = resultados[0];
    const info = NIVELES[r.nivel];

    $("nivel").textContent = r.nivel;
    $("nivel").className = "badge fs-6 " + info.clase;
    $("barra").style.width = info.pct + "%";
    $("barra").className = "progress-bar " + info.clase;
    $("entropia").textContent = r.entropia_bits + " bits";
    $("tiempo").textContent = r.tiempo_crackeo;
    $("filtrada").textContent = r.en_lista_filtrada
      ? "Sí: ya es conocida por los atacantes" : "No";

    const lista = $("patrones");
    lista.replaceChildren();
    const textos = r.patrones.length > 0 ? r.patrones : ["Ninguno"];
    for (const texto of textos) {
      const li = document.createElement("li");
      li.textContent = texto;
      lista.appendChild(li);
    }
    $("resultado").classList.remove("d-none");
  } catch (error) {
    mostrarError(error.message);
  }
});

$("form-lote").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  mostrarError("");
  const lineas = $("lote").value.split("\n")
    .map((linea) => linea.trim())
    .filter((linea) => linea.length > 0);
  if (lineas.length === 0) {
    mostrarError("Escribe al menos una contraseña.");
    return;
  }
  try {
    const resultados = await auditar(lineas, "/api/auditar-lote");
    const cuerpo = document.querySelector("#tabla-lote tbody");
    cuerpo.replaceChildren();
    const conteo = {};
    resultados.forEach((r, i) => {
      const fila = cuerpo.insertRow();
      const valores = [i + 1, r.longitud, r.entropia_bits,
        r.en_lista_filtrada ? "Sí" : "No", r.patrones.length, r.nivel];
      valores.forEach((valor) => { fila.insertCell().textContent = valor; });
      fila.cells[5].className = "fw-bold";
      conteo[r.nivel] = (conteo[r.nivel] || 0) + 1;
    });
    const partes = Object.entries(conteo).map(([nivel, cantidad]) => cantidad + " " + nivel);
    $("resumen").textContent = resultados.length + " contraseñas auditadas: " + partes.join(", ");
    $("tabla-lote").classList.remove("d-none");
  } catch (error) {
    mostrarError(error.message);
  }
});
