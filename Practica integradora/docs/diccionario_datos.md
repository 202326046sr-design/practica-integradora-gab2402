# Diccionario de Datos — Analítica de Fuerza Laboral

Este documento describe la estructura, el significado y las reglas de calidad aplicadas a cada una de las variables persistidas en la tabla principal `empleados` de la base de datos SQLite (`data/analitica_rrhh.db`).

| Variable | Tipo (SQLite / Pandas) | Descripción | Valores Posibles / Rango | Notas de Calidad y Transformación |
| :--- | :--- | :--- | :--- | :--- |
| `id_empleado` | `TEXT` / `object` | Identificador único del empleado (Clave Primaria). | Alfanumérico único (`EMP-0001` a `EMP-0040`) | Se eliminaron 2 registros duplicados exactos conservando la primera aparición. |
| `edad` | `INTEGER` / `int64` | Edad biológica del empleado en años cumplidos. | `18` a `80` años | Valores fuera de rango (`15` y `99`) y 1 valor nulo fueron imputados con la mediana del conjunto (`35` años). |
| `id_departamento` | `INTEGER` / `int64` | Clave foránea hacia la tabla catálogo `departamentos`. | Entero positivo (`1` a `7`) | Texto normalizado a *Title Case* (`tecnologia` -> `Tecnologia`); 1 nulo asignado a `No Especificado`. |
| `id_ciudad` | `INTEGER` / `int64` | Clave foránea hacia la tabla catálogo `ciudades`. | Entero positivo (`1` a `6`) | Texto normalizado (`madrid` -> `Madrid`, `BARCELONA` -> `Barcelona`); 1 nulo asignado a `No Especificado`. |
| `salario` | `REAL` / `float64` | Compensación económica bruta anual del empleado. | `27500.00` a `84000.00` (acotado por IQR) | 1 valor negativo (`-15000`) y 1 nulo imputados con la mediana (`43000`); atípico extremo (`285000`) acotado mediante regla $1.5 \times \text{IQR}$. |
| `experiencia_anios` | `REAL` / `float64` | Años de trayectoria laboral acumulada. | `0.5` a `30.0` años | 1 valor negativo (`-3.0`) invalidado e imputado con la mediana (`8.0` años). |
| `satisfaccion` | `REAL` / `float64` | Índice de satisfacción laboral reportado por el empleado. | `5.9` a `10.0` (escala 0–10) | 1 valor fuera de escala (`14.5`) y 1 nulo imputados con la mediana (`7.9`). |
| `fecha_ingreso` | `TEXT` / `object` | Fecha de contratación en la organización. | Formato ISO-8601 (`YYYY-MM-DD`) o `NULL` | Normalizada desde formatos mixtos (`15/06/2020`); 1 fecha corrupta (`fecha_invalida`) convertida a `NULL`. |
| `rango_edad` | `TEXT` / `object` | **Variable derivada:** Segmento generacional del empleado. | `18-29 (Joven)`, `30-39 (Adulto Joven)`, `40-49 (Consolidado)`, `50+ (Senior)` | Creada mediante discretización (`pd.cut`) sobre la variable limpia `edad`. |
| `salario_por_anio_exp` | `REAL` / `float64` | **Variable derivada:** Ratio de retribución por año de experiencia. | $> 0.0$ | Calculada como $\text{salario} / (\text{experiencia\_anios} + 1)$ para evitar indeterminaciones en perfiles con baja experiencia. |
| `alta_satisfaccion` | `INTEGER` / `int64` | **Variable derivada:** Indicador binario de clima laboral positivo. | `0` (No), `1` (Sí) | Toma valor `1` si la satisfacción es $\ge 7.5$ sobre 10, y `0` en caso contrario. |