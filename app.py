import streamlit as st
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
from datetime import datetime

# ==================================================
# CONFIGURACIÓN DE LA PÁGINA
# ==================================================

st.set_page_config(
    page_title="Biblioteca403",
    page_icon="📚",
    layout="wide"
)

# ==================================================
# CONEXIÓN MONGODB
# ==================================================

URI = "mongodb+srv://Diegomayo403:manchitas403@cluster0.yp5syut.mongodb.net/?appName=Cluster0"

@st.cache_resource
def init_connection():
    return MongoClient(URI)

cliente = init_connection()

db = cliente["biblioteca403"]

libros = db["libros"]
usuarios = db["usuarios"]
prestamos = db["prestamos"]

# ==================================================
# ESTILOS
# ==================================================

st.markdown("""
<style>

#MainMenu{
    visibility:hidden;
}

footer{
    visibility:hidden;
}

header{
    visibility:hidden;
}

h1{
    text-align:center;
    color:#5D4037;
}

h2{
    text-align:center;
    color:#6D4C41;
}

h3{
    text-align:center;
    color:#795548;
}

.stButton button{
    width:100%;
    border-radius:12px;
    background-color:#6D4C41;
    color:white;
    border:none;
    font-weight:bold;
}

.stMetric{
    text-align:center;
}

section[data-testid="stSidebar"]{
    background:linear-gradient(
        180deg,
        #3E2723,
        #6D4C41
    );
}

section[data-testid="stSidebar"] *{
    color:white !important;
}

.hero{
    width:100%;
    height:420px;
    overflow:hidden;
    border-radius:25px;
    margin-bottom:20px;
    box-shadow:0px 8px 25px rgba(0,0,0,0.25);
}

.hero img{
    width:100%;
    height:100%;
    object-fit:cover;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.image(
        "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=1200",
        width=220
    )

    st.markdown(
        """
        <div style="text-align:center">
            <h2>📚 Biblioteca403</h2>
            <p>Sistema Profesional de Gestión Bibliotecaria</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    opcion = st.radio(
        "📌 Navegación",
        [
            "🏠 Dashboard",
            "📚 Libros",
            "👤 Usuarios",
            "📖 Préstamos"
        ]
    )

# ==================================================
# FUNCIÓN BANNER
# ==================================================

def mostrar_banner():

    st.markdown(
        """
        <div class="hero">

        <img src="https://images.unsplash.com/photo-1507842217343-583bb7270b66?auto=format&fit=crop&w=2000&q=100">

        </div>
        """,
        unsafe_allow_html=True
    )

# ==================================================
# DASHBOARD
# ==================================================

if opcion == "🏠 Dashboard":

    mostrar_banner()

    st.title("📚 Biblioteca403 Dashboard")

    total_libros = libros.count_documents({})
    total_usuarios = usuarios.count_documents({})
    total_prestamos = prestamos.count_documents({})

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "📚 Libros",
            total_libros
        )

    with c2:
        st.metric(
            "👤 Usuarios",
            total_usuarios
        )

    with c3:
        st.metric(
            "📖 Préstamos",
            total_prestamos
        )

    st.divider()

    datos = pd.DataFrame(
        {
            "Categoría":[
                "Libros",
                "Usuarios",
                "Préstamos"
            ],
            "Cantidad":[
                total_libros,
                total_usuarios,
                total_prestamos
            ]
        }
    )

    fig_bar = px.bar(
        datos,
        x="Categoría",
        y="Cantidad",
        text="Cantidad",
        title="Estadísticas Generales"
    )

    fig_bar.update_layout(
        height=500
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_pie = px.pie(
            datos,
            names="Categoría",
            values="Cantidad",
            title="Distribución General"
        )

        st.plotly_chart(
            fig_pie,
            use_container_width=True
        )

    with col2:

        fig_line = px.line(
            datos,
            x="Categoría",
            y="Cantidad",
            markers=True,
            title="Comparación General"
        )

        st.plotly_chart(
            fig_line,
            use_container_width=True
        )
# ==================================================
# LIBROS
# ==================================================

elif opcion == "📚 Libros":

    mostrar_banner()

    st.title("📚 Gestión de Libros")

    documentos_libros = list(libros.find())

    if documentos_libros:

        df_graf = pd.DataFrame(documentos_libros)

        if "categoria" in df_graf.columns:

            categorias = (
                df_graf["categoria"]
                .value_counts()
                .reset_index()
            )

            categorias.columns = [
                "Categoría",
                "Cantidad"
            ]

            fig_categoria = px.bar(
                categorias,
                x="Categoría",
                y="Cantidad",
                text="Cantidad",
                title="Libros por Categoría"
            )

            st.plotly_chart(
                fig_categoria,
                use_container_width=True
            )

    tab_ver, tab_agregar, tab_eliminar = st.tabs(
        [
            "🔍 Ver",
            "➕ Agregar",
            "❌ Eliminar"
        ]
    )

    # ==========================================
    # VER LIBROS
    # ==========================================

    with tab_ver:

        st.subheader("Listado de Libros")

        documentos = list(
            libros.find()
        )

        if documentos:

            buscar = st.text_input(
                "🔍 Buscar Libro"
            )

            df = pd.DataFrame(
                documentos
            )

            if buscar:

                df = df[
                    df.astype(str)
                    .apply(
                        lambda fila:
                        fila.str.contains(
                            buscar,
                            case=False
                        ).any(),
                        axis=1
                    )
                ]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No existen libros registrados."
            )

    # ==========================================
    # AGREGAR LIBRO
    # ==========================================

    with tab_agregar:

        st.subheader(
            "Agregar Libro"
        )

        with st.form(
            "form_libro"
        ):

            libro_id = st.number_input(
                "ID",
                min_value=1,
                step=1
            )

            titulo = st.text_input(
                "Título"
            )

            autor = st.text_input(
                "Autor"
            )

            categoria = st.text_input(
                "Categoría"
            )

            anio = st.number_input(
                "Año de publicación",
                min_value=1000,
                max_value=2100,
                step=1
            )

            editorial = st.text_input(
                "Editorial"
            )

            stock = st.number_input(
                "Stock",
                min_value=0,
                step=1
            )

            idioma = st.text_input(
                "Idioma"
            )

            disponible = st.checkbox(
                "Disponible",
                value=True
            )

            guardar = st.form_submit_button(
                "Guardar Libro"
            )

            if guardar:

                if libros.find_one(
                    {
                        "_id":
                        int(libro_id)
                    }
                ):

                    st.error(
                        "Ya existe un libro con ese ID."
                    )

                else:

                    documento = {

                        "_id":
                        int(libro_id),

                        "titulo":
                        titulo,

                        "autor":
                        autor,

                        "categoria":
                        categoria,

                        "anio_publicacion":
                        int(anio),

                        "editorial":
                        editorial,

                        "stock":
                        int(stock),

                        "idioma":
                        idioma,

                        "disponible":
                        disponible
                    }

                    try:

                        libros.insert_one(
                            documento
                        )

                        st.success(
                            "Libro agregado correctamente."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            str(e)
                        )

    # ==========================================
    # ELIMINAR LIBRO
    # ==========================================

    with tab_eliminar:

        st.subheader(
            "Eliminar Libro"
        )

        documentos = list(
            libros.find()
        )

        if documentos:

            opciones = {

                f"{doc['_id']} - {doc['titulo']}":
                doc["_id"]

                for doc in documentos
            }

            seleccionado = st.selectbox(
                "Selecciona un libro",
                list(
                    opciones.keys()
                )
            )

            if st.button(
                "Eliminar Libro"
            ):

                libros.delete_one(
                    {
                        "_id":
                        opciones[
                            seleccionado
                        ]
                    }
                )

                st.success(
                    "Libro eliminado correctamente."
                )

                st.rerun()

        else:

            st.warning(
                "No hay libros registrados."
            )
# ==================================================
# USUARIOS
# ==================================================

elif opcion == "👤 Usuarios":

    mostrar_banner()

    st.title("👤 Gestión de Usuarios")

    documentos_usuarios = list(
        usuarios.find()
    )

    if documentos_usuarios:

        df_graf = pd.DataFrame(
            documentos_usuarios
        )

        if "tipo_usuario" in df_graf.columns:

            tipos = (
                df_graf["tipo_usuario"]
                .value_counts()
                .reset_index()
            )

            tipos.columns = [
                "Tipo",
                "Cantidad"
            ]

            fig_usuarios = px.pie(
                tipos,
                names="Tipo",
                values="Cantidad",
                title="Distribución de Usuarios"
            )

            st.plotly_chart(
                fig_usuarios,
                use_container_width=True
            )

    tab_ver, tab_agregar, tab_eliminar = st.tabs(
        [
            "🔍 Ver",
            "➕ Agregar",
            "❌ Eliminar"
        ]
    )

    # ==========================================
    # VER USUARIOS
    # ==========================================

    with tab_ver:

        st.subheader(
            "Listado de Usuarios"
        )

        documentos = list(
            usuarios.find()
        )

        if documentos:

            buscar = st.text_input(
                "🔍 Buscar Usuario"
            )

            df = pd.DataFrame(
                documentos
            )

            if buscar:

                df = df[
                    df.astype(str)
                    .apply(
                        lambda fila:
                        fila.str.contains(
                            buscar,
                            case=False
                        ).any(),
                        axis=1
                    )
                ]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No existen usuarios registrados."
            )

    # ==========================================
    # AGREGAR USUARIO
    # ==========================================

    with tab_agregar:

        st.subheader(
            "Agregar Usuario"
        )

        with st.form(
            "form_usuario"
        ):

            usuario_id = st.number_input(
                "ID",
                min_value=1,
                step=1
            )

            nombre = st.text_input(
                "Nombre"
            )

            edad = st.number_input(
                "Edad",
                min_value=1,
                max_value=120
            )

            correo = st.text_input(
                "Correo"
            )

            telefono = st.text_input(
                "Teléfono"
            )

            direccion = st.text_input(
                "Dirección"
            )

            fecha_registro = st.date_input(
                "Fecha de Registro"
            )

            activo = st.checkbox(
                "Activo",
                value=True
            )

            tipo_usuario = st.selectbox(
                "Tipo de Usuario",
                [
                    "estudiante",
                    "docente",
                    "administrativo"
                ]
            )

            guardar = st.form_submit_button(
                "Guardar Usuario"
            )

            if guardar:

                if usuarios.find_one(
                    {
                        "_id":
                        int(usuario_id)
                    }
                ):

                    st.error(
                        "Ya existe un usuario con ese ID."
                    )

                else:

                    documento = {

                        "_id":
                        int(usuario_id),

                        "nombre":
                        nombre,

                        "edad":
                        int(edad),

                        "correo":
                        correo,

                        "telefono":
                        telefono,

                        "direccion":
                        direccion,

                        "fecha_registro":
                        str(fecha_registro),

                        "activo":
                        activo,

                        "tipo_usuario":
                        tipo_usuario
                    }

                    try:

                        usuarios.insert_one(
                            documento
                        )

                        st.success(
                            "Usuario agregado correctamente."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            str(e)
                        )

    # ==========================================
    # ELIMINAR USUARIO
    # ==========================================

    with tab_eliminar:

        st.subheader(
            "Eliminar Usuario"
        )

        documentos = list(
            usuarios.find()
        )

        if documentos:

            opciones = {

                f"{doc['_id']} - {doc['nombre']}":
                doc["_id"]

                for doc in documentos
            }

            seleccionado = st.selectbox(
                "Selecciona un usuario",
                list(
                    opciones.keys()
                )
            )

            if st.button(
                "Eliminar Usuario"
            ):

                usuarios.delete_one(
                    {
                        "_id":
                        opciones[
                            seleccionado
                        ]
                    }
                )

                st.success(
                    "Usuario eliminado correctamente."
                )

                st.rerun()

        else:

            st.warning(
                "No existen usuarios registrados."
            )
# ==================================================
# PRESTAMOS
# ==================================================

elif opcion == "📖 Préstamos":

    mostrar_banner()

    st.title("📖 Gestión de Préstamos")

    documentos_prestamos = list(
        prestamos.find()
    )

    if documentos_prestamos:

        df_graf = pd.DataFrame(
            documentos_prestamos
        )

        if "estado" in df_graf.columns:

            estados = (
                df_graf["estado"]
                .value_counts()
                .reset_index()
            )

            estados.columns = [
                "Estado",
                "Cantidad"
            ]

            fig_estado = px.bar(
                estados,
                x="Estado",
                y="Cantidad",
                text="Cantidad",
                title="Estado de los Préstamos"
            )

            st.plotly_chart(
                fig_estado,
                use_container_width=True
            )

    tab_ver, tab_agregar, tab_eliminar = st.tabs(
        [
            "🔍 Ver",
            "➕ Agregar",
            "❌ Eliminar"
        ]
    )

    # ==========================================
    # VER PRESTAMOS
    # ==========================================

    with tab_ver:

        st.subheader(
            "Listado de Préstamos"
        )

        documentos = list(
            prestamos.find()
        )

        if documentos:

            buscar = st.text_input(
                "🔍 Buscar Préstamo"
            )

            df = pd.DataFrame(
                documentos
            )

            if buscar:

                df = df[
                    df.astype(str)
                    .apply(
                        lambda fila:
                        fila.str.contains(
                            buscar,
                            case=False
                        ).any(),
                        axis=1
                    )
                ]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.warning(
                "No existen préstamos registrados."
            )

    # ==========================================
    # AGREGAR PRESTAMO
    # ==========================================

    with tab_agregar:

        st.subheader(
            "Registrar Préstamo"
        )

        lista_usuarios = list(
            usuarios.find()
        )

        lista_libros = list(
            libros.find()
        )

        if lista_usuarios and lista_libros:

            with st.form(
                "form_prestamo"
            ):

                prestamo_id = st.number_input(
                    "ID",
                    min_value=1,
                    step=1
                )

                usuario = st.selectbox(
                    "Usuario",
                    [
                        f"{u['_id']} - {u['nombre']}"
                        for u in lista_usuarios
                    ]
                )

                libro = st.selectbox(
                    "Libro",
                    [
                        f"{l['_id']} - {l['titulo']}"
                        for l in lista_libros
                    ]
                )

                fecha_prestamo = st.date_input(
                    "Fecha de préstamo"
                )

                fecha_devolucion = st.date_input(
                    "Fecha de devolución"
                )

                dias_prestamo = st.number_input(
                    "Días de préstamo",
                    min_value=1,
                    step=1
                )

                estado = st.selectbox(
                    "Estado",
                    [
                        "activo",
                        "devuelto"
                    ]
                )

                multa = st.number_input(
                    "Multa",
                    min_value=0.0,
                    step=1.0
                )

                metodo = st.selectbox(
                    "Método",
                    [
                        "presencial",
                        "online"
                    ]
                )

                guardar = st.form_submit_button(
                    "Guardar Préstamo"
                )

                if guardar:

                    if prestamos.find_one(
                        {
                            "_id":
                            int(prestamo_id)
                        }
                    ):

                        st.error(
                            "Ya existe un préstamo con ese ID."
                        )

                    else:

                        documento = {

                            "_id":
                            int(prestamo_id),

                            "usuario_id":
                            int(
                                usuario.split(
                                    " - "
                                )[0]
                            ),

                            "libro_id":
                            int(
                                libro.split(
                                    " - "
                                )[0]
                            ),

                            "fecha_prestamo":
                            str(fecha_prestamo),

                            "fecha_devolucion":
                            str(fecha_devolucion),

                            "dias_prestamo":
                            int(dias_prestamo),

                            "estado":
                            estado,

                            "multa":
                            float(multa),

                            "metodo_prestamo":
                            metodo
                        }

                        try:

                            prestamos.insert_one(
                                documento
                            )

                            st.success(
                                "Préstamo registrado correctamente."
                            )

                            st.rerun()

                        except Exception as e:

                            st.error(
                                str(e)
                            )

        else:

            st.warning(
                "Debes registrar usuarios y libros primero."
            )

    # ==========================================
    # ELIMINAR PRESTAMO
    # ==========================================

    with tab_eliminar:

        st.subheader(
            "Eliminar Préstamo"
        )

        documentos = list(
            prestamos.find()
        )

        if documentos:

            opciones = {

                f"{doc['_id']} - Usuario {doc['usuario_id']}":
                doc["_id"]

                for doc in documentos
            }

            seleccionado = st.selectbox(
                "Selecciona un préstamo",
                list(
                    opciones.keys()
                )
            )

            if st.button(
                "Eliminar Préstamo"
            ):

                prestamos.delete_one(
                    {
                        "_id":
                        opciones[
                            seleccionado
                        ]
                    }
                )

                st.success(
                    "Préstamo eliminado correctamente."
                )

                st.rerun()

        else:

            st.warning(
                "No existen préstamos registrados."
            )

# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <hr>

    <div style='text-align:center'>

    <h4>
    📚 Biblioteca403 © 2026
    </h4>

    <p>
    Sistema Profesional de Gestión Bibliotecaria
    </p>

    </div>
    """,
    unsafe_allow_html=True
)
