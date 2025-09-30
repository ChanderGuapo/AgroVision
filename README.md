#  AgroVision

AgroVision es una aplicación web diseñada como un **asistente fitosanitario digital** para productores agrícolas. Permite a los usuarios obtener un diagnóstico rápido de plagas y enfermedades subiendo una simple foto de su cultivo.

---

##  Características

*   **Diagnóstico por Imagen:** Utiliza la IA de **Google Gemini** para identificar problemas en los cultivos.
*   **Sistema de Roles:** Permisos diferenciados para **Productores, Técnicos y Estudiantes**.
*   **Formularios Dinámicos:** Carga de municipios dependiente del departamento seleccionado mediante **HTMX**.
*   **Contribución de Usuarios:** Los productores pueden reportar plagas manualmente con su **ubicación GPS**.
*   **Dashboard de Métricas (Admin):** Panel para administradores con estadísticas, un gráfico del **Top 5 de Plagas** y un **mapa interactivo de incidencias** con Leaflet.js.

---

## ️ Tecnologías Utilizadas

*   **Backend:** Python, Django
*   **Frontend:** Plantillas de Django, HTMX, CSS3, JavaScript
*   **Base de Datos:** SQLite (para desarrollo)
*   **IA:** Google Gemini API
*   **Librerías Adicionales:** Leaflet.js, Chart.js

---

## ⚙ Cómo Ejecutar el Proyecto Localmente

### 1. Prerrequisitos

*   Python 3.10+
*   Git

### 2. Pasos de Instalación

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/agrovision.git
    cd agrovision
    ```

2.  **Crear y activar entorno virtual:**
    ```bash
    # Windows
    python -m venv venv
    .\venv\Scripts\activate
    
    # macOS / Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Instalar dependencias:**
    ```bash
    # (Asegúrate de tener un archivo requirements.txt)
    pip install -r requirements.txt
    ```

4.  **Configurar variables de entorno:**
    -   Crea un archivo `.env` en la raíz del proyecto.
    -   Añade tu clave de la API: `GEMINI_API_KEY=TU_API_KEY_AQUI`

5.  **Preparar la base de datos:**
    ```bash
    python manage.py migrate
    ```

6.  **Crear un superusuario:**
    ```bash
    python manage.py createsuperuser
    ```

7.  **Iniciar el servidor:**
    ```bash
    python manage.py runserver
    ```

    La aplicación estará disponible en `http://127.0.0.1:8000/`.

---

## 📖 Uso Básico

1.  **Iniciar sesión** en el panel de Admin (`/admin/`).
2.  Ir a la sección `Diagnostics > Enfermedades` y **añadir algunas plagas/enfermedades**.
3.  **Registrar** una cuenta de usuario normal desde la página principal.
4.  **Realizar un diagnóstico** para generar datos.
5.  **Explorar** el dashboard y el portal de métricas (como admin).