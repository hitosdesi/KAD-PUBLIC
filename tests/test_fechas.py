from datetime import date
from unittest.mock import Mock

import pytest

import main as app
from sources import boe


@pytest.mark.parametrize(
    "fecha",
    ["20260230", "20230229", "20261301", "2026-12-03"],
)
def test_fecha_invalida_no_realiza_peticion(fecha, monkeypatch):
    peticion = Mock(
        side_effect=AssertionError("No debe acceder a Internet")
    )
    monkeypatch.setattr(boe.requests, "get", peticion)

    with pytest.raises(ValueError):
        boe.obtener_sumario(fecha)

    peticion.assert_not_called()


def test_cli_rechaza_fecha_invalida(monkeypatch, capsys):
    peticion = Mock(
        side_effect=AssertionError("No debe acceder a Internet")
    )
    monkeypatch.setattr(boe.requests, "get", peticion)

    with pytest.raises(SystemExit) as error:
        app.main(["--fecha", "20260230"])

    assert error.value.code == 2
    assert "Fecha no válida" in capsys.readouterr().err
    peticion.assert_not_called()


@pytest.mark.parametrize(
    "argumentos, esperada",
    [(["--fecha", "20240229"], "20240229"), ([], "20261203")],
)
def test_consulta_fecha(argumentos, esperada, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    reloj = Mock()
    reloj.today.return_value = date(2026, 12, 3)
    monkeypatch.setattr(app, "date", reloj)

    respuesta = Mock(
        status_code=200,
        headers={"Content-Type": "application/xml"},
        content=b"<sumario/>",
    )

    peticion = Mock(return_value=respuesta)
    monkeypatch.setattr(boe.requests, "get", peticion)

    app.main(argumentos)

    peticion.assert_called_once()
    assert peticion.call_args.args[0] == (
        f"{boe.BOE_BASE_URL}/{esperada}"
    )
    assert (
        tmp_path / f"data/raw/boe/boe_{esperada}.xml"
    ).is_file()
