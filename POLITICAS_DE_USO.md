# Políticas de Uso, Atribución y Descargo de Responsabilidad (`ecuador-dpa-gis`)

> **Última actualización:** Diciembre 2026
> **Versión del paquete:** `1.0.0`

---

## 1. Objeto y alcance
El repositorio **`ecuador-dpa-gis`** provee un paquete geoespacial liviano y estandarizado de **Provincias (24) y Cantones (221) del Ecuador** diseñado para consumo en línea y en caché local desde **QGIS** y **aplicaciones de escritorio / Python**, con fines de análisis territorial, planificación de movilidad, docencia, investigación y desarrollo de software.

---

## 2. Licenciamiento y atribución obligatoria

### 2.1. Código fuente y herramientas
El código Python (`ecuador_dpa_gis/`), los scripts y definiciones de QGIS (`qgis/`), el catálogo (`manifest.json`) y la documentación se distribuyen bajo la **Licencia MIT** (ver [`LICENSE`](./LICENSE)). Se permite su uso, copia, modificación y distribución comercial o no comercial conservando el aviso de licencia.

### 2.2. Fuentes de datos geográficos y censales
Al utilizar, publicar mapas o generar reportes con las capas de este repositorio, se debe citar adecuadamente a las fuentes originales:
- **INEC (Instituto Nacional de Estadística y Censos del Ecuador):** Códigos y nomenclatura de División Político-Administrativa (`DPA`) y cifras agregadas del Marco Geoestadístico Nacional (`MGN26`). Datos públicos sujetos a las condiciones de uso de información pública del INEC.
- **OpenStreetMap (OSM):** Geometrías político-administrativas actualizadas (24 provincias y 221 cantones), distribuidas bajo **Open Database License (ODbL)**. Atribución requerida: `© Colaboradores de OpenStreetMap (ODbL)`.

---

## 3. Descargo de responsabilidad técnica y legal
1. **Carácter referencial:** Las geometrías y cifras incluidas son de **uso técnico y referencial** para modelación, cartografía temática y análisis territorial. **No sustituyen** la cartografía oficial legal ni los certificados limítrofes emitidos por el **CONALI**, el **IGM** o el **INEC** para trámites catastrales, registrales o controversias territoriales.
2. **Sin garantía implícita:** El paquete se entrega *"tal cual"* (*"as is"*), conforme a la Licencia MIT. Quien utilice los datos en informes técnicos, estudios regulatorios o decisiones administrativas es responsable de validar que la versión utilizada sea vigente y pertinente para su caso de uso.
3. **Actualizaciones censales:** Las cifras `POB_MGN26`, `VIV_MGN26` y `CENT_POB` corresponden al corte consolidado del MGN26; cualquier actualización oficial posterior del INEC se reflejará en nuevas versiones del paquete.

---

## 4. Buenas prácticas de consumo en equipo (GitHub, QGIS y App)
1. **Respeto a los límites de descarga de GitHub:**
   - En **aplicaciones de escritorio**, utilice siempre la **caché local automática** de `EcuadorGISClient` (no deshabilite la caché en bucles ni haga descargas repetitivas contra `raw.githubusercontent.com`).
   - En **QGIS**, utilice el archivo `.qlr` o el script selector (`cargar_provincia_qgis.py`) sobre los archivos `.fgb` para aprovechar la lectura parcial por zoom (*streaming* HTTP).
2. **Integridad y trazabilidad:**
   - Todo archivo descargado debe validarse contra el hash `SHA-256` declarado en `manifest.json`.
   - En informes técnicos, cite siempre la **versión exacta** del paquete (ej. `ecuador-dpa-gis v1.0.0`).
3. **No modificación directa de la caché compartida:** Si necesita editar polígonos para un análisis propio, exporte una copia local (por ejemplo con `zona.guardar_gpkg(...)`) sin alterar los archivos originales del repositorio.

---

## 5. Protección de datos personales
Este paquete contiene exclusivamente **límites político-administrativos e indicadores estadísticos agregados a nivel provincial y cantonal**. No almacena, procesa ni distribuye datos personales ni información confidencial sujeta a la Ley Orgánica de Protección de Datos Personales (LOPDP).

---

## 6. Versionamiento y contribuciones
- El paquete utiliza versionamiento semántico (`MAJOR.MINOR.PATCH`):
  - `PATCH`: correcciones puntuales de atributos o metadatos sin cambiar columnas.
  - `MINOR`: incorporación de nuevas capas (ej. `parroquias.fgb`, `centros_poblados.fgb`) manteniendo compatibilidad.
  - `MAJOR`: cambios estructurales en nombres de columnas o API de la librería.
- Toda contribución mediante *Pull Request* o *Issue* deberá citar fuente oficial verificable y mantener compatibilidad con `EPSG:4326` y el esquema `DPA_*`.
