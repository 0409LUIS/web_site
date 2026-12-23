
import os
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from conexion import obtener_conexion

app = Flask(__name__)

# Configuración de la carpeta para guardar imágenes
UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Crear la carpeta si no existe
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


#----------------
# PÁGINA PRINCIPAL
#----------------

@app.route('/')
def inicio():
    return render_template("index.html")


#----------------
# MÓDULO CLIENTES
#----------------

@app.route('/clientes')
def form_get():
    return render_template("clientes.html")


@app.route('/resultado', methods=['GET'])
def resultado():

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
# MÓDULO PRODUCTOS
#----------------

@app.route('/productos')
def form_post():
    return render_template("productos.html")


@app.route('/resultado_post', methods=['POST'])
def resultado_post():

    # Capturar los datos del formulario
    nombre = request.form.get('nombre', '').strip()
    descripcion = request.form.get('descripcion', '').strip()
    precio = request.form.get('precio', '')
    stock = request.form.get('stock', '')
    categoria = request.form.get('categoria', '').strip()

    # Capturar la imagen del producto
    archivo_imagen = request.files.get('imagen')

    nombre_archivo = None
    ruta_guardado = None
    conexion = None
    cursor = None

    # Validar el nombre del producto
    if not nombre or len(nombre) > 120:
        return render_template(
            'productos.html',
            error="Ingrese un nombre válido para el producto."
        )

    # Validar precio, stock y longitud de los campos
    try:

        precio = Decimal(precio)
        stock = int(stock)

        if (
            not precio.is_finite()
            or precio < 0
            or precio > Decimal("99999999.99")
            or precio != precio.quantize(Decimal("0.01"))
            or stock < 0
            or stock > 2147483647
            or len(categoria) > 80
            or len(descripcion.encode("utf-8")) > 65535
        ):
            raise ValueError

    except (ValueError, InvalidOperation):

        return render_template(
            'productos.html',
            error="Verifique el precio, stock y los datos ingresados."
        )

    try:

        # Guardar la imagen si fue seleccionada
        if archivo_imagen and archivo_imagen.filename:

            nombre_seguro = secure_filename(
                archivo_imagen.filename
            )

            extension = os.path.splitext(
                nombre_seguro
            )[1].lower()

            extensiones_permitidas = {
                '.jpg', '.jpeg', '.png', '.webp'
            }

            if extension not in extensiones_permitidas:

                return render_template(
                    'productos.html',
                    error="El formato de la imagen no está permitido."
                )

            # Generar un nombre único para la imagen
            nombre_archivo = uuid4().hex + extension

            ruta_guardado = os.path.join(
                app.config['UPLOAD_FOLDER'],
                nombre_archivo
            )

            archivo_imagen.save(ruta_guardado)

        # Establecer conexión con MySQL
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # Consulta SQL para registrar el producto
        sql = """
            INSERT INTO productos
            (nombre, descripcion, precio, stock, categoria, imagen)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        # Valores que se guardarán en la base de datos
        valores = (
            nombre,
            descripcion or None,
            precio,
            stock,
            categoria or None,
            nombre_archivo
        )

        # Ejecutar la consulta
        cursor.execute(sql, valores)

        # Confirmar el registro
        conexion.commit()

    except Exception:

        # Cancelar la operación si ocurre un error
        if conexion:
            conexion.rollback()

        # Eliminar la imagen si el registro falla
        if ruta_guardado and os.path.exists(ruta_guardado):
            os.remove(ruta_guardado)

        app.logger.exception("Error al registrar producto")

        return render_template(
            'productos.html',
            error="No se pudo registrar el producto. Intente nuevamente."
        )

    finally:

        # Cerrar el cursor y la conexión
        if cursor:
            cursor.close()

        if conexion:
            conexion.close()

    # Mostrar mensaje de registro exitoso
    return render_template(
        'productos.html',
        mensaje="Producto registrado correctamente."
    )


#----------------
# EJECUTAR FLASK
#----------------

if __name__ == '__main__':
    app.run(debug=True)
