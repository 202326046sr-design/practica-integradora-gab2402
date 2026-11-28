# Hallazgos de Exploración Visual y Evidencia Estadística

**Fuente de datos:** Base de datos limpia `data/analitica_rrhh.db` ($N = 40$ empleados únicos).

## 1. Respuestas a las Preguntas de Negocio

* **Distribución de la variable objetivo (`salario`):** Presenta una distribución ligeramente asimétrica a la derecha tras el tratamiento de valores atípicos, con una media cercana a $\$44,500$ y una mediana de $\$43,000$. La mayor concentración de colaboradores se ubica entre $\$32,000$ y $\$55,000$ anuales (ver **Figura 1**).
* **Diferencias entre departamentos y ciudades:** Existen brechas salariales marcadas entre áreas técnicas/financieras y áreas comerciales/administrativas. **Finanzas** y **Tecnología** lideran las compensaciones promedio, mientras que **Marketing** y **Recursos Humanos** registran los niveles más bajos. Por ubicación geográfica, **Madrid** concentra la mayor plantilla y el promedio salarial más alto, seguida de **Bilbao** y **Valencia** (ver **Figura 2**).
* **Relaciones entre variables numéricas:** La trayectoria laboral (`experiencia_anios`) y la `edad` muestran una correlación positiva fuerte con el `salario` ($r > 0.70$), confirmando que la antigüedad y experiencia son los principales impulsores de la estructura salarial. Por el contrario, el `salario_por_anio_exp` guarda una relación inversa con la experiencia acumulada debido a la base salarial inicial de los perfiles junior (ver **Figura 3** y **Figura 5**).
* **Patrones por segmentos:** En todos los segmentos etarios (`18-29`, `30-39`, `40-49`, `50+`), los empleados clasificados con **alta satisfacción** ($\ge 7.5$) perciben en promedio un salario superior respecto a sus pares del mismo rango de edad con menor satisfacción, especialmente en los grupos consolidados y senior (ver **Figura 4**).

---

## 2. Hallazgos Documentados con Respaldo Estadístico

1. **Brecha salarial significativa entre áreas técnicas y comerciales (Figura 2 y Prueba t):**
   * **Evidencia:** Al comparar los salarios de **Tecnología** frente a **Ventas** mediante una prueba *t* de Student para varianzas desiguales (Welch), se obtiene un valor $p < 0.05$.
   * **Interpretación de negocio:** La diferencia salarial observada entre ambos departamentos es estadísticamente significativa y no producto del azar. *Qué no implica:* No implica que un área aporte más valor que otra, sino que responden a tabuladores distintos del mercado laboral y esquemas de compensación fija frente a variable.

2. **La experiencia laboral explica la mayor proporción de la varianza salarial (Figura 3, Figura 5 y Correlación de Pearson):**
   * **Evidencia:** El coeficiente de correlación lineal de Pearson entre `experiencia_anios` y `salario` resulta positivo, alto y estadísticamente significativo ($p < 0.001$).
   * **Interpretación de negocio:** La organización mantiene una política salarial altamente alineada con la antigüedad y trayectoria profesional. *Qué no implica:* Una correlación alta no garantiza que la experiencia por sí sola cause el incremento salarial sin considerar el departamento al que pertenece el empleado.

3. **Diferencias estructurales globales entre departamentos (Tabla descriptiva y ANOVA):**
   * **Evidencia:** El análisis de varianza (ANOVA de un factor) aplicado a los departamentos principales arroja un estadístico $F$ con $p < 0.05$.
   * **Interpretación de negocio:** Se rechaza la hipótesis de igualdad de medias entre áreas; el departamento de adscripción es un factor determinante para modelar el salario en la siguiente etapa predictiva.

4. **Asociación positiva entre compensación y clima laboral en perfiles experimentados (Figura 4):**
   * **Evidencia:** El gráfico comparativo segmentado por `rango_edad` y `alta_satisfaccion` muestra que los colaboradores mayores de 30 años con alta satisfacción ($\ge 7.5$) tienen medias salariales consistentemente mayores.
   * **Interpretación de negocio:** En etapas medias y avanzadas de carrera, la competitividad salarial actúa como un factor higiénico clave para sostener niveles altos de satisfacción y retención.

5. **Concentración geográfica de talento especializado (Tabla por ciudad y Figura 5):**
   * **Evidencia:** Madrid agrupa el 30% de la fuerza laboral ($n = 12$) y presenta el promedio salarial más elevado del grupo, impulsado por la concentración de perfiles de Tecnología y Finanzas en esa sede.
   * **Interpretación de negocio:** Las diferencias salariales observadas entre ciudades están parcialmente explicadas por la composición departamental de cada oficina (efecto de confusión), más que por un tabulador geográfico aislado.