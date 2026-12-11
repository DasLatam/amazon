#!/usr/bin/env python3
"""Puerto 8089: sólo redirige a la publicación oficial, https://daslatam.github.io/amazon/.

Todo lo de Zriceros se lee en un único lugar. El puerto queda para que los enlaces viejos sigan andando.
"""
import sys
from urllib.parse import quote

from flask import Flask, redirect

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8089
SITIO = "https://daslatam.github.io/amazon/"
app = Flask(__name__)


@app.route("/")
@app.route("/<path:name>")
def al_sitio(name=""):
    return redirect(SITIO + quote(name), code=302)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
