from __future__ import annotations

from pathlib import Path
import json
import xml.etree.ElementTree as ET


def limpiar_tag(tag: str) -> str:
    """
    Elimina namespace XML:
    {namespace}tag -> tag
    """
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def texto(elemento) -> str:
    if elemento is None:
        return ""
    return " ".join("".join(elemento.itertext()).split())


def parsear_sumario(xml_path: str | Path) -> dict:
    xml_path = Path(xml_path)

    tree = ET.parse(xml_path)
    root = tree.getroot()

    resultado = {
        "archivo": str(xml_path),
        "root_tag": limpiar_tag(root.tag),
        "items": [],
    }

    # Buscamos nodos llamados item sin depender del namespace.
    for elem in root.iter():
        if limpiar_tag(elem.tag).lower() != "item":
            continue

        item = {}

        for hijo in elem:
            tag = limpiar_tag(hijo.tag)
            valor = texto(hijo)

            if valor:
                item[tag] = valor

            # Conservamos atributos si los hay.
            if hijo.attrib:
                item[f"{tag}_attributes"] = dict(hijo.attrib)

        if item:
            resultado["items"].append(item)

    resultado["numero_items"] = len(resultado["items"])

    return resultado


def guardar_parseado(
    resultado: dict,
    output_path: str | Path,
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        json.dumps(
            resultado,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return output_path
