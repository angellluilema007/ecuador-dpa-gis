"""Crea en QGIS el grupo Provincia con una opcion por cada provincia."""

from qgis.PyQt.QtWidgets import QMessageBox
from qgis.core import QgsProject, QgsVectorLayer


REPO = "angellluilema007/ecuador-dpa-gis"
BRANCH = "main"
BASE = f"/vsicurl/https://raw.githubusercontent.com/{REPO}/{BRANCH}/data"
GRUPO_NOMBRE = "Provincia"
GRUPO_MARCADOR = "ecuador_dpa_gis/province_selector"

PROVINCIAS = [
    ("01", "AZUAY"),
    ("02", "BOLÍVAR"),
    ("03", "CAÑAR"),
    ("04", "CARCHI"),
    ("05", "COTOPAXI"),
    ("06", "CHIMBORAZO"),
    ("07", "EL ORO"),
    ("08", "ESMERALDAS"),
    ("09", "GUAYAS"),
    ("10", "IMBABURA"),
    ("11", "LOJA"),
    ("12", "LOS RÍOS"),
    ("13", "MANABÍ"),
    ("14", "MORONA SANTIAGO"),
    ("15", "NAPO"),
    ("16", "PASTAZA"),
    ("17", "PICHINCHA"),
    ("18", "TUNGURAHUA"),
    ("19", "ZAMORA CHINCHIPE"),
    ("20", "GALÁPAGOS"),
    ("21", "SUCUMBÍOS"),
    ("22", "ORELLANA"),
    ("23", "SANTO DOMINGO DE LOS TSÁCHILAS"),
    ("24", "SANTA ELENA"),
]


def crear_selector_provincias():
    project = QgsProject.instance()
    root = project.layerTreeRoot()
    grupo_existente = root.findGroup(GRUPO_NOMBRE)

    if grupo_existente and grupo_existente.customProperty(GRUPO_MARCADOR) != 1:
        QMessageBox.warning(
            iface.mainWindow(),
            "Ecuador DPA GIS",
            "Ya existe un grupo llamado 'Provincia'. Renómbralo y vuelve a ejecutar el script.",
        )
        return

    capas = []
    for codigo, nombre in PROVINCIAS:
        filtro = f"\"DPA_PROVIN\" = '{codigo}'"
        provincia = QgsVectorLayer(
            f"{BASE}/provincias.fgb",
            f"{codigo} - {nombre} - Provincia",
            "ogr",
        )
        cantones = QgsVectorLayer(
            f"{BASE}/cantones.fgb",
            f"{codigo} - {nombre} - Cantones",
            "ogr",
        )

        if not provincia.isValid() or not cantones.isValid():
            QMessageBox.warning(
                iface.mainWindow(),
                "Ecuador DPA GIS",
                f"No se pudieron cargar las capas de {nombre} desde GitHub.",
            )
            return

        if not provincia.setSubsetString(filtro) or not cantones.setSubsetString(filtro):
            QMessageBox.warning(
                iface.mainWindow(),
                "Ecuador DPA GIS",
                f"No se pudieron filtrar las capas de {nombre}.",
            )
            return

        capas.append((codigo, nombre, provincia, cantones))

    if grupo_existente:
        for node in grupo_existente.findLayers():
            project.removeMapLayer(node.layerId())
        root.removeChildNode(grupo_existente)

    grupo_provincias = root.addGroup(GRUPO_NOMBRE)
    grupo_provincias.setCustomProperty(GRUPO_MARCADOR, 1)
    grupo_provincias.setExpanded(True)

    for codigo, nombre, provincia, cantones in capas:
        grupo = grupo_provincias.addGroup(f"{codigo} - {nombre}")
        grupo.setExpanded(False)
        project.addMapLayer(cantones, False)
        project.addMapLayer(provincia, False)
        grupo.addLayer(cantones)
        grupo.addLayer(provincia)

    indice_inicial = next(
        (index for index, (codigo, _, _, _) in enumerate(capas) if codigo == "06"),
        0,
    )
    grupo_provincias.setIsMutuallyExclusive(True, indice_inicial)
    grupo_provincias.children()[indice_inicial].setExpanded(True)
    iface.setActiveLayer(capas[indice_inicial][2])
    iface.zoomToActiveLayer()


crear_selector_provincias()
