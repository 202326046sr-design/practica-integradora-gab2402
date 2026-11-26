# Bitácora de Decisiones de Limpieza y Persistencia

**Dataset original:** `data/empleados_analitica.csv` (42 filas × 8 columnas)  
**Dataset limpio:** `data/empleados_limpio.csv` y base de datos `data/analitica_rrhh.db` (40 filas × 11 columnas)

## 1. Diagnóstico Inicial
Durante la exploración inicial del archivo CSV se detectaron los siguientes problemas de calidad de datos:
* **Duplicidad:** 2 registros completamente duplicados (`EMP-0003` y `EMP-0010`).
* **Valores faltantes (Nulos):** 1 nulo en `edad`, 1 en `departamento`, 1 en `ciudad`, 1 en `salario` y 1 en `satisfaccion`.
* **Inconsistencias de formato en texto:** Variaciones de mayúsculas y minúsculas (`tecnologia`, `madrid`, `BARCELONA`) que fragmentarían las agrupaciones.
* **Valores fuera de rango:** Edades imposibles (`15` y `99` años), salario negativo (`-15000`), experiencia negativa (`-3.0`) y satisfacción fuera de escala (`14.5`).
* **Valores atípicos (Outliers):** Un salario extremo de `285000` frente a una mediana de `43000`.
* **Fechas heterogéneas:** Presencia de formato europeo (`15/06/2020`) mezclado con ISO (`YYYY-MM-DD`) y una cadena corrupta (`fecha_invalida`).

## 2. Decisiones Aplicadas y Justificación

1. **Eliminación de duplicados:** Se eliminaron filas idénticas completas y duplicados por `id_empleado` conservando la primera aparición (`keep='first'`). Esto redujo el dataset de 42 a 40 registros únicos y garantizó la integridad de la clave primaria en SQLite.
2. **Estandarización de categorías:** Se aplicó limpieza de espacios (`.strip()`) y formato de título (`.title()`) sobre `departamento` y `ciudad` para unificar categorías equivalentes antes de poblar las tablas catálogo.
3. **Saneamiento de valores fuera de rango:** Antes de calcular estadísticos de imputación, se convirtieron a nulo (`NaN`) los valores imposibles en el dominio de negocio (`edad < 18` o `> 80`, `salario <= 0`, `experiencia < 0`, `satisfaccion < 0` o `> 10`) para evitar que sesgaran las métricas.
4. **Imputación de valores faltantes:**
   * **Variables numéricas (`edad`, `salario`, `experiencia`, `satisfaccion`):** Se imputaron con la **mediana** de cada columna, ya que es un estadístico robusto que no se ve afectado por distribuciones asimétricas ni valores extremos.
   * **Variables categóricas (`departamento`, `ciudad`):** Se imputaron con la etiqueta explícita `"No Especificado"` para conservar los registros sin distorsionar la frecuencia real de los departamentos o ciudades existentes.
5. **Tratamiento de valores atípicos (Winsorización por IQR):** En lugar de eliminar el registro con salario extremo (`285000`) —lo cual reduciría el tamaño muestral—, se aplicó acotamiento (*capping*) utilizando el rango intercuartílico ($Q_1 - 1.5 \cdot \text{IQR}$ y $Q_3 + 1.5 \cdot \text{IQR}$).
6. **Normalización de fechas:** Se utilizó `pd.to_datetime(..., format="mixed", dayfirst=True, errors="coerce")` para estandarizar todas las fechas válidas al estándar ISO-8601 (`YYYY-MM-DD`) y convertir cadenas no recuperables en `NULL`.
7. **Ingeniería de características (Variables derivadas):** Se crearon `rango_edad` (segmentación demográfica), `salario_por_anio_exp` (ratio de compensación ajustado por trayectoria) y `alta_satisfaccion` (indicador binario para análisis de retención).
8. **Persistencia relacional en SQLite:** Se diseñó un esquema normalizado en `sql/schema.sql` separando las dimensiones `departamentos` y `ciudades` en tablas de catálogo con claves foráneas, restricciones `CHECK` de integridad y creación de índices en las columnas de filtrado frecuente.