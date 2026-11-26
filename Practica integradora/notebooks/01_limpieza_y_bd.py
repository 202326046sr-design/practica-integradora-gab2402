import sqlite3
import numpy as np
import pandas as pd

# ============================================================================
# RUTAS DE ARCHIVOS (Relativas a la carpeta notebooks/)
# ============================================================================
RAW_DATA_PATH = "../data/empleados_analitica.csv"
CLEAN_DATA_PATH = "../data/empleados_limpio.csv"
SCHEMA_PATH = "../sql/schema.sql"
DB_PATH = "../data/analitica_rrhh.db"

# ============================================================================
# 1. EXPLORACIÓN INICIAL
# ============================================================================
df_raw = pd.read_csv(RAW_DATA_PATH)
print(f"Dimensiones originales: {df_raw.shape[0]} filas x {df_raw.shape[1]} columnas")
print("\nNulos por columna:\n", df_raw.isnull().sum())
print("\nDuplicados exactos:", df_raw.duplicated().sum())

print("\nTipos de datos:\n", df_raw.dtypes)
print("\nMuestra de registros:\n", df_raw.head())
print("\nEstadísticas (detección fuera de rango):\n", df_raw.describe())

# ============================================================================
# 2. LIMPIEZA Y TRANSFORMACIÓN
# ============================================================================
df = df_raw.copy()

# Eliminar duplicados exactos y por ID
df = df.drop_duplicates()
df = df.drop_duplicates(subset=["id_empleado"], keep="first")

# Normalizar texto en departamento y ciudad (quita espacios y pone Mayúscula Inicial)
for col in ["departamento", "ciudad"]:
    df[col] = df[col].astype(str).str.strip().str.title()
    df[col] = df[col].replace({"Nan": np.nan, "None": np.nan, "": np.nan})

# Normalizar fechas (maneja formatos mixtos y convierte errores a nulo)
df["fecha_ingreso"] = pd.to_datetime(
    df["fecha_ingreso"], format="mixed", dayfirst=True, errors="coerce"
).dt.strftime("%Y-%m-%d")

# Invalidar valores fuera de rango antes de imputar
df.loc[(df["edad"] < 18) | (df["edad"] > 80), "edad"] = np.nan
df.loc[df["salario"] <= 0, "salario"] = np.nan
df.loc[df["experiencia"] < 0, "experiencia"] = np.nan
df.loc[(df["satisfaccion"] < 0) | (df["satisfaccion"] > 10), "satisfaccion"] = np.nan

# Imputación: mediana para numéricos, 'No Especificado' para texto
for col in ["edad", "salario", "experiencia", "satisfaccion"]:
    df[col] = df[col].fillna(df[col].median())

for col in ["departamento", "ciudad"]:
    df[col] = df[col].fillna("No Especificado")

# Tratamiento de atípicos en salario mediante IQR (Winsorización)
q1 = df["salario"].quantile(0.25)
q3 = df["salario"].quantile(0.75)
iqr = q3 - q1
df["salario"] = np.clip(df["salario"], q1 - 1.5 * iqr, q3 + 1.5 * iqr)

# Asegurar tipo entero en edad
df["edad"] = df["edad"].round().astype(int)

# Variables derivadas
bins = [17, 29, 39, 49, 85]
labels = ["18-29 (Joven)", "30-39 (Adulto Joven)", "40-49 (Consolidado)", "50+ (Senior)"]
df["rango_edad"] = pd.cut(df["edad"], bins=bins, labels=labels).astype(str)
df["salario_por_anio_exp"] = (df["salario"] / (df["experiencia"] + 1)).round(2)
df["alta_satisfaccion"] = (df["satisfaccion"] >= 7.5).astype(int)

# Guardar CSV limpio
df.to_csv(CLEAN_DATA_PATH, index=False)

# ============================================================================
# 3. CREACIÓN Y CARGA EN SQLITE
# ============================================================================
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

# Llenar tablas catálogo
for d in sorted(df["departamento"].unique()):
    cursor.execute("INSERT INTO departamentos (nombre_departamento) VALUES (?)", (d,))
for c in sorted(df["ciudad"].unique()):
    cursor.execute("INSERT INTO ciudades (nombre_ciudad) VALUES (?)", (c,))
conn.commit()

map_dept = dict(cursor.execute("SELECT nombre_departamento, id_departamento FROM departamentos").fetchall())
map_city = dict(cursor.execute("SELECT nombre_ciudad, id_ciudad FROM ciudades").fetchall())

df_sql = pd.DataFrame({
    "id_empleado": df["id_empleado"],
    "edad": df["edad"],
    "id_departamento": df["departamento"].map(map_dept),
    "id_ciudad": df["ciudad"].map(map_city),
    "salario": df["salario"].round(2),
    "experiencia_anios": df["experiencia"].round(1),
    "satisfaccion": df["satisfaccion"].round(2),
    "fecha_ingreso": df["fecha_ingreso"],
    "rango_edad": df["rango_edad"],
    "salario_por_anio_exp": df["salario_por_anio_exp"],
    "alta_satisfaccion": df["alta_satisfaccion"],
})

df_sql.to_sql("empleados", conn, if_exists="append", index=False)
conn.commit()

# ============================================================================
# 4. CONSULTAS DE COMPROBACIÓN
# ============================================================================
print("\n--- RESUMEN EN BASE DE DATOS ---")
print(pd.read_sql_query("SELECT COUNT(*) AS total_empleados_limpios FROM empleados;", conn))

query_dept = """
SELECT d.nombre_departamento, COUNT(*) AS empleados, ROUND(AVG(e.salario), 2) AS salario_promedio
FROM empleados e
JOIN departamentos d ON e.id_departamento = d.id_departamento
GROUP BY d.nombre_departamento
ORDER BY salario_promedio DESC;
"""
print("\nPromedio salarial por departamento:\n", pd.read_sql_query(query_dept, conn))

query_city = """
SELECT c.nombre_ciudad, COUNT(*) AS empleados, ROUND(AVG(e.salario), 2) AS salario_promedio
FROM empleados e
JOIN ciudades c ON e.id_ciudad = c.id_ciudad
GROUP BY c.nombre_ciudad
ORDER BY empleados DESC;
"""
print("\nPromedio salarial por ciudad:\n", pd.read_sql_query(query_city, conn))

conn.close()
print("\n¡Proceso completado con éxito! Base de datos generada en data/analitica_rrhh.db")