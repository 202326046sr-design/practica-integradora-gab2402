# Práctica Integradora — Entregable 1: Datos Listos y Persistidos

Pipeline reproducible de limpieza, transformación y persistencia en SQLite para el caso de analítica de fuerza laboral.

## Estructura del Proyecto
- `data/`: Dataset original (`empleados_analitica.csv`), dataset limpio (`empleados_limpio.csv`) y base de datos SQLite (`analitica_rrhh.db`).
- `notebooks/`: Script de exploración, limpieza y carga (`01_limpieza_y_bd.py`).
- `sql/`: Esquema relacional normalizado (`schema.sql`).
- `docs/`: Diccionario de datos y bitácora de decisiones de limpieza.

## Instrucciones para regenerar la base de datos
1. Instalar dependencias: `pip install pandas numpy`
2. Ubicarse en la carpeta de scripts: `cd notebooks`
3. Ejecutar el pipeline: `python 01_limpieza_y_bd.py`