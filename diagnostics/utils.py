# diagnostics/utils.py

# Coordenadas aproximadas (Lat, Lon) de los centros de los municipios
# Fuente: Búsqueda manual. En un proyecto real, esto vendría de una base de datos más robusta.
MUNICIPIO_COORDINATES = {
    # Managua
    'managua': [12.1328, -86.2504],
    'ciudad_sandino': [12.1586, -86.3533],
    'el_crucero': [11.9869, -86.3094],
    'mateare': [12.2353, -86.4253],
    # Masaya
    'masaya': [11.9744, -86.0942],
    'catarina': [11.9131, -86.0739],
    'la_concepcion': [11.9333, -86.1833],
    'masatepe': [11.9167, -86.1500],
    # Y así sucesivamente para los demás...
}