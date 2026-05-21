
## Librerias a Usar
import os # Acceso a archivos
import threading ## Procedimiento hilos, para dar seguimiento a la carga
import pandas as pd ## Libreria para usar df
from unidecode import unidecode ## Libreria de limpieza
from tqdm import tqdm ##Visualizacion de Carga
from queue import Queue ## Visualizacion de Carga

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
        

## Funcion que sera llamada para cargar multiples archivos
def cargar_archivo(nombre, archivo, queue, lock, progress):
    try:
        df_seleccionado = pd.read_excel(archivo)
        ## Limpieza de datos
        df_seleccionado.columns = [unidecode(col) for col in df_seleccionado.columns]
        df_seleccionado.columns = df_seleccionado.columns.str.lower().str.strip()
        df_seleccionado['local'] = df_seleccionado['local'].str.extract(r'^(.*?)\s*\(')[0].str.upper()
        df_seleccionado = df_seleccionado.dropna(subset=['numero']) 
        ## Muestra de que se carga 1 a 1.
        with lock:
            queue.put(df_seleccionado)
            progress.update(1)
    #En caso de no encontrar archivo, indicar si falta alguno
    except Exception as e:
        print(f"Error al cargar {archivo}: {e}")

## Crear el Dataframe, segun lo que se ocupe, sea local por provincia o global, los analisis varian si se agrupa o no
def SeleccionarDataFrame():
    df = pd.DataFrame()
    todos = False
    
    # En caso de nueva data, solo es cuestion de cambiar esto y el diccionario de provincias y ya funciona para mas.
    seleccion = menu("Seleccione donde se quiere aplicar analisis",
                     ["Barcelona", "Malasaña", "Mallorca", "Pozuelo", "Valencia", "Todos"])

    ## Diccionario de archivos
    provincias = {
        "Barcelona": "barcelona.xlsx",
        "Malasaña": "malasaña.xlsx",
        "Mallorca": "mallorca.xlsx",
        "Pozuelo": "pozuelo.xlsx",
        "Valencia": "valencia.xlsx"
    }

    ## Para cargar todo el df
    if seleccion == "Todos":
        queue = Queue()
        lock = threading.Lock()
        threads = []

        print("Cargando archivos, por favor espere...\n")
        with tqdm(total=len(provincias), desc="Progreso", ncols=70) as progress:
            for nombre, archivo in provincias.items():
                t = threading.Thread(target=cargar_archivo, args=(nombre, archivo, queue, lock, progress))
                threads.append(t)
                t.start()

            for t in threads:
                t.join()

        # Combinar todos los DataFrames
        while not queue.empty():
            df = pd.concat([df, queue.get()], ignore_index=True)
        todos = True

    # Para cargar solo una especifica provincia.
    elif seleccion in provincias:
        archivo = provincias[seleccion]
        print(f"Cargando {archivo}...\n")
        df_seleccionado = pd.read_excel(archivo)
        df_seleccionado.columns = [unidecode(col) for col in df_seleccionado.columns]
        df_seleccionado.columns = df_seleccionado.columns.str.lower().str.strip()
        df_seleccionado['local'] = df_seleccionado['local'].str.extract(r'^(.*?)\s*\(')[0].str.upper()
        df_seleccionado = df_seleccionado.dropna(subset=['numero'])
        df = pd.concat([df, df_seleccionado], ignore_index=True)

    else:
        print("Selección no válida")
    # Retorna la df que se da, y un booleano que se uso todos o no, esto para cuestiones que requieren multiples ubicaciones.
    return df, todos

# ¿Cuál es el patrón temporal de las ventas en Barcelona, Valencia, Pozuelo, Mallorca y Malasaña a lo largo de los días y año?
def PatronTemporal(df):
    # Copiamos df para no modificar el original
    df_temp = df.copy()

    # Agrupamos: número de líneas de venta por fecha y ciudad
    resumen = df_temp.groupby(['fecha', 'local']).size().reset_index(name='num_ventas')

    # Hacemos pivot para que las ciudades sean columnas
    df_pivot = resumen.pivot(index='fecha', columns='local', values='num_ventas')

    # Opcional: rellenamos con 0 donde no haya ventas ese día
    df_pivot = df_pivot.fillna(0).astype(int)

    # Opcional: ordenamos fechas
    df_pivot = df_pivot.sort_index()

    return df_pivot
    
# ¿Existen variaciones estacionales o eventos especiales que impacten significativamente las ventas en cada ubicación?
def EventosEspeciales(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Agrupamos: número de líneas de venta por fecha y ciudad
    resumen = df_temp.groupby(['fecha', 'local']).size().reset_index(name='num_ventas')

    # Pivot table: fechas como índice, ciudades como columnas
    df_pivot = resumen.pivot(index='fecha', columns='local', values='num_ventas')

    # Rellenamos con 0 ventas cuando no haya ventas ese día
    df_pivot = df_pivot.fillna(0).astype(int)

    # Ordenamos las fechas
    df_pivot = df_pivot.sort_index()

    # Calculamos % de variación día a día
    df_pct_change = df_pivot.pct_change() * 100  # en porcentaje

    # Ahora recorremos para imprimir los eventos especiales. Una mejora de 200% es de mencionar, 
    # una reducion de un 75% tambien se menciona.
    # Si se alcanza -100, es que dia no se logro vender nada ese dia
    # Si es inf, es que abrio luego de un dia con ventas
    for ciudad in df_pct_change.columns:
        for fecha, cambio in df_pct_change[ciudad].items():
            if pd.isna(cambio):
                continue  # No hacemos nada con NaN
            elif cambio == float('inf'):
                print(f"La ciudad {ciudad}, sale de un día con 0 ventas en la fecha {fecha.date()}")
            elif cambio >= 200:
                print(f"Se alcanzó un crecimiento de {cambio:.1f}% en {ciudad} en la fecha {fecha.date()}")
            elif cambio == -100:
                print(f"La ciudad {ciudad}, no vendio nada luego de un dia de ventas en la fecha {fecha.date()}")
            elif cambio <= -75:
                print(f"Se alcanzó un decrecimiento de {cambio:.1f}% en {ciudad} en la fecha {fecha.date()}")

    # Finalmente devolvemos el df de % cambio para uso adicional
    return df_pct_change

    
# ¿Cómo se comparan las ventas totales y promedios entre las cinco ubicaciones?
def Ventastotalespromedios(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Agrupamos: número de líneas de venta por fecha y ciudad
    resumen = df_temp.groupby(['fecha', 'local']).size().reset_index(name='num_ventas')

    # Ahora preparamos las métricas:

    # Ventas totales por ciudad
    ventas_totales = resumen.groupby('local')['num_ventas'].sum()

    # Ventas promedio por día por ciudad
    ventas_promedio = resumen.groupby('local')['num_ventas'].mean()

    # Combinamos en un dataframe final
    df_resultado = pd.DataFrame({
        'Ventas Totales': ventas_totales,
        'Ventas Promedio por Día': ventas_promedio
    })

    #Ordenamos por ventas totales, de mayor a menor
    df_resultado = df_resultado.sort_values(by='Ventas Totales', ascending=False)

    return df_resultado

# ¿Cuál es la distribución de clientes y cuáles son los productos más populares en cada ubicación?
def Productosmaspopulares(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Distribución de clientes: número de clientes distintos por ciudad
    df_clientes = df_temp.groupby('local')['cliente'].nunique().reset_index()
    df_clientes.columns = ['Ciudad', 'Clientes Distintos']

    # Productos más populares: top productos por ciudad (por cantidad total vendida)
    resumen_productos = df_temp.groupby(['local', 'producto'])['cantidad'].sum().reset_index()

    # Para obtener el top 3 de productos por ciudad.
    top_productos = resumen_productos.groupby('local', group_keys=False).apply(
        lambda x: x.sort_values('cantidad', ascending=False).head(3)
    ).reset_index(drop=True)

    # Renombramos columnas para claridad
    top_productos.columns = ['Ciudad', 'Producto', 'Cantidad Total Vendida']

    # Devolvemos ambos resultados en un diccionario
    return {
        'distribucion_clientes': df_clientes,
        'productos_mas_populares': top_productos
    }
    
# ¿Cómo afectan los descuentos al aumento de las ventas en cada ubicación?
def Efectodescuento(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Agrupacion por ciudad y %dto y calculmos la suma de la cantidad
    resumen_descuento = df_temp.groupby(['local', 'dto. %'])['cantidad'].sum().reset_index()

    # Renombramos columnas para claridad
    resumen_descuento.columns = ['Ciudad', '% Descuento', 'Cantidad Total Vendida']

    # Ordenar por ciudad y por % descuento
    resumen_descuento = resumen_descuento.sort_values(['Ciudad', '% Descuento'])

    return resumen_descuento

# ¿Cuáles son los tipos de descuentos más utilizados y cuál es su impacto en los ingresos?
def Impactodescuento(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Nos quedamos con dto. % y base
    # Agrupamos por dto. %
    resumen_descuento = df_temp.groupby('dto. %').agg(
        Numero_de_Lineas=('dto. %', 'count'),
        Ingresos_Totales_Base=('base', 'sum')
    ).reset_index()

    # Ordenamos por ingresos totales, de mayor a menor (opcional)
    resumen_descuento = resumen_descuento.sort_values(by='Ingresos_Totales_Base', ascending=False)

    # Renombramos columna dto. %
    resumen_descuento = resumen_descuento.rename(columns={'dto. %': '% Descuento'}).sort_values('% Descuento')

    return resumen_descuento
    
# ¿Existe variación significativa en los precios de productos similares entre las ubicaciones?
def VariacionPrecios(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Agrupamos por producto y ciudad.
    resumen_precios = df_temp.groupby(['producto', 'local']).agg(
        Precio_Minimo=('precio', 'min'),
        Precio_Promedio=('precio', 'mean'),
        Precio_Maximo=('precio', 'max')
    ).reset_index()

    # Renombramos columnas para claridad
    resumen_precios = resumen_precios.rename(columns={
        'producto': 'Producto',
        'local': 'Ciudad'
    })

    # Ordenar por producto y ciudad
    resumen_precios = resumen_precios.sort_values(['Producto', 'Ciudad'])

    return resumen_precios

    
# ¿Qué diferencias estratégicas en precios pueden identificarse entre Barcelona, Valencia, Pozuelo, Mallorca y Malasaña?
def EstrategiasPrecio(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Precios promedio por producto y ciudad
    resumen_producto_ciudad = df_temp.groupby(['producto', 'local']).agg(
        Precio_Promedio=('precio', 'mean')
    ).reset_index()

    # Renombras columnas para claridad
    resumen_producto_ciudad = resumen_producto_ciudad.rename(columns={
        'producto': 'Producto',
        'local': 'Ciudad'
    })

    # Asignar ranking dentro de cada producto
    # Para cada producto, rankear las ciudades de más caro (1) a más barato (n)
    resumen_producto_ciudad['Ranking'] = resumen_producto_ciudad.groupby('Producto')['Precio_Promedio'] \
        .rank(method='dense', ascending=False).astype(int)

    #Conteo de rankings por ciudad
    conteo_ranking_por_ciudad = resumen_producto_ciudad.groupby(['Ciudad', 'Ranking']) \
        .size().unstack(fill_value=0)

    # Ordenamos las columnas por Ranking
    conteo_ranking_por_ciudad = conteo_ranking_por_ciudad.sort_index(axis=1)

    # Devolvemos ambos dataframes en un diccionario
    return {
        'resumen_producto_ciudad': resumen_producto_ciudad,
        'conteo_ranking_por_ciudad': conteo_ranking_por_ciudad
    }

  
# ¿Cuáles son los productos más vendidos en cada ubicación?
def Productosmasvendidos(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Agrupamos por ciudad y producto, sumamos cantidad vendida
    resumen_productos = df_temp.groupby(['local', 'producto']).agg(
        Unidades_Vendidas=('cantidad', 'sum')
    ).reset_index()

    # Renombramos columnas para claridad
    resumen_productos = resumen_productos.rename(columns={
        'local': 'Ciudad',
        'producto': 'Producto'
    })

    # Añadimos columna Ranking dentro de cada Ciudad
    resumen_productos['Ranking'] = resumen_productos.groupby('Ciudad')['Unidades_Vendidas'] \
        .rank(method='dense', ascending=False).astype(int)

    # Filtramos solo top 3 por ciudad
    resumen_productos_top = resumen_productos[resumen_productos['Ranking'] <= 3]

    # Ordenamos: por ciudad y ranking ascendente
    resumen_productos_top = resumen_productos_top.sort_values(['Ciudad', 'Ranking'])

    return resumen_productos_top


# ¿Cómo varía la popularidad de los productos a lo largo de diferentes meses y días en cada ubicación?
def PopularidadTiempo(df):
    # Copia del df para no modificar el original
    df_temp = df.copy()

    # Creamos columna Mes (1-12)
    df_temp['Mes'] = df_temp['fecha'].dt.month

    # Creamos columna Día de la semana
    df_temp['Día_Semana'] = df_temp['fecha'].dt.weekday + 1

    # Popularidad por MES y ciudad
    resumen_mes = df_temp.groupby(['local', 'Mes', 'producto']).agg(
        Unidades_Vendidas=('cantidad', 'sum')
    ).reset_index()

    resumen_mes = resumen_mes.rename(columns={
        'local': 'Ciudad',
        'producto': 'Producto'
    })

    # Popularidad por DÍA DE LA SEMANA y ciudad
    resumen_dia_semana = df_temp.groupby(['local', 'Día_Semana', 'producto']).agg(
        Unidades_Vendidas=('cantidad', 'sum')
    ).reset_index()

    resumen_dia_semana = resumen_dia_semana.rename(columns={
        'local': 'Ciudad',
        'producto': 'Producto'
    })

    # Ordenamos para que sea más legible
    resumen_mes = resumen_mes.sort_values(['Producto','Mes', 'Ciudad'], ascending=[True, True, True])
    resumen_dia_semana = resumen_dia_semana.sort_values(['Producto','Día_Semana', 'Ciudad'], ascending=[True, True, True])

    # Devolvemos ambos dataframes en un diccionario
    return {
        'popularidad_por_mes': resumen_mes,
        'popularidad_por_dia_semana': resumen_dia_semana
    }
    
# ¿Existen clientes que han realizado compras en más de una ubicación?
def ClientesViajeros(df):
    # Copiamos el dataframe para no modificar el original
    df_temp = df.copy()

    # Agrupamos por CIF, obtenemos nombre del cliente y lista de ciudades únicas
    clientes_ubicaciones = df_temp.groupby('cif').agg({
        'cliente': 'first',
        'local': lambda x: sorted(set(x))
    }).reset_index()

    # Contamos cuántas ciudades distintas tiene cada CIF
    clientes_ubicaciones['num_ciudades'] = clientes_ubicaciones['local'].apply(len)

    # Filtramos solo los que tienen más de una ciudad → clientes viajeros
    clientes_viajeros = clientes_ubicaciones[clientes_ubicaciones['num_ciudades'] > 1]

    # Imprimimos resultados
    for _, row in clientes_viajeros.iterrows():
        print(f"CIF: {row['cif']}\nCliente: {row['cliente']}\nCiudades: {', '.join(row['local'])}\n")

    return clientes_viajeros[['cif', 'cliente', 'local']]

    
# ¿Cómo contribuyen estos clientes a las ventas totales y cuál es su comportamiento de compra en diferentes ubicaciones?
def ComportamientoClienteViajero(df):
    # Copiamos el df para no modificar el original
    df_temp = df.copy()

    #Identificamos clientes viajero
    clientes_ubicaciones = df_temp.groupby('cif').agg({
        'cliente': 'first',
        'local': lambda x: sorted(set(x))
    }).reset_index()

    # Contamos en cuántas ciudades ha comprado cada CIF
    clientes_ubicaciones['num_ciudades'] = clientes_ubicaciones['local'].apply(len)

    # Filtramos solo clientes con más de una ciudad → viajeros
    clientes_viajeros = clientes_ubicaciones[clientes_ubicaciones['num_ciudades'] > 1]

    # Lista de CIF viajeros
    lista_cif_viajeros = clientes_viajeros['cif'].tolist()

    # Filtramos el df solo con líneas de estos clientes viajeros
    df_viajeros = df_temp[df_temp['cif'].isin(lista_cif_viajeros)]

    # Contribución a ventas totales
    total_ventas_global = df_temp['total'].sum()
    total_ventas_viajeros = df_viajeros['total'].sum()

    porcentaje_contribucion = (total_ventas_viajeros / total_ventas_global) * 100

    print(f"\nLos clientes viajeros contribuyen con el {porcentaje_contribucion:.10f}% de las ventas totales.\n")

    # Comportamiento de compra por ciudad
    resumen_viajeros = df_viajeros.groupby(['cif', 'cliente', 'local']).agg(
        Total_Ventas=('total', 'sum'),
        Num_Tickets=('numero', pd.Series.nunique),  # nº tickets distintos
    ).reset_index()

    # Calculamos el ticket promedio
    resumen_viajeros['Ticket_Promedio'] = resumen_viajeros['Total_Ventas'] / resumen_viajeros['Num_Tickets']

    # Ordenamos por CIF, Ciudad
    resumen_viajeros = resumen_viajeros.sort_values(['cif', 'local'])

    return resumen_viajeros

    
# ¿Cuál es la duración promedio de una transacción? (Calcula la diferencia entre la fecha de creación y la fecha de venta).
def PromedioTranscacciones(df):
    # Copiamos el df para no modificar el original
    df_temp = df.copy()

    # Aseguramos que ambas columnas son de tipo datetime
    df_temp['fecha'] = pd.to_datetime(df_temp['fecha'])
    df_temp['fecha creacion'] = pd.to_datetime(df_temp['fecha creacion'])

    # Calculamos la diferencia
    df_temp['duracion_horas'] = (df_temp['fecha creacion'] - df_temp['fecha']).dt.total_seconds() / 3600

    # Filtramos solo duraciones positivas (fecha creacion >= fecha)
    df_temp = df_temp[df_temp['duracion_horas'] >= 0]
    
    print(df_temp)

    # Calculamos métricas
    promedio_duracion = df_temp['duracion_horas'].mean()
    mediana_duracion = df_temp['duracion_horas'].median()
    min_duracion = df_temp['duracion_horas'].min()
    max_duracion = df_temp['duracion_horas'].max()

    # Imprimimos resultados
    print(f"Duración promedio de una transacción: {promedio_duracion:.2f} horas")
    print(f"Duración mediana de una transacción: {mediana_duracion:.2f} horas")
    print(f"Duración mínima de una transacción: {min_duracion:.2f} horas")
    print(f"Duración máxima de una transacción: {max_duracion:.2f} horas")

    # Devolvemos el dataframe con la columna 'duracion_horas' si quieres inspeccionarlo
    return df_temp[['fecha creacion', 'fecha', 'duracion_horas']]

# ¿En qué día de la semana se realizan más ventas en promedio?
def VentasDiaSemana(df):
    # Copiamos el df para no modificar el original
    df_temp = df.copy()

    # Creamos las columnas y convertimos
    df_temp['fecha'] = pd.to_datetime(df_temp['fecha'])
    df_temp['dia_semana'] = df_temp['fecha'].dt.day_name().str.upper()

    # Agrupamos por provincia + día
    ventas_dia = df_temp.groupby(['local', 'fecha', 'dia_semana'])['total'].sum().reset_index(name='total_dia')

    # Promedio por día en cada provincia
    promedio_dia = ventas_dia.groupby(['local', 'dia_semana'])['total_dia'].mean().reset_index()

    # Agregamos una "provincia ficticia" GLOBAL, que es el uso del df completo sin agrupar
    ventas_dia_global = df_temp.groupby(['fecha', 'dia_semana'])['total'].sum().reset_index(name='total_dia')
    promedio_dia_global = ventas_dia_global.groupby('dia_semana')['total_dia'].mean().reset_index()
    promedio_dia_global['local'] = 'GLOBAL'

    # Concatenamos ambos
    promedio_dia_full = pd.concat([promedio_dia, promedio_dia_global], ignore_index=True)

    # Obtenemos día con mayor promedio por ciudad
    top_dia = promedio_dia_full.sort_values(['local', 'total_dia'], ascending=[True, False]) \
                               .groupby('local').first().reset_index()

    # Renombramos columnas
    top_dia = top_dia.rename(columns={
        'local': 'Ciudad',
        'dia_semana': 'Día de mayor venta (promedio)',
        'total_dia': 'Monto promedio (€)'
    })

    return top_dia

  
# ¿Cuáles son los meses con las ventas más altas y más bajas?
def MesesBuenosMalos(df):
    # Copiamos el df para no modificar el original
    df_temp = df.copy()
    
    # Creamos las columnas y convertimos
    df_temp['fecha'] = pd.to_datetime(df_temp['fecha'])
    df_temp['mes_numero'] = df_temp['fecha'].dt.month
    df_temp['mes_nombre'] = df_temp['fecha'].dt.month_name().str.upper()

    # Agrupacion de Provincias y meses
    ventas_mes = df_temp.groupby(['local', 'mes_numero', 'mes_nombre'])['total'].sum().reset_index(name='total_mes')

    # GLOBAL
    ventas_mes_global = df_temp.groupby(['mes_numero', 'mes_nombre'])['total'].sum().reset_index(name='total_mes')
    ventas_mes_global['local'] = 'GLOBAL'

    # Concatenamos
    ventas_mes_full = pd.concat([ventas_mes, ventas_mes_global], ignore_index=True)

    # Calculamos para cada provincia
    resultado = []

    # Proveemos la forma de como mostrar los resultados
    for ciudad, df_ciudad in ventas_mes_full.groupby('local'):
        mes_max = df_ciudad.loc[df_ciudad['total_mes'].idxmax()]
        mes_min = df_ciudad.loc[df_ciudad['total_mes'].idxmin()]

        resultado.append({
            'Ciudad': ciudad,
            'Mes con más ventas': mes_max['mes_nombre'],
            'Monto más alto (€)': mes_max['total_mes'],
            'Mes con menos ventas': mes_min['mes_nombre'],
            'Monto más bajo (€)': mes_min['total_mes']
        })

    df_resultado = pd.DataFrame(resultado)

    return df_resultado


   
# ¿Cuál es el porcentaje de descuento promedio en relación con el precio original de los productos?
def DescuentosRelativos(df):
    
    # Copia del df original
    df_temp = df.copy()

    # Evitamos división por 0 o valores faltantes
    df_temp = df_temp[df_temp['precio'] > 0]

    # Calculamos % de descuento relativo
    df_temp['descuento_relativo_%'] = (df_temp['dto. eur'] / df_temp['precio']) * 100

    # Eliminamos valores nulos o infinitos
    df_temp = df_temp[df_temp['descuento_relativo_%'].notna() & (df_temp['descuento_relativo_%'] != float('inf'))]

    # Agrupamos por provincia
    resumen_provincia = df_temp.groupby('local')['descuento_relativo_%'].mean().reset_index()
    resumen_provincia = resumen_provincia.rename(columns={
        'ciudad_clean': 'Provincia',
        'descuento_relativo_%': 'Descuento Promedio (%)'
    })

    # Cálculo global
    descuento_global = df_temp['descuento_relativo_%'].mean()
    resumen_global = pd.DataFrame({
        'Provincia': ['GLOBAL'],
        'Descuento Promedio (%)': [descuento_global]
    })

    # Concatenamos
    resumen_final = pd.concat([resumen_provincia, resumen_global], ignore_index=True)

    # Redondeamos para presentación
    resumen_final['Descuento Promedio (%)'] = resumen_final['Descuento Promedio (%)'].round(5)

    # Mostrar resultado
    print("\nPorcentaje de descuento promedio relativo al precio:")

    return resumen_final

   
# Crear una columna que indique si una venta tuvo un descuento y que porcentaje de ventas tuvieron descuento?
def CrearColumnaDescuentoValidez(df):
    # Asumimos que la columna "dto. eur" contiene el valor del descuento en euros
    df['tiene_descuento'] = df['dto. eur'].fillna(0) > 0
    # Mensaje de confirmación
    print("Columna 'tiene_descuento' creada correctamente.")

    # Calculamos el porcentaje de ventas con descuento
    total_ventas = len(df)
    ventas_con_descuento = df['tiene_descuento'].sum()
    porcentaje = (ventas_con_descuento / total_ventas) * 100

    # Redondeamos para presentación
    porcentaje = round(porcentaje, 5)
    
    # Imprimimos el resultado
    print(f"Ventas con descuento: {ventas_con_descuento} de {total_ventas} ({porcentaje}%)")


# Crear una columna de ganancia neta restando el costo de los productos al total    
def CrearColumnaGananciaNeta(df):
    # Calculamos ganancia neta por línea de venta
    df['ganancia_neta'] = df['total'] - (df['precio coste'] * df['cantidad'])

    # Mensaje de confirmación
    print("Columna 'ganancia_neta' creada correctamente.")

 
# Crear una columna que clasifique las ventas como "Alta", "Media" o "Baja" según el monto total
def CrearColumnaClasificacionVenta(df):
    # Calculamos percentiles del total
    q1 = df['total'].quantile(0.25)
    q3 = df['total'].quantile(0.75)

    # Función auxiliar para clasificar
    def clasificar(monto):
        if monto >= q3:
            return 'Alta'
        elif monto >= q1:
            return 'Media'
        else:
            return 'Baja'

    # Aplicamos la clasificación
    df['clasificacion_venta'] = df['total'].apply(clasificar)

    # Confirmación
    print("Columna 'clasificacion_venta' creada correctamente.")
    print(f"Umbrales usados: Baja < {q1:.2f}, Media ≥ {q1:.2f} y < {q3:.2f}, Alta ≥ {q3:.2f}")

    
## Estructura del main

if __name__ == '__main__':
    # Definimos las ciudades de interés
    while True:
        var = menu("Seleccione la opcion",["Carga de Datos",
                                           "Análisis Temporal",
                                           "Análisis Geográfico", 
                                           "Análisis de Descuentos",
                                           "Comparación de Precios",
                                           "Productos Más Vendidos",
                                           "Clientes Comunes",
                                           "Análisis Detallado del Comportamiento de Ventas",
                                           "Preguntas adicionales",
                                           "Salir"])
        if var == "Carga de Datos":
            df, todos = SeleccionarDataFrame()
            print("Carga Completa")
            input("Presione Enter para continuar...")
        try:
            if var == "Análisis Temporal":
                while True:
                    pregunta = menu("Analisis Temporal",["Patron Temporal","Eventos Especiales","Salir"])
                    if pregunta == "Patron Temporal":
                        df_resultado = PatronTemporal(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Eventos Especiales":
                        df_resultado = EventosEspeciales(df)
                        # print(df_resultado)
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Análisis Geográfico":
                while True:
                    pregunta = menu("Análisis Geográfico",["Ventas totales y promedios","Productos más populares","Salir"])
                    if pregunta == "Ventas totales y promedios":
                        if todos:
                            df_resultado = Ventastotalespromedios(df)
                            print(df_resultado)
                            input("Presione Enter para continuar...")
                        else:
                            print("No se puede hacer esta accion con una provincia, cargar todas")
                            input("Presione Enter para continuar...")
                    elif pregunta == "Productos más populares":
                        resultados = Productosmaspopulares(df)
                        print("\n\nDistribucion Clientes \n\n")
                        print(resultados['distribucion_clientes'])
                        print("\n\nProductos Populares \n\n")
                        print(resultados['productos_mas_populares'])
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Análisis de Descuentos":
                while True:
                    pregunta = menu("Análisis de Descuentos",["Efecto descuento sobre ventas","Descuento mas utilizado Impacto","Salir"])
                    if pregunta == "Efecto descuento sobre ventas":
                        df_resultado = Efectodescuento(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Descuento mas utilizado Impacto":
                        df_resultado = Impactodescuento(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Comparación de Precios":
                while True:
                    pregunta = menu("Comparación de Precios",["Variacion entre mismos productos","Estrategias de Precio","Salir"])
                    if pregunta == "Variacion entre mismos productos":
                        if todos:
                            df_resultado = VariacionPrecios(df)
                            print(df_resultado)
                            input("Presione Enter para continuar...")
                        else:
                            print("No se puede hacer esta accion con una provincia, cargar todas")
                            input("Presione Enter para continuar...")
                    elif pregunta == "Estrategias de Precio":
                        if todos:
                            resultados = EstrategiasPrecio(df)
                            # Ver resumen por producto y ciudad con ranking
                            print(resultados['resumen_producto_ciudad'])
                            # Ver conteo de rankings (estrategia de precio por ciudad)
                            print(resultados['conteo_ranking_por_ciudad'])
                            input("Presione Enter para continuar...")
                        else:
                            print("No se puede hacer esta accion con una provincia, cargar todas")
                            input("Presione Enter para continuar...")
                    else:
                        break
            elif var  == "Productos Más Vendidos":
                while True:
                    pregunta = menu("Productos Más Vendidos",["Productos más vendidos por ubicacion","Popularidad de los productos","Salir"])
                    if pregunta == "Productos más vendidos por ubicacion":
                        df_resultado = Productosmasvendidos(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Popularidad de los productos":
                        resultados_popularidad = PopularidadTiempo(df)
                        # Popularidad por MES
                        print(resultados_popularidad['popularidad_por_mes'])
                        # Popularidad por DÍA DE LA SEMANA
                        print(resultados_popularidad['popularidad_por_dia_semana'])
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Clientes Comunes":
                while True:
                    pregunta = menu("Clientes Comunes",["Clientes Viajeros","Comportamiento de compra","Salir"])
                    if pregunta == "Clientes Viajeros":
                        if todos:
                            ClientesViajeros(df)
                            input("Presione Enter para continuar...")
                        else:
                            print("No se puede hacer esta accion con una provincia, cargar todas")
                            input("Presione Enter para continuar...")
                    elif pregunta == "Comportamiento de compra":
                        if todos:
                            df_resultado = ComportamientoClienteViajero(df)
                            print(df_resultado)
                            input("Presione Enter para continuar...")
                        else:
                            print("No se puede hacer esta accion con una provincia, cargar todas")
                            input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Análisis Detallado del Comportamiento de Ventas":
                while True:
                    pregunta = menu("Análisis Detallado del Comportamiento de Ventas",
                                    ["Duración Promedio de las Transacciones",
                                     "Ventas por Día de la Semana",
                                     "Meses con Mayor y Menor Ventas",
                                     "Descuentos Relativos",
                                     "Salir"])
                    if pregunta == "Duración Promedio de las Transacciones":
                        df_resultado = PromedioTranscacciones(df)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Ventas por Día de la Semana":
                        df_resultado = VentasDiaSemana(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Meses con Mayor y Menor Ventas":
                        df_resultado = MesesBuenosMalos(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Descuentos Relativos":
                        df_resultado = DescuentosRelativos(df)
                        print(df_resultado)
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Preguntas adicionales":
                while True:
                    pregunta = menu("Preguntas adicionales",
                                    ["Aplicacion Descuento",
                                     "Ganancia neta",
                                     "Clasificacion Ventas",
                                     "Salir"])
                    if pregunta == "Aplicacion Descuento":
                        CrearColumnaDescuentoValidez(df)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Ganancia neta":
                        CrearColumnaGananciaNeta(df)
                        input("Presione Enter para continuar...")
                    elif pregunta == "Clasificacion Ventas":
                        CrearColumnaClasificacionVenta(df)
                        input("Presione Enter para continuar...")
                    else:
                        break
            elif var == "Salir":
                break
            else:
                pass
        except NameError:
            input("Es necesario previo a ejecutar que la base de datos se haya cargado")
            
## Antes de hacer se registro como un todo, pero para un analisis mas detallado por provincia se carga cada uno.
## Conclusiones
# 1.1  Valencia fue el primer pais, donde inicio el registro el 1 de Enero de 2019, 
# mientras Pozuelo registro ventas hasta el ultimo dia 5 de Agosto de 2020. 
# Malasana, Mallorca y Pozuelo iniciaron tarde el registro, ni Malasa ni Mallorca mantuvieron hasta el final.
# 1.2 Al realizar el registro y cambios, todas las provincias registraron dias de 0 ventas, 
# dias de salida de 0 ventas a tener ventas, aumento de ventas mayores al 200% y  
# dias que sufrieron mas de 80% de perdida con respecto al dia anterior.
# 2.1 Pozuelo fue quien genero mas ventas con 57366, alcanzando tambien ser top 1 por promedio diario con 128.
# Mientras malasana alcanzo los valores mas bajos con 16433 en todo lo registrado y solo 62 por dia
# 2.2 
# Distribucion Clientes
# Ciudad  Clientes Distintos
# 0  BARCELONA                  37
# 1   MALASAÑA                   5
# 2   MALLORCA                  24
# 3    POZUELO                  66
# 4   VALENCIA                  37

# Productos Por ciudad:
# Top 1   BARCELONA      Nasi Goreng
# Top 2   BARCELONA  Pad Thai Gambas
# Top 3   BARCELONA   Pad Thai Pollo

# Top 1    MALASAÑA        Agua 50cl
# Top 2    MALASAÑA      Nasi Goreng
# Top 3    MALASAÑA  Caña Mahou 33cl

# Top 1    MALLORCA        Agua 50cl
# Top 2    MALLORCA      Nasi Goreng
# Top 3    MALLORCA              Bao

# Top 1    POZUELO              Bao
# Top 2    POZUELO      Nasi Goreng
# Top 3    POZUELO   Pad Thai Pollo

# Top 1   VALENCIA        Agua 50cl
# Top 2   VALENCIA              Bao
# Top 3   VALENCIA      Nasi Goreng  
    
# 3.1 Son contabilizar al no tener descuento. Por ciudad
# BARCELONA al aplicar 20% de descuento se logra aumentar ventas
# MALASAÑA no hay mucho que analizar el 100% implica que venia con otro producto
# MALLORCA solo 5 veces hicieron descuentos, el resto son promociones
# POZUELO el mayor impacto fue al realizar descuentos de 50%
# VALENCIA el 50% tambien levanto las ventas
# 3.2 El descuento mas contabilizo ingresos fue el de 20%
# 4.1 Hay productos que al incluirse en promocion alcanzaron valores del min 0 en casi todas las localidades
# La variacion de precio Maximo puede variar entre 0 a 10 euros ejemplo Vino Tinto en Botella vale 12 en Mallorca y en Valencia 16.
# Los Precios promedios se encuentran bastante estables entre mismo productos variando entre 0 a 5 euros.
# 4.2 En Mallorca en 153 productos son el top mas caro, mientras Barcelo se mantiene en 26 productos como la opcion mas barata.
# Pozuelo, se encuentra a mitad de tabla en mucho de estos.
# 5.1 Resultados similares a 2.2
# 5.2 Al mes
# Por ciudad:
# Pozuelo BAO es el producto mas popular y se vendio mas entre Mayo a Julio
# Valencia BAO es el producto mas popular entre Enero y Febrero
# Barcelona Pad Thai Pollo mas popular en Junio
# En Malasana el Agua entre Octubre y Noviembre
# En Mallorca el Agua en Enero
# Por dia semana:
#Por ciudad:
# Nasi Goreng es lo mas popular de los Domingos en Barcelona
# En Malasana el agua reina los Sabados
# En Mallorca el agua se mantiene lider pero los Martes y Viernes
# En Pozuelo, el BAO sabe bien todo el fin de semana (V-D)
# En Valencia los sabados familiares es de BAO
# 6.1 Unico Cliente Viajero CIF: B66362906
# Cliente: GlovoApp23
# Ciudades: BARCELONA, MALLORCA, POZUELO
# 6.2 Los clientes viajeros contribuyen con el 0.0032707585% de las ventas totales.

#          cif      cliente  ... Num_Tickets  Ticket_Promedio
# 2  B66362906  Glovoapp R.  ...           1            11.25
# 0  B66362906   GlovoApp23  ...           1            17.90
# 1  B66362906   GlovoApp23  ...           1            12.20
# 7.1
# Duración promedio de una transacción: 19.31 horas
# Duración mediana de una transacción: 20.78 horas
# Duración mínima de una transacción: 0.05 horas
# Duración máxima de una transacción: 90.77 horas
# 7.2
#       Ciudad Día de mayor venta (promedio)  Monto promedio (€)
# 0  BARCELONA                        SUNDAY          580.461928
# 1     GLOBAL                      SATURDAY         3199.508554
# 2   MALASAÑA                      SATURDAY          988.807895
# 3   MALLORCA                        SUNDAY          587.129167
# 4    POZUELO                        FRIDAY         1424.654531
# 5   VALENCIA                      SATURDAY         1193.079524
# 7.3
# Ciudad  Mes con Mas Ventas Mes con menos Venta
# Barcelona Junio            Diciembre
# Malasana  Noviembre        Agosto
# Mallorca  Noviembre        Julio
# Pozuelo   Junio            Marzo
# Valencia  Enero            Agosto
# 7.4
# Porcentaje de descuento promedio relativo al precio:
#        local  Descuento Promedio (%) Provincia
# 0  BARCELONA                 0.00000
# 1   MALASAÑA                 0.00000
# 2   MALLORCA                 0.01790
# 3    POZUELO                 0.00800
# 4   VALENCIA                 0.00557
# 5     GlOBAL                 0.00626    
# 8.1 Ventas con descuento: 24 de 174602 (0.01375%)
# 8.2 Columna creada
# 8.3 Columna creada, Umbrales usados: Baja < 3.00, Media ≥ 3.00 y < 9.95, Alta ≥ 9.95