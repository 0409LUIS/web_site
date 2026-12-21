import os
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from conexion import obtener_conexion

app = Flask(__name__)

# Configuración de la carpeta donde se guardarán las imágenes subidas
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Asegura que la carpeta static/uploads exista
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')#el / es la ruta principal de un proy flask
def inicio():
    return render_template("index.html")

#----------------
#    GET
#---------------

@app.route('/clientes')
def form_get():
    return render_template("formulario_get.html")



@app.route('/resultado', methods=['GET'])
def resultado():
    # Capturamos los datos desde la URL usando request.args
    nombre = request.args.get('nombre', 'No especificado')
    fecha = request.args.get('fecha', 'No especificada')
    estado_civil = request.args.get('estado_civil', 'No especificado')
    foto = request.args.get('foto', 'Sin archivo seleccionado')

    return render_template(
        'resultado_get.html',
        nombre=nombre,
        fecha=fecha,
        estado_civil=estado_civil,
        foto=foto
    )
#----------------
#    POST
#---------------

@app.route('/productos')
def form_post():
    return render_template("formulario_post.html")
    
@app.route('/resultado_post', methods=['POST'])
def resultado_post():
    # 1. Capturar datos de texto mediante request.form
    nombre = request.form.get('nombre', 'No especificado')
    fecha = request.form.get('fecha', 'No especificada')
    estado_civil = request.form.get('estado_civil', 'No especificado')

    # 2. Capturar y guardar el archivo de imagen mediante request.files
    archivo_foto = request.files.get('foto')
    nombre_archivo = None

    if archivo_foto and archivo_foto.filename != '':
        nombre_archivo = secure_filename(archivo_foto.filename)
        ruta_guardado = os.path.join(app.config['UPLOAD_FOLDER'], nombre_archivo)
        archivo_foto.save(ruta_guardado)

    return render_template(
        'resultado_post.html',
        nombre=nombre,
        fecha=fecha,
        estado_civil=estado_civil,
        foto=nombre_archivo
    )


if __name__ == '__main__':
    app.run(debug=True)