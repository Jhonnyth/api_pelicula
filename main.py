from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# 1. Configuración de la Base de Datos SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///peliculas.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 2. Modelo de la Tabla Película
class Pelicula(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    genero = db.Column(db.String(50), nullable=False)
    calificacion = db.Column(db.Float, nullable=False)

    # Convierte el objeto de la BD a un diccionario JSON
    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "genero": self.genero,
            "calificacion": self.calificacion
        }


# -------------------------------------------------------------
# RUTAS DE LA API REST (CRUD)
# -------------------------------------------------------------

# Ruta de Bienvenida
@app.route("/", methods=["GET"])
def home():
    return jsonify({"mensaje": "¡API de Películas funcionando correctamente!"}), 200


# 1. OBTENER TODAS LAS PELÍCULAS (GET)
@app.route("/peliculas", methods=["GET"])
def obtener_peliculas():
    peliculas = Pelicula.query.all()
    return jsonify([p.to_dict() for p in peliculas]), 200


# 2. OBTENER UNA PELÍCULA POR ID (GET)
@app.route("/peliculas/<int:id>", methods=["GET"])
def obtener_pelicula(id):
    pelicula = Pelicula.query.get_or_404(id)
    return jsonify(pelicula.to_dict()), 200


# 3. CREAR UNA NUEVA PELÍCULA (POST)
@app.route("/peliculas", methods=["POST"])
def crear_pelicula():
    datos = request.get_json()
    
    nueva_pelicula = Pelicula(
        titulo=datos.get('titulo'),
        genero=datos.get('genero'),
        calificacion=datos.get('calificacion')
    )
    
    db.session.add(nueva_pelicula)
    db.session.commit()
    
    return jsonify({
        "mensaje": "Película creada con éxito", 
        "pelicula": nueva_pelicula.to_dict()
    }), 201


# 4. ACTUALIZAR UNA PELÍCULA (PUT)
@app.route("/peliculas/<int:id>", methods=["PUT"])
def actualizar_pelicula(id):
    pelicula = Pelicula.query.get_or_404(id)
    datos = request.get_json()
    
    # Modifica solo los campos que envíe el usuario, si no envía uno mantiene el actual
    pelicula.titulo = datos.get('titulo', pelicula.titulo)
    pelicula.genero = datos.get('genero', pelicula.genero)
    pelicula.calificacion = datos.get('calificacion', pelicula.calificacion)
    
    db.session.commit()
    
    return jsonify({
        "mensaje": "Película actualizada con éxito", 
        "pelicula": pelicula.to_dict()
    }), 200


# 5. ELIMINAR UNA PELÍCULA (DELETE)
@app.route("/peliculas/<int:id>", methods=["DELETE"])
def eliminar_pelicula(id):
    pelicula = Pelicula.query.get_or_404(id)
    db.session.delete(pelicula)
    db.session.commit()
    
    return jsonify({"mensaje": "Película eliminada correctamente"}), 200


# -------------------------------------------------------------
# INICIALIZACIÓN DE LA APLICACIÓN
# -------------------------------------------------------------
if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # Crea automáticamente el archivo y las tablas si no existen
    app.run(debug=True)