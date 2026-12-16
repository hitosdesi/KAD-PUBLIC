import argparse
from datetime import date
from pathlib import Path

from sources.boe import (
    ErrorDescarga,
    guardar_evidencia,
    obtener_sumario,
    validar_fecha,
    verificar_evidencia,
)
from sources.boe_parser import guardar_parseado, parsear_sumario
from tools.filter_boe import detectar_relevantes, guardar_relevantes


def main(argv=None):
    parser = argparse.ArgumentParser(description="Consulta del BOE")
    modo = parser.add_mutually_exclusive_group()

    modo.add_argument(
        "--fecha",
        help="Fecha del BOE en formato AAAAMMDD (por defecto, hoy)",
    )

    modo.add_argument(
        "--xml",
        type=Path,
        help="Procesar un archivo XML local sin conexión",
    )
    parser.add_argument(
        "--palabra-clave",
        action="append",
        dest="palabras_clave",
        help="Palabra clave personalizada (opcion repetible)",
    )

    modo.add_argument(
        "--verificar",
        type=Path,
        help="Verificar SHA-256 de una evidencia almacenada",
    )

    args = parser.parse_args(argv)

    if args.verificar is not None:
        xml_path = args.verificar
        meta_path = xml_path.with_suffix(".json")

        if not verificar_evidencia(xml_path, meta_path):
            parser.exit(1, "[ERROR] Fallo de integridad.\\n")

        print("[+] Verificacion de integridad correcta.")
        return

    print()
    print("KAD-PUBLIC OSINT v0.3")
    print("=" * 50)

    salida = Path("data/processed/boe")

    if args.xml is not None:
        xml_path = args.xml

        if not xml_path.is_file():
            parser.error(f"No existe el archivo XML: {xml_path}")

        salida = salida / "local"
        prefijo = xml_path.stem

        print(f"[+] Procesando XML local: {xml_path}")

    else:
        fecha = (
            args.fecha if args.fecha is not None else date.today().strftime("%Y%m%d")
        )

        try:
            fecha = validar_fecha(fecha)
        except ValueError as exc:
            parser.error(str(exc))

        print(f"[+] Consultando BOE: {fecha}")

        try:
            resultado = obtener_sumario(fecha)
        except ErrorDescarga as exc:
            parser.exit(1, f"[ERROR] {exc}\\n")

        print(f"[+] HTTP: {resultado['status_code']}")
        print(f"[+] SHA-256: {resultado['sha256']}")

        xml_path, meta_path = guardar_evidencia(resultado)

        if not verificar_evidencia(xml_path, meta_path):
            parser.exit(1, "[ERROR] Fallo de integridad.\\n")

        print("[+] Verificacion de integridad correcta.")

        print(f"[+] Evidencia original: {xml_path}")
        print(f"[+] Metadatos:          {meta_path}")

        prefijo = f"boe_{fecha}"

    print()
    print("[+] Parseando XML...")

    parseado = parsear_sumario(xml_path)
    parsed_path = salida / f"{prefijo}_parsed.json"

    guardar_parseado(parseado, parsed_path)

    print(f"[+] Elementos encontrados: {parseado['numero_items']}")

    print()
    print("[+] Buscando documentos potencialmente relevantes...")

    relevantes = detectar_relevantes(
        parseado["items"],
        palabras_clave=args.palabras_clave,
    )

    relevantes_path = salida / f"{prefijo}_relevantes.json"

    guardar_relevantes(relevantes, relevantes_path)

    print(f"[+] Documentos relevantes: {len(relevantes)}")
    print(f"[+] Resultado: {relevantes_path}")

    print()
    print("TOP RESULTADOS")
    print("-" * 50)

    for item in relevantes[:10]:
        print()
        print(item.get("identificador"))
        print(item.get("titulo"))
        print("Coincidencias:", ", ".join(item["coincidencias"]))
        print("URL:", item.get("url_html"))

    print()
    print("[+] KAD-PUBLIC finalizado correctamente.")


if __name__ == "__main__":
    main()
