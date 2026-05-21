'''
Trabajo realizado por:
    Pablo Valenciano
    Steyler Ayala
    
    19/06/2025
    
    Modulo 4: Transformacion y Modelado de Datos

'''

import os
import pandas as pd
from unidecode import unidecode
import matplotlib.pyplot as plt
import time
import numpy as np
from plotnine import*


## Menu de mi propiedad, para seleccion de Opciones
def menu(titulo, opciones):
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # Compatibilidad multiplataforma
        print(f'{titulo}\n')
        for i, opcion in enumerate(opciones, start=1):
            print(f'{i:<3}- {opcion}')
        try:
            choose_option = int(input('> '))
            if 1 <= choose_option <= len(opciones):
                return opciones[choose_option - 1]
            else:
                print("Opción inválida. Intente de nuevo.")
        except ValueError:
            print("Entrada no válida. Ingrese un número.")
        input("Presione Enter para continuar...")
        
# 1. Análisis de las formas de OVNIsmás comunes
# Gráfico: Diagrama de pastel (pie chart)
def FormaOvnis(df):
    # Copia Temporal para no afectar df original
    df_temp = df.copy()
    
    ## Agrupacion por forma
    df_forma = df_temp.groupby(by=['shape'])['city'].count()\
        .reset_index(name='Cuenta')\
        .sort_values('Cuenta', ascending=True)
    
    # Responde la pregunta cuantos hay por forma
    print("Cuantos hay por forma")
    time.sleep(2)
    print(f"{'Forma':<10} -> {'Cuenta':<10}")
    for forma, cuenta in df_forma.values:
        print(f"{forma:<10} -> {cuenta:<10}")
    print(f"{'Total':<10} -> {df_forma['Cuenta'].sum():<10}")
    time.sleep(2)
    # Remplaza valores que sean menos de 400
    df_forma.loc[df_forma["Cuenta"] < 400, "shape"] = "other2"
    # Reagrupamos
    df_forma = df_forma.groupby("shape", as_index=False)["Cuenta"].sum()\
        .sort_values('Cuenta', ascending=True)
    
    # Nueva visualizacion
    print("Cuantos hay por forma luego de reasignar los de menos a 400 a categoria other2")
    time.sleep(2)
    print(f"{'Forma':<10} -> {'Cuenta':<10}")
    for forma, cuenta in df_forma.values:
        print(f"{forma:<10} -> {cuenta:<10}")
    print(f"{'Total':<10} -> {df_forma['Cuenta'].sum():<10}")
    time.sleep(2)
    ## Atributos graficos
    total_cuenta = df_forma['Cuenta'].sum()
    df_forma['pct_total'] = (df_forma['Cuenta'])/total_cuenta*100
    df_forma['pct_total'] = df_forma['pct_total'].round(2)
    labels=df_forma['shape']
    colors = plt.colormaps['tab20'](np.linspace(0, 1, len(df_forma)))
    explode = np.array([0 if i % 2 == 0 else 0.1 for i in range(len(df_forma))])
    # Creando Grafico.
    print("Creando Grafico")
    time.sleep(2)
    plt.figure(figsize=(8, 8))
    plt.pie(
        x=df_forma['pct_total'],
        labels=labels,
        colors=colors,
        explode=explode,
        shadow=True,
        autopct="%.1f%%"
        )
    plt.title("Variacion de formas avistadas")
    plt.legend(
        loc='center left',
        bbox_to_anchor=(1, 0.5),
        title="Formas",
        fontsize=9
    )
    plt.tight_layout()
    plt.savefig("Ejercicio1.png")
    print("Grafico guardado como Ejercicio1.png")
    time.sleep(2)
    
    

# 2.Evolución de los avistamientos a lo largo del tiempo
# Gráfico: Gráfico de barras (barchart)
def AvistamientoTiempo(df):
    # Copia Temporal para no afectar df original
    df_temp = df.copy()
    
    ## Agrupacion por pais y anio
    df_pais = df_temp.groupby(by=['country','year'])['city'].count()\
        .reset_index(name='Cuenta')\
        .sort_values(['country','year'], ascending=[True,True])
    
    ## Cuantos hubo en cada pais por anio
    print("Cantidad de avistamiento en el tiempo")
    time.sleep(2)
    print(f"{'Pais':<6} {'Año':<6} -> {'Cuenta':<10}")
    for pais, anio, cuenta in df_pais.values:
        print(f"{pais:<6} {anio:<6}  -> {cuenta:<10}")
    print(f"{'Total':<14} -> {df_pais['Cuenta'].sum():<10}")
    time.sleep(2)
    
    #Graficacion
    print("Creando Grafico")
    time.sleep(2)
    p = (
        ggplot(df_pais, aes(x='year', y='Cuenta', fill='country'))
        + geom_bar(stat='identity', position='stack')
        + geom_vline(xintercept=1993, linetype='dashed', color='red', size=1)
        + annotate('text', x=1993.5, y=6000, label='Inicio Expendiente X \n Año 1993', color='red', size=10, angle=0)
        + labs(
            title='Avistamientos por Año y País',
            x='Año',
            y='Cantidad de Avistamientos',
            fill='País'
        )
        + theme_bw()
        + theme(
            axis_text_x=element_text(rotation=45, ha='right'),
            legend_position='right',
            figure_size=(10, 6),
            plot_title=element_text(size=14, weight='bold'),
            axis_title_x=element_text(size=12),
            axis_title_y=element_text(size=12)
        )
    )
    p.save("Ejercicio2.png", dpi=300, width=8, height=5)
    print("Grafico guardado como Ejercicio2.png")
    time.sleep(2)
    
    

# 3. Distribución de avistamientos a lo largo del día
# Gráfico: Gráfico de líneas con puntos (line chart + scatterplot)
def AvistamientoDia(df):
    # Copia Temporal para no afectar df original
    df_temp = df.copy()
    #Agrupación por hora y mes
    df_hora_mes = df_temp.groupby(by=['hour', 'month_name_ordered'])['city'].count()\
        .reset_index(name='Cuenta')\
        .sort_values(['month_name_ordered', 'hour'], ascending=[True, True])
    
    # Mostrar la cantidad de avistamientos
    print("Cantidad de avistamientos por hora y mes")
    time.sleep(2)
    print(f"{'Hora':<5} {'Mes':<15} -> {'Cuenta':<10}")
    for hour, month, cuenta in df_hora_mes.values:
        print(f"{hour:<5} {month:<15}  -> {cuenta:<10}")
    print(f"{'Total':<22} -> {df_hora_mes['Cuenta'].sum():<10}")
    time.sleep(2)
    
    # Graficación
    print("Creando Gráfico")
    time.sleep(2)
    p = (
        ggplot(df_hora_mes, aes(x='hour', y='Cuenta', color='month_name_ordered', group='month_name_ordered'))
        + geom_line(size=1)
        + geom_point(size=2)
        + labs(
            title='Distribución de Avistamientos por Hora y Mes',
            x='Hora del Día',
            y='Cantidad de Avistamientos',
            color='Mes'
        )
        + theme_bw()
        + theme(
            axis_text_x=element_text(rotation=45, ha='right'),
            legend_position='right',
            figure_size=(10, 6),
            plot_title=element_text(size=14, weight='bold'),
            axis_title_x=element_text(size=12),
            axis_title_y=element_text(size=12)
        )
    )
    p.save("Ejercicio3.png", dpi=300, width=8, height=5)
    print("Gráfico guardado como Ejercicio3.png")
    time.sleep(2)
    
    
    

# 4. Relación entre la forma del OVNI y la duración del avistamiento
# Gráfico: Boxplotcon jitter(diagrama de cajas y puntos)
def Relacion_Forma_Duracion(df):
    # Copia Temporal para no afectar df original
    df_temp = df.copy()
    
    # Limpieza de datos
    df_temp = df_temp[['shape', 'length_min']].dropna()
    #Creacion de columna logaritmica base 10
    df_temp['log_duration'] = np.log10(df_temp['length_min'])
    
    # Extraccion de medianas por forma
    medianas = (
        df_temp.groupby('shape')['log_duration']
        .median()
        .sort_values()
    )
    # Mostrar la mediana por forma en Log10
    print("Mediana de duración (log10 minutos) por forma de OVNI")
    time.sleep(2)
    print(f"{'Forma':<20} -> {'Mediana log10':<15}")
    for shape, mediana in medianas.items():
        print(f"{shape:<20} -> {mediana:<15.3f}")
    time.sleep(2)
    
    #Ordenar
    orden_shapes = medianas.index.tolist()
    df_temp['shape'] = pd.Categorical(df_temp['shape'], categories=orden_shapes, ordered=True)
    
    #Graficacion
    print("Creando Grafico")
    time.sleep(2)
    p = (
        ggplot(df_temp, aes(x='shape', y='log_duration'))
        + geom_boxplot(outlier_shape=None, fill="#CCCCCC")
        + geom_jitter(aes(color='log_duration'), width=0.2, alpha=0.6)
        + scale_color_gradient(low="blue", high="red")
        + labs(
            title="Duración de Avistamientos por Forma del OVNI",
            x="Forma del OVNI",
            y="Duración (min, escala log10)"
        )
        + theme_bw()
        + theme(
            axis_text_x=element_text(rotation=45, ha='right'),
            plot_title=element_text(size=14, weight='bold'),
            axis_title_x=element_text(size=12),
            axis_title_y=element_text(size=12),
            legend_position='none'
        )
    )
    
    p.save("Ejercicio4.png", dpi=300, width=8, height=5)
    print("Grafico guardado como Ejercicio4.png")
    time.sleep(2)

if __name__ == '__main__':
    print("Iniciando Carga de datos")
    df = pd.read_csv("UFO.csv", dtype={6: str})
    df.columns = [unidecode(col) for col in df.columns]
    df["duration (seconds)"] = df["duration (seconds)"].str.extract(r'(\d+\.?\d*)').astype("float")
    df["datetime"] = df["datetime"].str.replace(" 24:00", " 00:00", regex=False)
    df["datetime"] = pd.to_datetime(df["datetime"], errors='coerce')
    print(df.dtypes)
    print("Carga de de datos realizado")
    input("Presione Enter para continuar...")
    while True:
        var = menu('Seleccione la opcion',['Ejercicio 1','Ejercicio 2','Ejercicio 3','Ejercicio 4','Salir'])
        if var == 'Ejercicio 1':
            FormaOvnis(df)
            input("Presione Enter para continuar...")
        elif var == 'Ejercicio 2':
            AvistamientoTiempo(df)
            input("Presione Enter para continuar...")
        elif var == 'Ejercicio 3':
            AvistamientoDia(df)
            input("Presione Enter para continuar...")
        elif var == 'Ejercicio 4':
            Relacion_Forma_Duracion(df)
            input("Presione Enter para continuar...")
        elif var == 'Salir':
            input("Gracias por usar la herramienta")
            break
        