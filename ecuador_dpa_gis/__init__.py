"""ecuador_dpa_gis — Librería estándar de Provincias y Cantones de Ecuador.

Flujo principal:
    from ecuador_dpa_gis import EcuadorGISClient

    gis = EcuadorGISClient(repo="angellluilema007/ecuador-dpa-gis")
    gis.listar_provincias()
    zona = gis.seleccionar_provincia("CHIMBORAZO")  # o "06"
    zona.provincia   # GeoDataFrame con el polígono de la provincia
    zona.cantones    # GeoDataFrame con los cantones de la provincia
"""

from .client import (
    EcuadorGISClient,
    ZonaTrabajo,
    cargar_cantones,
    cargar_provincias,
    obtener_manifest,
    seleccionar_provincia,
)

__version__ = "1.0.0"
__all__ = [
    "EcuadorGISClient",
    "ZonaTrabajo",
    "seleccionar_provincia",
    "cargar_provincias",
    "cargar_cantones",
    "obtener_manifest",
    "__version__",
]
