import json
from unittest.mock import Mock

import pytest

import main as app
from sources import boe


@pytest.fixture
def sin_red(monkeypatch):
    peticion = Mock(
        side_effect=AssertionError("Acceso HTTP no permitido")
    )
    monkeypatch.setattr(boe.requests, "get", peticion)
    return peticion


@pytest.mark.parametrize("namespace", ["", ' xmlns="urn:kad:prueba"'])
def test_procesamiento_local(namespace, sin_red, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    xml = tmp_path / "muestra.xml"

    contenido = (
        f"<sumario{namespace}>"
        "<item><identificador>TEST-001</identificador>"
        "<titulo>Ayuda para investigación</titulo></item>"
        "<item><identificador>TEST-002</identificador>"
        "<titulo>Nombramiento</titulo></item>"
        "</sumario>"
    ).encode("utf-8")

    xml.write_bytes(contenido)

    app.main(["--xml", str(xml)])

    base = tmp_path / "data/processed/boe/local"

    parseado = json.loads(
        (base / "muestra_parsed.json").read_text(encoding="utf-8")
    )

    relevantes = json.loads(
        (base / "muestra_relevantes.json").read_text(encoding="utf-8")
    )

    assert parseado["numero_items"] == 2
    assert relevantes["numero_relevantes"] == 1
    assert relevantes["items"][0]["identificador"] == "TEST-001"
    assert relevantes["items"][0]["coincidencias"] == ["ayuda"]

    assert xml.read_bytes() == contenido
    assert not (tmp_path / "data/raw/boe").exists()

    sin_red.assert_not_called()


def test_xml_inexistente(sin_red, tmp_path, capsys):
    with pytest.raises(SystemExit) as error:
        app.main(["--xml", str(tmp_path / "inexistente.xml")])

    assert error.value.code == 2
    assert "No existe el archivo XML" in capsys.readouterr().err

    sin_red.assert_not_called()


def test_modos_incompatibles(sin_red):
    with pytest.raises(SystemExit) as error:
        app.main(["--fecha", "20240229", "--xml", "muestra.xml"])

    assert error.value.code == 2
    sin_red.assert_not_called()
