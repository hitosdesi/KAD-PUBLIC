from unittest.mock import Mock

import pytest
import requests

import main as app
from sources import boe


@pytest.mark.parametrize(
    "fallo, mensaje",
    [
        ("timeout", "Tiempo de espera agotado"),
        ("http", "HTTP 503"),
        ("conexion", "No se pudo conectar"),
    ],
)
def test_error_descarga(fallo, mensaje, monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)

    if fallo == "timeout":
        peticion = Mock(side_effect=requests.exceptions.Timeout())
    elif fallo == "conexion":
        peticion = Mock(side_effect=requests.exceptions.ConnectionError())
    else:
        respuesta = requests.Response()
        respuesta.status_code = 503
        respuesta.url = boe.BOE_BASE_URL
        peticion = Mock(return_value=respuesta)

    monkeypatch.setattr(boe.requests, "get", peticion)

    with pytest.raises(SystemExit) as error:
        app.main(["--fecha", "20261215"])

    assert error.value.code == 1

    captura = capsys.readouterr()

    assert mensaje in captura.err
    assert captura.err.endswith("\n")
    assert "finalizado correctamente" not in captura.out
    assert not (tmp_path / "data/raw").exists()
    assert not (tmp_path / "data/processed").exists()

    peticion.assert_called_once()
