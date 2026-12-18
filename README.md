# Librería Estándar de Provincias y Cantones de Ecuador

Paquete liviano listo para **GitHub** que permite **escoger la provincia que vas a trabajar** y cargarla tanto en tu **app de escritorio (Python)** como en **QGIS en línea**, sin descargar bases pesadas.

- **Cobertura:** **24 provincias** y **221 cantones** de Ecuador (`EPSG:4326`).
- **Esquema homologado INEC:** `DPA_PROVIN`, `DPA_DESPRO`, `DPA_CANTON`, `DPA_DESCAN`, `REGION`, `AREA_KM2` + cifras censales MGN26 (`POB_MGN26`, `VIV_MGN26`, `CENT_POB`, `NUM_PARROQ`, `DENS_KM2`).

---

## 1. Estructura limpia del repositorio

```text
dpa_ecuador/
├── data/
│   ├── provincias.fgb                          # 2.43 MB (24 provincias)
│   └── cantones.fgb                            # 6.55 MB (221 cantones)
├── ecuador_dpa_gis/                            # Librería Python (online + caché offline)
│   ├── __init__.py
│   └── client.py
├── qgis/
│   ├── Ecuador_Provincias_Cantones_Online.qlr  # Carga todo Ecuador en 1 clic
│   └── cargar_provincia_qgis.py                # Menú desplegable en QGIS para escoger 1 provincia
├── manifest.json                               # Catálogo con versión y SHA-256
├── pyproject.toml                              # Instalable vía pip desde GitHub
├── LICENSE                                     # Licencia MIT
├── POLITICAS_DE_USO.md                         # Políticas de uso y atribución
├── .gitignore
└── README.md
```

---

## 2. Subir a GitHub

```bash
cd "10.- ecuador-dpa-gis/dpa_ecuador"
git init
git add .
git commit -m "v1.0.0: Librería estándar Provincias y Cantones Ecuador"
git branch -M main
git remote add origin https://github.com/angellluilema007/ecuador-dpa-gis.git
git push -u origin main
```

*(Los archivos QGIS ya están configurados para `angellluilema007/ecuador-dpa-gis`).*

---

## 3. Usar en tu App de Escritorio

```bash
pip install "git+https://github.com/angellluilema007/ecuador-dpa-gis.git"
```

```python
from ecuador_dpa_gis import EcuadorGISClient

gis = EcuadorGISClient(repo="angellluilema007/ecuador-dpa-gis")

# 1. Ver las 24 provincias disponibles
print(gis.listar_provincias())

# 2. Escoger la provincia a trabajar (acepta nombre sin tildes o código DPA "06")
zona = gis.seleccionar_provincia("Chimborazo", crs=32717)

print(zona.resumen())           # Población, viviendas, cantones, área
print(zona.listar_cantones())   # Los 10 cantones de Chimborazo

# 3. Usar las geometrías directamente en tu app
gdf_prov = zona.provincia
gdf_cant = zona.cantones

# 4. (Opcional) Guardar solo esa provincia en un .gpkg local para QGIS
zona.guardar_gpkg("chimborazo_trabajo.gpkg")
```

---

## 4. Usar en QGIS (escoger provincia en línea)

- **Conectar QGIS directamente a los datos en GitHub:** Descarga solo [Ecuador_Provincia_Selector_Online.qlr](https://github.com/angellluilema007/ecuador-dpa-gis/blob/main/qgis/Ecuador_Provincia_Selector_Online.qlr) y ábrelo o arrástralo a QGIS. El archivo QLR contiene la configuración de las capas; los datos `.fgb` se leen en línea desde GitHub. En el panel de capas expande `Provincia` y activa la provincia que quieras. Chimborazo aparece seleccionada al abrir.
- **Alternativa con script:** Si prefieres crear el grupo desde el proyecto abierto, clona o descarga este repositorio. En QGIS abre la Consola de Python (`Ctrl+Alt+P`) y ejecuta el script local con este comando, sustituyendo la ruta por la carpeta donde guardaste el repositorio:

  ```python
  exec(open(r"C:\ruta\a\dpa_ecuador\qgis\cargar_provincia_qgis.py", encoding="utf-8").read())
  ```

  Se crea el grupo `Provincia` con una opción por cada provincia. Sus capas de provincia y cantones también se leen desde GitHub.
- **Cargar todo Ecuador:** Abre [Ecuador_Provincias_Cantones_Online.qlr](https://github.com/angellluilema007/ecuador-dpa-gis/blob/main/qgis/Ecuador_Provincias_Cantones_Online.qlr).
- **Importante:** No pegues la URL de GitHub en la pestaña **Protocolo** de “Añadir capa vectorial”; GitHub Raw no es un servicio WFS. Usa el archivo QLR o el script para que QGIS lea los datos remotos mediante GDAL `/vsicurl/`. Necesitas conexión a Internet.

---

## 5. Licencia y Políticas de Uso
- **Licencia del código:** [MIT License](./LICENSE)
- **Políticas de uso, atribución (INEC / OSM ODbL) y descargo de responsabilidad:** ver [POLITICAS_DE_USO.md](./POLITICAS_DE_USO.md).
