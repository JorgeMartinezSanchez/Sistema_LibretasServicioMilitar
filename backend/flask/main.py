from flask import Flask, jsonify
from flasgger import Swagger
from .config import Config
from .extensions import db

app = Flask(__name__)
app.config.from_object(Config)
swagger = Swagger(app)
db.init_app(app)

if __name__ == '__main__':
    app.run(debug=True)
