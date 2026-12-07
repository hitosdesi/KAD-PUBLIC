from __future__ import annotations

from datetime import datetime
from pathlib import Path
import hashlib
import json

import requests


BOE_BASE_URL = "https://www.boe.es/datosabiertos/api/boe/sumario"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validar_fecha(fecha: str) -> str:
    """Valida una fecha real en formato AAAAMMDD."""
    if len(fecha) != 8 or not fecha.isascii() or not fecha.isdigit():
        raise ValueError("La fecha debe tener formato AAAAMMDD")

    try:
        datetime.strptime(fecha, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"Fecha no válida: {fecha}") from exc

    return fecha


def obtener_sumario(fecha: str) -> dict:
    """
    Descarga el sumario del BOE para una fecha AAAAMMDD.
    Devuelve metadatos + contenido original.
    """

    fecha = validar_fecha(fecha)

    url = f"{BOE_BASE_URL}/{fecha}"

    response = requests.get(
        url,
        headers={
            "Accept": "application/xml",
            "User-Agent": "KAD-PUBLIC-OSINT/0.1"
        },
        timeout=30,
    )

    response.raise_for_status()

    contenido = response.content

    return {
        "source": "BOE",
        "url": url,
        "fecha_consultada": fecha,
        "retrieved_at": datetime.now().astimezone().isoformat(),
        "content_type": response.headers.get("Content-Type"),
        "status_code": response.status_code,
        "sha256": sha256_bytes(contenido),
        "content": contenido,
    }


def guardar_evidencia(resultado: dict, directorio: str = "data/raw/boe") -> tuple[Path, Path]:
    """
    Guarda:
      - XML original sin modificar
      - JSON con metadatos y hash
    """

    base = Path(directorio)
    base.mkdir(parents=True, exist_ok=True)

    fecha = resultado["fecha_consultada"]

    xml_path = base / f"boe_{fecha}.xml"
    meta_path = base / f"boe_{fecha}.json"

    xml_path.write_bytes(resultado["content"])

    metadata = {
        k: v
        for k, v in resultado.items()
        if k != "content"
    }

    meta_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return xml_path, meta_path
