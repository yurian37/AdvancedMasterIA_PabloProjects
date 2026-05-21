import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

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
        
def CargarDatos(url):
    df = pd.read_excel(url, header=None)
    df.columns = [f'Column{i+1}' for i in range(df.shape[1])]
    return df

def RenombrarColumnas():
    global df
    variables_dict = {
        "Column1": "buying",
        "Column2": "maint",
        "Column3": "doors",
        "Column4": "persons",
        "Column5": "lug_boot",
        "Column6": "safety",
        "Column7": "class"
        }
    df = df.rename(columns=variables_dict)
        
def GraficarBarras(df):
    cat1 = df.iloc[:, 0]
    cat2 = df.iloc[:, 1]
    tabla = pd.crosstab(cat1, cat2)  
    print(tabla)
    
    tabla.plot(kind='bar')
    plt.xlabel("buying")
    plt.ylabel('Frecuencia')
    plt.title('Frecuencia de buying y maint')
    plt.legend(title="maint")
    plt.savefig("Grafico1.png", dpi=300, bbox_inches='tight')
    
def GraficarPastel(df):
    cat3 = df.iloc[:, 2]
    frecuencias = cat3.value_counts()
    plt.figure(figsize=(6,6))
    plt.pie(
        frecuencias,
        labels=frecuencias.index,
        autopct='%1.1f%%',
        startangle = 90
        )
    plt.title('Distribucion de frecuencia de la variable Doors')
    plt.savefig("Grafico2.png", dpi=300, bbox_inches='tight')
    
def GraficarHeatMap(df):
    cat5 = df.iloc[:, 4]
    cat6 = df.iloc[:, 5]
    cat7 = df.iloc[:, 6]
    
    df_sub = pd.DataFrame({
        'lug_boot': cat5,
        'safety': cat6,
        'class': cat7
        })
    
    tabla = df_sub.groupby(by=['lug_boot','safety','class']).size().reset_index(name='Frecuencia')
    print(tabla)
    
    plt.figure(figsize=(20,20))
    def plot_heatmap(data, **kwargs):
        tabla_pivot = data.pivot(index='lug_boot', columns='safety', values='Frecuencia')
        tabla_pivot = tabla_pivot.reindex(index=['small','med','big'], columns=['low','med','high'], fill_value=0)
        sns.heatmap(tabla_pivot, annot=True, fmt='.0f', cmap='viridis', cbar=False, **kwargs)
        
    g = sns.FacetGrid(tabla, col='class', col_wrap=4)
    g.map_dataframe(plot_heatmap)
    
    plt.savefig("Grafico3.png", dpi=300, bbox_inches='tight')
    
if __name__ == '__main__':
    # Definimos las ciudades de interés
    while True:
        var = menu("Seleccione la opcion",["Carga de Datos",
                                           "Análisis Exploratorio",
                                           "Renombrar Columnas", 
                                           "Graficacion",
                                           "Conclusiones",
                                           "Salir"])
        if var == "Carga de Datos":
            df = CargarDatos("car_evaluation.xlsx")
            print(df.columns)
            input("Presione Enter para continuar...")
        elif var == "Salir":
            print("Gracias por usar la herramienta")
            break
        try:
            if var == "Análisis Exploratorio":
                opcion = 0
                while opcion != "Salir":
                    opcion = menu("Seleccione la opcion",["Dimensiones",
                                                          "Informacion General",
                                                          "Valores Faltantes",
                                                          "Valores unicos",
                                                          "Distribucion de variables",
                                                          "Salir"])
                    if opcion == "Dimensiones":
                        print(df.shape)
                        input("Presione Enter para continuar...")
                    elif opcion == "Informacion General":
                        print(df.info())
                        print(df.describe(include=['object']))
                        input("Presione Enter para continuar...")
                    elif opcion == "Valores Faltantes":
                        print(df.isnull().sum())
                        input("Presione Enter para continuar...")
                    elif opcion == "Valores unicos":
                        for col in df.columns:
                            print(col, df[col].nunique())
                        input("Presione Enter para continuar...")
                    elif opcion == "Distribucion de variables":
                        for col in df.columns:
                            print(df[col].value_counts())
                        input("Presione Enter para continuar...")
            elif var == "Renombrar Columnas":
                RenombrarColumnas()
                print('Columnas Cambiadas:')
                print(df.columns)
                input("Presione Enter para continuar...")
            elif var == "Graficacion":
                opcion = 0
                while opcion != "Salir":
                    opcion = menu("Seleccione la opcion",["Grafico 1",
                                                          "Grafico 2",
                                                          "Grafico 3",
                                                          "Salir"])
                    if opcion == "Grafico 1":
                        GraficarBarras(df)
                        input("Presione Enter para continuar...")
                    elif opcion == "Grafico 2":
                        GraficarPastel(df)
                        input("Presione Enter para continuar...")
                    elif opcion == "Grafico 3":
                        GraficarHeatMap(df)
                        input("Presione Enter para continuar...")
            elif var == "Conclusiones":
                opcion = 0
                while opcion != "Salir":
                    opcion = menu("Seleccione la opcion",["Grafico 1",
                                                          "Grafico 2",
                                                          "Grafico 3",
                                                          "EDA",
                                                          "Salir"])
                    if opcion == "Grafico 1":
                        print("Las primeras 2 columnas se encuentran repartidas" 
                              "Equitativamente siendo valores completamente indepedientes unos de otro")
                    elif opcion == "Grafico 2":
                        print("La relacion de puertas en los df estan repartidas "
                              "equitativamente en toda la tabla")
                    elif opcion == "Grafico 3":
                        print("Se observan diferentes correlaciones como class "
                              "unacc y el safety low son bastante alto sin importar "
                              "el lug_boot, el lug boot big es el que mas se encuentra, "
                              "mientras que la class vgood es de las que menos hay")
                    elif opcion == "EDA":
                        print("Hay 7 columnas/variables y 1728 filas")
                        print("Todas las variables son de type object")
                        print("No hay valores nulos en ninguna de la variable")
                        print("Lo maximo de valores unicos es 4 para todas las variables")
                        print("Todas las variables excepto class estan repartidas equitativamente formando el ID unico de cada fila")
                        print('class es la unica variable en la cual posee frecuencias distribuidas para cada categoria')
        except NameError:
            print("No se ha hecho la carga de datos, por favor realizarla")
            input("Presione Enter para continuar...")
        