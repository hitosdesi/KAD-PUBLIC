import json

import main as app
from tools.filter_boe import detectar_relevantes


def test_palabras_personalizadas():
    items = [
        {"titulo": "Proyecto de energía"},
        {"titulo": "Contrato administrativo"},
    ]

    resultado = detectar_relevantes(items, palabras_clave=["energía"])

    assert len(resultado) == 1
    assert resultado[0]["titulo"] == "Proyecto de energía"


def test_filtro_sin_distincion_mayusculas():
    items = [{"titulo": "PROYECTO DE ENERGÍA"}]

    resultado = detectar_relevantes(items, palabras_clave=["Energía"])

    assert len(resultado) == 1


def test_conservar_palabras_originales():
    items = [
        {"titulo": "Ayuda para investigación"},
        {"titulo": "Nombramiento"},
    ]

    resultado = detectar_relevantes(items)

    assert len(resultado) == 1
    assert resultado[0]["coincidencias"] == ["ayuda"]


def test_cli_palabras_personalizadas(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    xml = tmp_path / "muestra.xml"

    xml.write_text(
        "<sumario>"
        "<item><titulo>Proyecto de energía</titulo></item>"
        "<item><titulo>Contrato administrativo</titulo></item>"
        "</sumario>",
        encoding="utf-8",
    )

    app.main(
        [
            "--xml",
            str(xml),
            "--palabra-clave",
            "energía",
        ]
    )

    salida = tmp_path / "data/processed/boe/local/muestra_relevantes.json"

    resultado = json.loads(salida.read_text(encoding="utf-8"))

    assert resultado["numero_relevantes"] == 1
    assert resultado["items"][0]["titulo"] == "Proyecto de energía"
