from __future__ import annotations

import json
from pathlib import Path

PALABRAS_CLAVE = [
    "subvención",
    "subvenciones",
    "contrato",
    "contratos",
    "adjudicación",
    "adjudicaciones",
    "licitación",
    "licitaciones",
    "convenio",
    "convenios",
    "presupuesto",
    "presupuestos",
    "ayuda",
    "ayudas",
    "concesión",
    "concesiones",
    "empresa",
    "empresas",
    "sociedad",
    "sociedades",
]


def detectar_relevantes(
    items: list[dict],
    palabras_clave: list[str] | None = None,
) -> list[dict]:
    palabras = PALABRAS_CLAVE if palabras_clave is None else palabras_clave

    palabras = list(
        dict.fromkeys(
            palabra.strip().casefold() for palabra in palabras if palabra.strip()
        )
    )

    relevantes = []

    for item in items:
        titulo = item.get("titulo", "")
        titulo_lower = titulo.casefold()

        coincidencias = [palabra for palabra in palabras if palabra in titulo_lower]

        if coincidencias:
            nuevo = dict(item)
            nuevo["coincidencias"] = coincidencias
            nuevo["relevancia_simple"] = len(coincidencias)

            relevantes.append(nuevo)

    relevantes.sort(
        key=lambda x: x["relevancia_simple"],
        reverse=True,
    )

    return relevantes


def cargar_items(path: str | Path) -> list[dict]:
    path = Path(path)

    with path.open(encoding="utf-8") as f:
        data = json.load(f)

    return data["items"]


def guardar_relevantes(
    relevantes: list[dict],
    path: str | Path,
) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(
            {
                "numero_relevantes": len(relevantes),
                "items": relevantes,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return path
