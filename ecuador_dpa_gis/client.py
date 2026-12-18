"""Cliente estándar para cargar Provincias y Cantones de Ecuador desde GitHub
(con caché local automática) o desde disco local, y escoger la provincia de trabajo.
"""

from __future__ import annotations

import hashlib
import json
import os
import unicodedata
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Optional

import geopandas as gpd
import pandas as pd

DEFAULT_CACHE_DIR = Path.home() / ".cache" / "ecuador_dpa_gis"
LOCAL_REPO_ROOT = Path(__file__).resolve().parent.parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _norm(val: str) -> str:
    s = unicodedata.normalize("NFKD", str(val)).encode("ascii", "ignore").decode("ascii")
    return " ".join(s.upper().strip().split())


@dataclass
class ZonaTrabajo:
    """Contenedor con las capas filtradas de la provincia seleccionada."""

    codigo: str
    nombre: str
    region: str
    provincia: gpd.GeoDataFrame
    cantones: gpd.GeoDataFrame

    def resumen(self) -> dict:
        row = self.provincia.iloc[0]
        return {
            "DPA_PROVIN": self.codigo,
            "DPA_DESPRO": self.nombre,
            "REGION": self.region,
            "CANTONES": int(len(self.cantones)),
            "PARROQUIAS": int(row.get("NUM_PARROQ", 0)),
            "POB_MGN26": int(row.get("POB_MGN26", 0)),
            "VIV_MGN26": int(row.get("VIV_MGN26", 0)),
            "AREA_KM2": float(row.get("AREA_KM2", 0.0)),
            "CRS": str(self.provincia.crs),
        }

    def listar_cantones(self) -> pd.DataFrame:
        cols = [c for c in ["DPA_CANTON", "DPA_DESCAN", "NUM_PARROQ", "POB_MGN26", "AREA_KM2"] if c in self.cantones.columns]
        return self.cantones[cols].sort_values("DPA_CANTON").reset_index(drop=True)

    def guardar_gpkg(self, destino: str | Path) -> Path:
        """Exporta únicamente esta provincia y sus cantones a un GeoPackage listo para QGIS."""
        out = Path(destino)
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            out.unlink()
        self.provincia.to_file(out, layer="provincia", driver="GPKG")
        self.cantones.to_file(out, layer="cantones", driver="GPKG")
        return out


class EcuadorGISClient:
    """Cliente reutilizable para apps de escritorio y scripts Python.

    Ejemplos:
        gis = EcuadorGISClient(repo="angellluilema007/ecuador-dpa-gis")
        print(gis.listar_provincias())

        # Escoger la provincia a trabajar (acepta código "06" o nombre "Chimborazo" sin tildes)
        zona = gis.seleccionar_provincia("Chimborazo", crs=32717)
        zona.provincia   # Polígono de la provincia
        zona.cantones    # Sus 10 cantones
        zona.guardar_gpkg("chimborazo_trabajo.gpkg")
    """

    def __init__(
        self,
        repo: Optional[str] = None,
        branch: str = "main",
        token: Optional[str] = None,
        local_dir: Optional[str | Path] = None,
        cache_dir: Optional[str | Path] = None,
    ) -> None:
        self.repo = repo or os.environ.get("ECUADOR_GIS_REPO")
        self.branch = branch
        self.token = token or os.environ.get("ECUADOR_GIS_TOKEN")
        self.cache_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR

        if local_dir is not None:
            self.local_dir: Optional[Path] = Path(local_dir)
        elif not self.repo and (LOCAL_REPO_ROOT / "manifest.json").exists():
            self.local_dir = LOCAL_REPO_ROOT
        else:
            self.local_dir = None

    def _raw_url(self, rel_path: str) -> str:
        if not self.repo:
            raise ValueError(
                "Debes indicar `repo='usuario/repositorio'` (o variable ECUADOR_GIS_REPO) "
                "o `local_dir` con la copia local del paquete."
            )
        return f"https://raw.githubusercontent.com/{self.repo}/{self.branch}/{rel_path.lstrip('/')}"

    def _download(self, rel_path: str, expected_sha256: Optional[str] = None, force: bool = False) -> Path:
        dest = self.cache_dir / rel_path
        if dest.exists() and not force:
            if not expected_sha256 or _sha256(dest) == expected_sha256:
                return dest

        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(self._raw_url(rel_path))
        if self.token:
            req.add_header("Authorization", f"token {self.token}")
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())

        if expected_sha256 and _sha256(dest) != expected_sha256:
            dest.unlink(missing_ok=True)
            raise ValueError(f"Checksum SHA-256 inválido al descargar {rel_path}")
        return dest

    def manifest(self, force_refresh: bool = False) -> dict:
        if self.local_dir and (self.local_dir / "manifest.json").exists():
            return json.loads((self.local_dir / "manifest.json").read_text(encoding="utf-8"))
        p = self._download("manifest.json", force=force_refresh)
        return json.loads(p.read_text(encoding="utf-8"))

    def layer_path(
        self,
        layer: Literal["provincias", "cantones"],
        force_refresh: bool = False,
    ) -> Path:
        m = self.manifest(force_refresh=force_refresh)
        meta = m["layers"][layer]
        rel = meta["path"]
        if self.local_dir and (self.local_dir / rel).exists():
            return self.local_dir / rel
        return self._download(rel, expected_sha256=meta.get("sha256"), force=force_refresh)

    def listar_provincias(self) -> pd.DataFrame:
        """Devuelve el listado ordenado de las 24 provincias disponibles."""
        gdf = gpd.read_file(self.layer_path("provincias"))
        cols = [c for c in ["DPA_PROVIN", "DPA_DESPRO", "REGION", "NUM_CANTON", "NUM_PARROQ", "POB_MGN26"] if c in gdf.columns]
        return gdf[cols].sort_values("DPA_PROVIN").reset_index(drop=True)

    def provincias(
        self,
        provincia: Optional[str] = None,
        region: Optional[str] = None,
        crs: Optional[int | str] = None,
    ) -> gpd.GeoDataFrame:
        gdf = gpd.read_file(self.layer_path("provincias"))
        if provincia:
            q = _norm(provincia)
            mask = (gdf["DPA_PROVIN"] == q.zfill(2)) | (gdf["DPA_DESPRO"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if region:
            q_reg = _norm(region)
            gdf = gdf[gdf["REGION"].map(_norm) == q_reg].copy()
        if crs:
            gdf = gdf.to_crs(crs)
        return gdf.sort_values("DPA_PROVIN").reset_index(drop=True)

    def cantones(
        self,
        provincia: Optional[str] = None,
        canton: Optional[str] = None,
        crs: Optional[int | str] = None,
    ) -> gpd.GeoDataFrame:
        gdf = gpd.read_file(self.layer_path("cantones"))
        if provincia:
            q = _norm(provincia)
            mask = (gdf["DPA_PROVIN"] == q.zfill(2)) | (gdf["DPA_DESPRO"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if canton:
            q = _norm(canton)
            mask = (gdf["DPA_CANTON"] == q.zfill(4)) | (gdf["DPA_DESCAN"].map(_norm) == q)
            gdf = gdf[mask].copy()
        if crs:
            gdf = gdf.to_crs(crs)
        return gdf.sort_values(["DPA_PROVIN", "DPA_CANTON"]).reset_index(drop=True)

    def seleccionar_provincia(
        self,
        provincia: str,
        crs: Optional[int | str] = None,
    ) -> ZonaTrabajo:
        """Escoge una provincia (por código '06' o nombre 'Chimborazo') y devuelve
        su polígono + sus cantones listos para trabajar.
        """
        prov_gdf = self.provincias(provincia=provincia, crs=crs)
        if prov_gdf.empty:
            disponibles = ", ".join(
                f"{r.DPA_PROVIN}-{r.DPA_DESPRO}" for r in self.listar_provincias().itertuples()
            )
            raise ValueError(f"Provincia no encontrada: '{provincia}'. Disponibles: {disponibles}")

        row = prov_gdf.iloc[0]
        cod = str(row["DPA_PROVIN"])
        cant_gdf = self.cantones(provincia=cod, crs=crs)
        return ZonaTrabajo(
            codigo=cod,
            nombre=str(row["DPA_DESPRO"]),
            region=str(row["REGION"]),
            provincia=prov_gdf,
            cantones=cant_gdf,
        )


def obtener_manifest(repo: Optional[str] = None, branch: str = "main", local_dir: Optional[str | Path] = None) -> dict:
    return EcuadorGISClient(repo=repo, branch=branch, local_dir=local_dir).manifest()


def seleccionar_provincia(
    provincia: str,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> ZonaTrabajo:
    return EcuadorGISClient(repo=repo, branch=branch, local_dir=local_dir).seleccionar_provincia(
        provincia=provincia, crs=crs
    )


def cargar_provincias(
    provincia: Optional[str] = None,
    region: Optional[str] = None,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> gpd.GeoDataFrame:
    return EcuadorGISClient(repo=repo, branch=branch, local_dir=local_dir).provincias(
        provincia=provincia, region=region, crs=crs
    )


def cargar_cantones(
    provincia: Optional[str] = None,
    canton: Optional[str] = None,
    crs: Optional[int | str] = None,
    repo: Optional[str] = None,
    branch: str = "main",
    local_dir: Optional[str | Path] = None,
) -> gpd.GeoDataFrame:
    return EcuadorGISClient(repo=repo, branch=branch, local_dir=local_dir).cantones(
        provincia=provincia, canton=canton, crs=crs
    )
