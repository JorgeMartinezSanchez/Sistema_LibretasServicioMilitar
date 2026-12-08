from flask import Flask, jsonify
from flasgger import Swagger

app = Flask(__name__)
swagger = Swagger(app)

@app.route('/saludo/<nombre>', methods=['GET'])
def saludar(nombre):
    """
    Endpoint de ejemplo que devuelve un saludo.
    ---
    parameters:
      - name: nombre
        in: path
        type: string
        required: true
        description: El nombre de la persona a saludar
    responses:
      200:
        description: Saludo generado exitosamente
    """
    return jsonify({"mensaje": f"Hola, {nombre}!"})

if __name__ == '__main__':
    app.run(debug=True)
