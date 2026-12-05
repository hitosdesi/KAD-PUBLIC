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

## Proyecto académico — UTAMED 2026-2027

Este proyecto se utiliza como base para la Ruta de
Aprendizaje Autónomo (RAAP) de Ingeniería del Software
del Grado en Ingeniería Informática de UTAMED.

### Objetivos académicos

- Aplicar un proceso de desarrollo iterativo e incremental.
- Gestionar requisitos mediante historias de usuario e issues.
- Mantener la trazabilidad entre requisitos, commits y pruebas.
- Aplicar principios de modularidad y calidad del software.
- Utilizar integración continua mediante GitHub Actions.

### Metodología de desarrollo

El proyecto utiliza GitHub Issues y GitHub Projects para
organizar el trabajo mediante un tablero Kanban:

- Por hacer.
- En progreso.
- En revisión.
- Hecho.

La rama main está protegida y los cambios se integran
mediante Pull Requests.

### Alcance de la RAAP

Se plantea mejorar el módulo de consulta y procesamiento
del BOE mediante:

- Consulta parametrizada por fecha.
- Palabras clave configurables.
- Tratamiento de errores.
- Verificación de integridad y trazabilidad.
- Pruebas unitarias reproducibles.

El desarrollo se realizará en dos iteraciones.
La integración de agentes de inteligencia artificial queda
fuera del alcance de esta actividad académica.

### Gestión del proyecto

- [Repositorio](https://github.com/hitosdesi/KAD-PUBLIC)
- [Issues](https://github.com/hitosdesi/KAD-PUBLIC/issues)
- [Tablero Kanban](https://github.com/users/hitosdesi/projects/1)
