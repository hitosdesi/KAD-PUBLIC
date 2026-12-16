from unittest.mock import Mock

import pytest

import main as app
from sources import boe


@pytest.fixture
def evidencia(tmp_path):
    contenido = b"<sumario>Documento original</sumario>"

    resultado = {
        "fecha_consultada": "20261215",
        "sha256": boe.sha256_bytes(contenido),
        "content": contenido,
    }

    return boe.guardar_evidencia(resultado, tmp_path)


def test_evidencia_integra(evidencia):
    xml, meta = evidencia
    assert boe.verificar_evidencia(xml, meta) is True


def test_evidencia_modificada(evidencia):
    xml, meta = evidencia
    xml.write_bytes(b"<sumario>Modificado</sumario>")
    assert boe.verificar_evidencia(xml, meta) is False


def test_metadatos_inexistentes(evidencia):
    xml, meta = evidencia
    meta.unlink()
    assert boe.verificar_evidencia(xml, meta) is False


def test_metadatos_corruptos(evidencia):
    xml, meta = evidencia
    meta.write_text("JSON incorrecto", encoding="utf-8")
    assert boe.verificar_evidencia(xml, meta) is False


def test_descarga_no_integra(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)

    respuesta = Mock(
        status_code=200,
        headers={"Content-Type": "application/xml"},
        content=b"<sumario/>",
    )

    monkeypatch.setattr(boe.requests, "get", Mock(return_value=respuesta))

    guardar_original = boe.guardar_evidencia

    def guardar_modificado(resultado):
        xml, meta = guardar_original(resultado)
        xml.write_bytes(b"<sumario>Alterado</sumario>")
        return xml, meta

    monkeypatch.setattr(app, "guardar_evidencia", guardar_modificado)

    with pytest.raises(SystemExit) as error:
        app.main(["--fecha", "20261215"])

    assert error.value.code == 1
    assert "integridad" in capsys.readouterr().err.lower()
    assert not (tmp_path / "data/processed").exists()


@pytest.mark.parametrize("modificada", [False, True])
def test_verificacion_cli(evidencia, modificada, capsys):
    xml, meta = evidencia

    if modificada:
        xml.write_bytes(b"Documento alterado")

        with pytest.raises(SystemExit) as error:
            app.main(["--verificar", str(xml)])

        assert error.value.code == 1
        assert "integridad" in capsys.readouterr().err.lower()
    else:
        app.main(["--verificar", str(xml)])
        assert "correcta" in capsys.readouterr().out.lower()
