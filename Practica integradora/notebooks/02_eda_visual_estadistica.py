import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from scipy import stats

# ============================================================================
# CONFIGURACIÓN DE RUTAS Y ESTILO VISUAL
# ============================================================================
DB_PATH = "../data/analitica_rrhh.db"
FIGURES_DIR = "../reports/figures"
os.makedirs(FIGURES_DIR, exist_ok=True)

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 150

# ============================================================================
# 1. CARGA DE DATOS LIMPIOS DESDE SQLITE (ENTREGABLE 1)
# ============================================================================
conn = sqlite3.connect(DB_PATH)
query = """
SELECT 
    e.id_empleado,
    e.edad,
    d.nombre_departamento AS departamento,
    c.nombre_ciudad AS ciudad,
    e.salario,
    e.experiencia_anios,
    e.satisfaccion,
    e.fecha_ingreso,
    e.rango_edad,
    e.salario_por_anio_exp,
    e.alta_satisfaccion
FROM empleados e
JOIN departamentos d ON e.id_departamento = d.id_departamento
JOIN ciudades c ON e.id_ciudad = c.id_ciudad;
"""
df = pd.read_sql_query(query, conn)
conn.close()

print(f"Dataset cargado desde SQLite: {df.shape[0]} registros x {df.shape[1]} variables.")

# ============================================================================
# 2. VISUALIZACIONES ESTÁTICAS (MATPLOTLIB / SEABORN)
# ============================================================================

# --- Figura 1: Histograma y curva de densidad (KDE) de la variable objetivo (Salario) ---
plt.figure(figsize=(8, 5))
sns.histplot(df["salario"], kde=True, bins=10, color="#2b5c8f", edgecolor="white")
media_sal = df["salario"].mean()
mediana_sal = df["salario"].median()
plt.axvline(media_sal, color="#d9534f", linestyle="--", linewidth=1.8, label=f"Media: ${media_sal:,.0f}")
plt.axvline(mediana_sal, color="#5cb85c", linestyle="-.", linewidth=1.8, label=f"Mediana: ${mediana_sal:,.0f}")
plt.title("Distribución del Salario Anual de los Empleados", fontsize=13, fontweight="bold")
plt.xlabel("Salario Anual ($)")
plt.ylabel("Frecuencia (Empleados)")
plt.legend()
plt.tight_layout()
plt.savefig(f"{FIGURES_DIR}/01_distribucion_salario.png")
plt.close()

# --- Figura 2: Boxplot de Salario por Departamento ---
plt.figure(figsize=(10, 5.5))
orden_dept = df.groupby("departamento")["salario"].median().sort_values(ascending=False).index
sns.boxplot(data=df, x="departamento", y="salario", order=orden_dept, palette="Blues_r")
sns.stripplot(data=df, x="departamento", y="salario", order=orden_dept, color="#333333", size=5, alpha=0.6)
plt.title("Distribución Salarial por Departamento (Ordenado por Mediana)", fontsize=13, fontweight="bold")
plt.xlabel("Departamento")
plt.ylabel("Salario Anual ($)")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(f"{FIGURES_DIR}/02_boxplot_salario_departamento.png")
plt.close()

# --- Figura 3: Matriz de Correlación (Heatmap) de Variables Numéricas ---
cols_num = ["edad", "salario", "experiencia_anios", "satisfaccion", "salario_por_anio_exp"]
corr_matrix = df[cols_num].corr()

plt.figure(figsize=(8, 6))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(
    corr_matrix,
    mask=mask,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1,
    square=True,
    linewidths=0.8,
)
plt.title("Matriz de Correlación de Variables Numéricas", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{FIGURES_DIR}/03_matriz_correlacion.png")
plt.close()

# --- Figura 4: Gráfico adicional de comparación (Barras agrupadas por Rango de Edad y Satisfacción) ---
plt.figure(figsize=(9, 5))
orden_edad = ["18-29 (Joven)", "30-39 (Adulto Joven)", "40-49 (Consolidado)", "50+ (Senior)"]
sns.barplot(
    data=df,
    x="rango_edad",
    y="salario",
    hue="alta_satisfaccion",
    order=[r for r in orden_edad if r in df["rango_edad"].unique()],
    errorbar=None,
    palette=["#8da0cb", "#fc8d62"],
)
plt.title("Salario Promedio por Segmento Etario y Nivel de Satisfacción", fontsize=13, fontweight="bold")
plt.xlabel("Rango de Edad")
plt.ylabel("Salario Promedio ($)")
plt.legend(title="Alta Satisfacción (>= 7.5)", labels=["No (0)", "Sí (1)"])
plt.tight_layout()
plt.savefig(f"{FIGURES_DIR}/04_comparacion_edad_satisfaccion.png")
plt.close()

print("Figuras estáticas exportadas exitosamente en reports/figures/.")

# ============================================================================
# 3. VISUALIZACIÓN INTERACTIVA (PLOTLY)
# ============================================================================
fig_plotly = px.scatter(
    df,
    x="experiencia_anios",
    y="salario",
    color="departamento",
    size="satisfaccion",
    hover_data=["id_empleado", "ciudad", "edad", "rango_edad"],
    trendline="ols",
    title="Relación Experiencia vs. Salario por Departamento (Tamaño = Satisfacción)",
    labels={
        "experiencia_anios": "Experiencia Laboral (Años)",
        "salario": "Salario Anual ($)",
        "departamento": "Departamento",
        "satisfaccion": "Satisfacción (0-10)",
    },
    template="plotly_white",
)
fig_plotly.write_html(f"{FIGURES_DIR}/05_dispersion_interactiva_plotly.html")
print("Gráfico interactivo exportado en reports/figures/05_dispersion_interactiva_plotly.html")

# ============================================================================
# 4. ANÁLISIS ESTADÍSTICO DESCRIPTIVO E INFERENCIAL
# ============================================================================
print("\n=== 4.1 ESTADÍSTICOS DESCRIPTIVOS POR DEPARTAMENTO ===")
desc_dept = df.groupby("departamento")["salario"].agg(
    conteo="count",
    media=lambda x: round(x.mean(), 2),
    mediana=lambda x: round(x.median(), 2),
    desv_est=lambda x: round(x.std(), 2),
    minimo="min",
    maximo="max",
).sort_values(by="media", ascending=False)
print(desc_dept)

print("\n=== 4.2 ESTADÍSTICOS DESCRIPTIVOS POR CIUDAD ===")
desc_ciudad = df.groupby("ciudad")["salario"].agg(
    conteo="count",
    media=lambda x: round(x.mean(), 2),
    mediana=lambda x: round(x.median(), 2),
    desv_est=lambda x: round(x.std(), 2),
).sort_values(by="media", ascending=False)
print(desc_ciudad)

# --- Prueba de Hipótesis 1: Comparación de medias (t-test de Welch: Tecnología vs. Ventas) ---
sal_tec = df[df["departamento"] == "Tecnologia"]["salario"]
sal_ven = df[df["departamento"] == "Ventas"]["salario"]
t_stat, p_val_ttest = stats.ttest_ind(sal_tec, sal_ven, equal_var=False)

# --- Prueba de Hipótesis 2: ANOVA de un factor entre los principales departamentos ---
grupos_anova = [
    grupo["salario"].values
    for nombre, grupo in df.groupby("departamento")
    if len(grupo) >= 4
]
f_stat, p_val_anova = stats.f_oneway(*grupos_anova)

# --- Prueba de Hipótesis 3: Correlación de Pearson entre Experiencia y Salario ---
r_pearson, p_val_corr = stats.pearsonr(df["experiencia_anios"], df["salario"])

print("\n=== 4.3 PRUEBAS DE HIPÓTESIS (NIVEL DE SIGNIFICANCIA alpha = 0.05) ===")
print(f"1. Prueba t de Welch (Salario Tecnología vs. Ventas): t = {t_stat:.4f}, p-valor = {p_val_ttest:.6f}")
print(f"2. ANOVA de un factor (Salario entre departamentos): F = {f_stat:.4f}, p-valor = {p_val_anova:.6f}")
print(f"3. Correlación de Pearson (Experiencia vs. Salario): r = {r_pearson:.4f}, p-valor = {p_val_corr:.6f}")