# app.py
from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from ABB import ArbolBinario
from AVL import ArbolAVL
from MVIAS import ArbolBinarioMVias

app = Flask(__name__)
app.secret_key = "arboles_secret_key"

arbol_abb = ArbolBinario()
arbol_avl = ArbolAVL()
arbol_mvias = ArbolBinarioMVias(m=5)

def get_arbol_actual():
    tipo = session.get("tipo_arbol", "abb")
    if tipo == "avl":
        return arbol_avl, "avl"
    elif tipo == "mvias":
        return arbol_mvias, "mvias"
    return arbol_abb, "abb"

@app.route('/style.css')
def style_css():
    return send_from_directory('templates', 'style.css')

@app.route("/")
def index():
    arbol, tipo = get_arbol_actual()
    return render_template(
        "index.html",
        tipo_arbol=tipo,
        estructura_visual=arbol.ObtenerEstructuraVisual(),
        cantidad=arbol.cantidad(),
        altura=arbol.altura(),
        cantidad_espejo=(arbol.contar_nodos_espejo() if tipo == "abb" else 0),
    )

@app.route("/cambiar_tipo", methods=["POST"])
def cambiar_tipo():
    session["tipo_arbol"] = request.form.get("tipo_arbol")
    return redirect(url_for("index"))

@app.route("/insertar", methods=["POST"])
def insertar():
    valor = request.form.get("valor", type=int)
    arbol, _ = get_arbol_actual()
    arbol.insertar(valor)
    return redirect(url_for("index"))

@app.route("/eliminar", methods=["POST"])
def eliminar():
    valor = request.form.get("valor", type=int)
    arbol, _ = get_arbol_actual()
    if hasattr(arbol, "eliminar"):
        arbol.eliminar(valor)
    return redirect(url_for("index"))

@app.route("/buscar", methods=["POST"])
def buscar():
    valor = request.form.get("valor", type=int)
    arbol, tipo = get_arbol_actual()
    encontrado = arbol.buscar_x_recursivo(valor) if tipo != "mvias" else arbol.buscar(valor)
    mensaje = f"El valor {valor} SÍ está en el árbol." if encontrado else f"El valor {valor} NO se encuentra."
    return render_template(
        "index.html",
        tipo_arbol=tipo,
        estructura_visual=arbol.ObtenerEstructuraVisual(),
        cantidad=arbol.cantidad(),
        altura=arbol.altura(),
        cantidad_espejo=(arbol.contar_nodos_espejo() if tipo == "abb" else 0),
        mensaje=mensaje,
    )

@app.route("/espejo", methods=["POST"])
def espejo():
    arbol, tipo = get_arbol_actual()
    if tipo != "abb":
        return render_template(
            "index.html",
            tipo_arbol=tipo,
            estructura_visual=arbol.ObtenerEstructuraVisual(),
            cantidad=arbol.cantidad(),
            altura=arbol.altura(),
            cantidad_espejo=0,
            mensaje="El espejo solo aplica para el ABB."
        )

    espejo_arbol = arbol.crear_espejo()
    estructura_original = arbol.ObtenerEstructuraVisual()
    estructura_espejo = espejo_arbol.ObtenerEstructuraVisual()
    cantidad_espejo = arbol.contar_nodos_espejo()

    return render_template(
        "index.html",
        tipo_arbol=tipo,
        estructura_visual=estructura_original,
        estructura_espejo=estructura_espejo,
        cantidad=arbol.cantidad(),
        altura=arbol.altura(),
        cantidad_espejo=cantidad_espejo,
        mensaje=f"Nodos espejo: {cantidad_espejo}",
    )

@app.route("/limpiar", methods=["POST"])
def limpiar():
    arbol, _ = get_arbol_actual()
    if hasattr(arbol, "limpiar_arbol"):
        arbol.limpiar_arbol()
    else:
        arbol.limpiar()
    return redirect(url_for("index"))

@app.route("/ejemplo", methods=["POST"])
def ejemplo():
    arbol, _ = get_arbol_actual()
    if hasattr(arbol, "limpiar_arbol"):
        arbol.limpiar_arbol()
    else:
        arbol.limpiar()
    for v in [100, 90, 120, 80, 85, 135, 140]:
        arbol.insertar(v)
    return redirect(url_for("index"))

@app.route("/recorridos", methods=["POST"])
def recorridos():
    arbol, tipo = get_arbol_actual()
    return render_template(
        "index.html",
        tipo_arbol=tipo,
        estructura_visual=arbol.ObtenerEstructuraVisual(),
        cantidad=arbol.cantidad(),
        altura=arbol.altura(),
        cantidad_espejo=(arbol.contar_nodos_espejo() if tipo == "abb" else 0),
        mostrar_recorridos=True,
        inorden=arbol.inorden(),
        preorden=arbol.preorden(),
        postorden=arbol.postorden(),
    )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
