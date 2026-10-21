# KAD-PUBLIC

Prototipo en Python para consultar el sumario del BOE, conservar
el XML original y filtrar documentos por palabras clave.

## Funciones implementadas

- Descarga del sumario diario desde la API del BOE.
- Conservación del XML original y metadatos de descarga.
- Cálculo de SHA-256 para comprobar integridad.
- Extracción de documentos y enlaces.
- Filtrado de títulos relacionados con contratos, ayudas y empresas.
- Exportación de resultados en JSON.

Las coincidencias seleccionan documentos para revisión.
No detectan irregularidades ni constituyen una evaluación de riesgo.

## Instalación y ejecución

Ejecuta estos comandos desde la carpeta del proyecto:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python src/main.py

Requiere conexión a Internet y consulta la fecha actual del equipo.

## Resultados

- data/raw/boe/: XML original y metadatos con SHA-256.
- data/processed/boe/: documentos extraídos y resultados del filtro.

Los datos generados se excluyen de Git mediante .gitignore.

## Estado y limitaciones

Prototipo v0.3 en desarrollo.

- Consultar la misma fecha sobrescribe los archivos anteriores.
- El filtro usa coincidencias parciales y puede contar singular y plural.
- El SHA-256 no acredita autenticidad por sí solo.
- La integración con IA y la fuente de contratación están pendientes.
- Los módulos vacíos están reservados para desarrollo futuro.
- Todavía no incluye pruebas automatizadas.

## Autor

Desiderio Hitos Padial.
