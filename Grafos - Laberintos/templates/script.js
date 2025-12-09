const canvas = document.getElementById("canvasLaberinto");
const ctx = canvas.getContext("2d");
const filasInput = document.getElementById("filas");
const columnasInput = document.getElementById("columnas");

const btnGenerarDFS = document.getElementById("btnGenerarDFS");
const btnInicio = document.getElementById("btnInicio");
const btnFinal = document.getElementById("btnFinal");
const btnOrigen = document.getElementById("btnOrigen");
const btnCalcular = document.getElementById("btnCalcular");
const listaCamino = document.getElementById("listaCamino");

let filas = 15, columnas = 15;
let celdaSize, laberinto;
let inicio = null, final = null, origen = null;
let caminoTotal = [];

function ajustarCanvas(rows, cols) {
  const minSize = Math.min(window.innerWidth * 0.55, window.innerHeight * 0.5);
  canvas.width = minSize;
  canvas.height = minSize;
  celdaSize = Math.min(canvas.width / cols, canvas.height / rows);
}

function dibujarLaberinto(data) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const rows = data.rows, cols = data.cols;
  ajustarCanvas(rows, cols);
  const walls = data.walls;

  ctx.fillStyle = "#121212";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.lineWidth = 2;
  ctx.strokeStyle = "#ffffff";

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const x = c * celdaSize;
      const y = r * celdaSize;

      if (walls.find(([a, b]) => a[0] === r && a[1] === c && b[0] === r && b[1] === c + 1))
        ctx.beginPath(), ctx.moveTo(x + celdaSize, y), ctx.lineTo(x + celdaSize, y + celdaSize), ctx.stroke();

      if (walls.find(([a, b]) => a[0] === r && a[1] === c && b[0] === r + 1 && b[1] === c))
        ctx.beginPath(), ctx.moveTo(x, y + celdaSize), ctx.lineTo(x + celdaSize, y + celdaSize), ctx.stroke();
    }
  }

  // puntos clave
  if (origen) {
    ctx.fillStyle = "#00ff00"; // verde origen
    ctx.fillRect(origen[1] * celdaSize, origen[0] * celdaSize, celdaSize, celdaSize);
  }
  if (inicio) {
    ctx.fillStyle = "#0000ff"; // azul inicio
    ctx.fillRect(inicio[1] * celdaSize, inicio[0] * celdaSize, celdaSize, celdaSize);
  }
  if (final) {
    ctx.fillStyle = "#ff0000"; // rojo final
    ctx.fillRect(final[1] * celdaSize, final[0] * celdaSize, celdaSize, celdaSize);
  }
}

btnGenerarDFS.onclick = async () => {
  filas = parseInt(filasInput.value);
  columnas = parseInt(columnasInput.value);
  const res = await fetch("/generar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ filas, columnas, algoritmo: "dfs" }),
  });
  const data = await res.json();
  laberinto = data;
  origen = inicio = final = null;
  listaCamino.innerHTML = "";
  dibujarLaberinto(data);
};

btnOrigen.onclick = () => {
  if (!laberinto) return;
  origen = [0, 0]; // esquina sup. izquierda
  dibujarLaberinto(laberinto);
};

btnInicio.onclick = () => {
  if (!laberinto) return;
  inicio = [3, 1]; // un poco más abajo del origen
  dibujarLaberinto(laberinto);
};

btnFinal.onclick = () => {
  if (!laberinto) return;
  final = [laberinto.rows - 1, laberinto.cols - 1];
  dibujarLaberinto(laberinto);
};

btnCalcular.onclick = async () => {
  if (!laberinto || !origen || !inicio || !final) {
    alert("Debes establecer ORIGEN, INICIO y FINAL.");
    return;
  }

  const res = await fetch("/resolver", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ algoritmo: "bfs", origen, inicio, final }),
  });

  const data = await res.json();
  caminoTotal = data.camino_total;
  dibujarLaberinto(laberinto);
  await animarCamino();  // se mantiene pintado
  mostrarLista(caminoTotal);
};

function mostrarLista(camino) {
  listaCamino.innerHTML = "";

  const liOrigen = document.createElement("li");
  liOrigen.innerHTML = `<span style="color:#00ff00;font-weight:bold">Origen:</span> (${origen[0]}, ${origen[1]})`;
  listaCamino.appendChild(liOrigen);

  const liInicio = document.createElement("li");
  liInicio.innerHTML = `<span style="color:#0000ff;font-weight:bold">Inicio:</span> (${inicio[0]}, ${inicio[1]})`;
  listaCamino.appendChild(liInicio);

  const liFinal = document.createElement("li");
  liFinal.innerHTML = `<span style="color:#ff0000;font-weight:bold">Final:</span> (${final[0]}, ${final[1]})`;
  listaCamino.appendChild(liFinal);

  camino.forEach((celda, i) => {
    const li = document.createElement("li");
    li.innerHTML = `<span style="color:#ffff00">${i + 1}.</span> (${celda[0]}, ${celda[1]})`;
    listaCamino.appendChild(li);
  });
}

async function animarCamino() {
  if (!caminoTotal) return;
  for (let i = 0; i < caminoTotal.length; i++) {
    const [r, c] = caminoTotal[i];
    ctx.fillStyle = "#ffff00"; // amarillo
    ctx.fillRect(c * celdaSize, r * celdaSize, celdaSize, celdaSize);
    await new Promise((res) => setTimeout(res, 35));
  }
  if (origen) {
    ctx.fillStyle = "#00ff00";
    ctx.fillRect(origen[1] * celdaSize, origen[0] * celdaSize, celdaSize, celdaSize);
  }
  if (inicio) {
    ctx.fillStyle = "#0000ff";
    ctx.fillRect(inicio[1] * celdaSize, inicio[0] * celdaSize, celdaSize, celdaSize);
  }
  if (final) {
    ctx.fillStyle = "#ff0000";
    ctx.fillRect(final[1] * celdaSize, final[0] * celdaSize, celdaSize, celdaSize);
  }
}
