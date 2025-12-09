from flask import Flask, render_template, request, jsonify
from Laberinto import Maze
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "templates"))

app = Flask(
    __name__,
    template_folder=TEMPLATES_DIR,
    static_folder=TEMPLATES_DIR
)

laberinto = None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generar", methods=["POST"])
def generar():
    global laberinto
    datos = request.get_json()

    filas = int(datos.get("filas", 10))
    columnas = int(datos.get("columnas", 10))
    algoritmo = datos.get("algoritmo", "dfs")

    laberinto = Maze(filas, columnas)

    if algoritmo == "dfs":
        laberinto.generate_dfs()
    else:
        laberinto.generate_dfs()

    return jsonify({
        "rows": laberinto.rows,
        "cols": laberinto.cols,
        "walls": list(laberinto.walls)
    })


@app.route("/resolver", methods=["POST"])
def resolver():
    global laberinto
    datos = request.get_json()

    origen = tuple(datos.get("origen"))
    inicio = tuple(datos.get("inicio"))
    final = tuple(datos.get("final"))

    camino1 = laberinto.solve_bfs(origen, inicio)
    camino2 = laberinto.solve_bfs(inicio, final)

    camino_total = []
    if camino1:
        camino_total.extend(camino1)
    if camino2:
        camino_total.extend(camino2[1:])

    return jsonify({
        "camino_origen_inicio": camino1,
        "camino_inicio_final": camino2,
        "camino_total": camino_total
    })


if __name__ == "__main__":
    app.run(debug=True)
