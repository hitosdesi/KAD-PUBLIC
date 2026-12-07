import argparse
from datetime import date

from sources.boe import guardar_evidencia, obtener_sumario, validar_fecha
from sources.boe_parser import parsear_sumario, guardar_parseado
from tools.filter_boe import detectar_relevantes, guardar_relevantes


def main(argv=None):
    parser = argparse.ArgumentParser(description="Consulta del BOE")
    parser.add_argument(
        "--fecha",
        default=date.today().strftime("%Y%m%d"),
        help="Fecha del BOE en formato AAAAMMDD (por defecto, hoy)",
    )
    args = parser.parse_args(argv)

    try:
        fecha = validar_fecha(args.fecha)
    except ValueError as exc:
        parser.error(str(exc))

    print()
    print("KAD-PUBLIC OSINT v0.3")
    print("=" * 50)

    print(f"[+] Consultando BOE: {fecha}")

    resultado = obtener_sumario(fecha)

    print(f"[+] HTTP: {resultado['status_code']}")
    print(f"[+] SHA-256: {resultado['sha256']}")

    xml_path, meta_path = guardar_evidencia(resultado)

    print(f"[+] Evidencia original: {xml_path}")
    print(f"[+] Metadatos:          {meta_path}")

    print()
    print("[+] Parseando XML oficial...")

    parseado = parsear_sumario(xml_path)

    parsed_path = (
        f"data/processed/boe/"
        f"boe_{fecha}_parsed.json"
    )

    guardar_parseado(parseado, parsed_path)

    print(f"[+] Elementos encontrados: {parseado['numero_items']}")

    print()
    print("[+] Buscando documentos potencialmente relevantes...")

    relevantes = detectar_relevantes(parseado["items"])

    relevantes_path = (
        f"data/processed/boe/"
        f"boe_{fecha}_relevantes.json"
    )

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
