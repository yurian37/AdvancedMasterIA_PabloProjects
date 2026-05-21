# Databricks notebook source
# MAGIC %md
# MAGIC <center>
# MAGIC   <img src="../assets/immune_logo_flat.PNG" alt="IMMUNE Logo" width="400"/>
# MAGIC </center>
# MAGIC
# MAGIC #### 📘 Data Explosion: Procesamiento distribuido en Big Data
# MAGIC Programa Avanzado en IA & Data Science for Business
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ###### DAY 8 — Data Transformation & Enrichment + Small Challenge 2
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ##### 🗂️ Notebook
# MAGIC `[8_3_small_challenge2_student_success.ipynb]`
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ##### 📑 Content
# MAGIC - **Ingeniería de features** a nivel estudiante con intención de negocio.
# MAGIC - Definición de **KPIs Gold** y agregación por dimensiones (p. ej., `dim_stage_effort`, `participation_level`).
# MAGIC - Uso de **groupBy → agg** para sintetizar métricas y flags de riesgo.
# MAGIC - **Materialización en capa Gold** y breve justificación del valor analítico.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ##### 🔗 Links
# MAGIC - [Google Classroom](https://classroom.google.com/)
# MAGIC - [Databricks Free Edition](https://www.databricks.com/learn/free-edition)
# MAGIC - [Documentación oficial de Spark](https://spark.apache.org/docs/latest/)  
# MAGIC - [Documentación Databricks](https://docs.databricks.com)
# MAGIC - [Documentación PySpark](https://spark.apache.org/docs/latest/api/python/index.html)
# MAGIC - [API Reference PySpark](https://spark.apache.org/docs/latest/api/python/reference/index.html)
# MAGIC - [API Reference DataFrame](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/dataframe.html)
# MAGIC - [API Reference Functions](https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/functions.html)
# MAGIC - [Spark SQL Syntax](https://spark.apache.org/docs/latest/sql-ref-syntax.html)
# MAGIC
# MAGIC ---
# MAGIC

# COMMAND ----------

# ============================================================
# Imports & Utils
# ============================================================
# Purpose:
#   Bring core PySpark dependencies and load shared helpers.
#
# --- Imports ---
from pyspark.sql import functions as F
from pyspark.sql import types as T

print("✅ Imports loaded")

# COMMAND ----------

# MAGIC %md
# MAGIC ###Remember has utils folder in location ../ of those file

# COMMAND ----------

# MAGIC %run ../utils/config_tables

# COMMAND ----------

# MAGIC %run ../utils/standardization_dicts

# COMMAND ----------

# MAGIC %run ../utils/enrichment_io_utils

# COMMAND ----------

# --- Cheking Helpers ---

expected_helpers = ["TABLE_CONFIGS", "STANDARDIZATION_MAPS", "load_table"]

missing = [h for h in expected_helpers if h not in globals()]
if missing:
    print(f"❌ Missing helpers: {missing}")
else:
    print("✅ All expected helpers loaded")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 🧠 Small Challenge 2 — Feature Design Rules
# MAGIC
# MAGIC Your task:  
# MAGIC - **Step 1:** Create **2 new student-level features** with clear business intent.  
# MAGIC - **Step 2:** Aggregate them into a **Gold KPI table**, grouping by dimensions such as `dim_stage_effort`, `participation_level`, or `attendance_flag`.  
# MAGIC - **Step 3:** Persist the result in `workspace.gold.student_success_kpis`.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### ✅ Examples (inspiration only)
# MAGIC
# MAGIC **Student-level features**
# MAGIC 1. `resilience_index = total_score / (1 + stress_risk_index_cohort)`  
# MAGIC    *Business rationale:* measures how well a student performs academically compared to their exposure to stress. A higher score means the student is coping better than expected.  
# MAGIC
# MAGIC 2. `balanced_student_flag = (study_efficiency > 3 AND cohort_avg_stress_index < 3)`  
# MAGIC    *Business rationale:* flags students who study efficiently and belong to cohorts with low stress. Useful to identify profiles of “well-balanced” students.  
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Gold-level KPIs (aggregated features)**  
# MAGIC 1. `avg_resilience_index per dim_stage_effort`  
# MAGIC    *How to calculate:*  
# MAGIC    - Group students by `dim_stage_effort`.  
# MAGIC    - Compute the average of `resilience_index` in each group.  
# MAGIC    *Business rationale:* shows which academic stages/effort groups demonstrate stronger resilience. Helps detect stages needing more support.  
# MAGIC
# MAGIC 2. `pct_at_risk_students per participation_level`  
# MAGIC    *How to calculate:*  
# MAGIC    - First, define `at_risk_flag = (resilience_index < threshold)` at student level.  
# MAGIC    - Group students by `participation_level`.  
# MAGIC    - Calculate `(SUM(at_risk_flag) / COUNT(*)) * 100` for each group.  
# MAGIC    *Business rationale:* highlights whether low/medium/high participation correlates with a higher percentage of at-risk students.  
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ### Deliverable
# MAGIC - A **Gold Delta table** `workspace.gold.student_success_kpis` containing:
# MAGIC   - Student-level new features.  
# MAGIC   - Aggregated KPIs grouped by meaningful dimensions.  
# MAGIC - A **short justification (2–3 sentences)** of why your chosen features/KPIs matter when shown in a dashboard.  
# MAGIC

# COMMAND ----------

# 🧩 Student Work Area (START HERE)
# Load Table
df_stud_enriched_proj = load_table(spark, "student_enriched_projection", TABLE_CONFIGS)

# COMMAND ----------

# Goal:
#  1) Create at least 2 student-level features (examples included).
# Add Student-level features
df_stud_enriched_proj = (
    df_stud_enriched_proj
    .withColumn("resilience_index", F.expr("total_score / (1 + stress_risk_index_cohort)"))
    .withColumn("balanced_student_flag", F.expr("IF(study_efficiency > 3 AND cohort_avg_stress_index < 3, 1, 0)"))
)
display(df_stud_enriched_proj.limit(10))

print(f"✅ Student-level features added")
print(df_stud_enriched_proj.select("resilience_index").describe().show())

total_filas = df_stud_enriched_proj.count()
df_stud_enriched_proj.groupBy("balanced_student_flag").count() \
    .withColumn("porcentaje", (F.col("count") / total_filas) * 100) \
    .show()

# COMMAND ----------

# MAGIC %md
# MAGIC Problema: Aqui se ve un problema en balanced student_flag en todos los datos es 0. <br>
# MAGIC Razon: cohort_avg_stress_index nunca es menor a 3. Los valores van de 3.05 a 3.55

# COMMAND ----------

#  2) Build at least 2 Gold KPIs using simple groupBy → agg (examples included).
# avg_resilience_index per dim_stage_effort

# Order desired
order = ["low_effort", "mid_effort", "high_effort"]

# Logic by order
sort_expression = (
    F.when(F.col("dim_stage_effort") == "low_effort", 1)
    .when(F.col("dim_stage_effort") == "mid_effort", 2)
    .when(F.col("dim_stage_effort") == "high_effort", 3)
    .otherwise(4) # Not in list at the end
)

df_avg_resilience_index_per_dim_stage_effort = (
    df_stud_enriched_proj
    .groupBy("dim_stage_effort")
    .agg(F.avg("resilience_index").alias("avg_resilience_index_per_dim_stage_effort"))
    
    # 2. apply sort
    .orderBy(sort_expression)
)

display(df_avg_resilience_index_per_dim_stage_effort)









# COMMAND ----------

#  pct_at_risk_students per participation_level

# Order desired
order = ["low_effort", "medium", "high"]

# Logic by order
sort_expression = (
    F.when(F.col("participation_level") == "low_effort", 1)
    .when(F.col("participation_level") == "mid_effort", 2)
    .when(F.col("participation_level") == "high_effort", 3)
    .otherwise(4) # Not in list at the end
)
# Get the average resilience as threshold
avg_resilience = df_stud_enriched_proj.select(F.avg("resilience_index")).first()[0]


df_pct_at_risk_students_per_participation_level = (
    df_stud_enriched_proj
    .withColumn("at_risk_flag", F.expr(f"IF(resilience_index < {avg_resilience}, 1, 0)"))
    .groupBy("participation_level")
    .agg(
        ((F.sum("at_risk_flag") / F.count("*")) * 100).alias("pct_at_risk_students_per_participation_level")
    )
    
    # 2. apply sort
    .orderBy(sort_expression)
)
display(df_pct_at_risk_students_per_participation_level)

# COMMAND ----------

# Join both Dataframes

df_joined = df_stud_enriched_proj.join(df_avg_resilience_index_per_dim_stage_effort, on="dim_stage_effort", how="left")
df_joined = df_joined.join(df_pct_at_risk_students_per_participation_level, on="participation_level", how="left")

display(df_joined.limit(10))

# COMMAND ----------

df_gold_kpi = (
    df_joined
    .select(
        "student_id","total_score","attendance_percentage","class_participation","study_efficiency","attendance_flag","engagement_index","cohort_avg_stress_index","cohort_avg_peer_pressure","cohort_avg_academic_pressure","cohort_avg_bad_habits","stress_risk_index_cohort","processed_at","resilience_index","balanced_student_flag","dim_stage_effort","avg_resilience_index_per_dim_stage_effort","participation_level","pct_at_risk_students_per_participation_level")
)
display(df_gold_kpi.limit(10))

# COMMAND ----------

# MAGIC %md
# MAGIC Borrar la tabla de dar problemas de ser necesario

# COMMAND ----------

# MAGIC %sql
# MAGIC Use workspace.gold;
# MAGIC drop table student_success_kpis;

# COMMAND ----------

# MAGIC %md
# MAGIC Guardar los resultados

# COMMAND ----------

#  3) Persist your results.

(df_gold_kpi
    .write
    .mode("overwrite")
    .format("delta")
    .saveAsTable("workspace.gold.student_success_kpis"))

# COMMAND ----------

# MAGIC %md
# MAGIC #Justificación
# MAGIC
# MAGIC Caracteristicas Y KPI usados por la recomendacion donde las caracteristicas: resilience_index y balanced_student_flag. El cual el primero de ellos se usa para medir que tan bien cada estudiante en comparación a su nivel de estres. Un mayor valor significa que le esta yendo mejor que lo esperado. Mientras el segundo compara entre la eficencia que este tiene y si mantiene niveles de estres bajo en busca de un estudiante balanceado sobrellevando los examenes teniendo niveles de estres bajo. Y con respecto a los KPIs que se reflejan en la tabla final son  dos agrupaciones (avg_resilience_index per dim_stage_effort, pct_at_risk_students per participation_level) en la cual se clasifican por tres niveles: low, medium y high Y se mostrara tambien el promedio agrupado en cada estudiante de alguna de las caracteristicas numericas, esto con el objetivo de comparar el score de cada estudiante con la agregación seleccionada en el primer caso contra el promedio del resilence_index y en segundo el porcentaje que estan en riesgo de perder el curso.
# MAGIC
# MAGIC
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ---
# MAGIC
# MAGIC ## ✅ All done
# MAGIC
# MAGIC Has llegado al final de este notebook.  
# MAGIC 👉 Cuando quieras, continúa con la siguiente actividad o lab.
# MAGIC
# MAGIC