# -*- coding: utf-8 -*-
"""
Created on Thu May 29 10:22:55 2025

@author: pvale
"""

import pandas as pd
from unidecode import unidecode
import unicodedata
import re

# 1. ExploraciónyTransformaciónInicialdeDatos
#%%
# • Cargareldataset:¿CómocargamoselarchivoCSVquecontienelasfacturasenunDataFramedePandas?
"""
w = os.getcwd()
t,d,f = next(w)
"""
#Poner el archivo en la misma ubicacion del py
df = pd.read_csv("ventas-por-factura.csv")
df.columns = [unidecode(col) for col in df.columns]
df.columns = df.columns.str.lower().str.strip()
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].apply(lambda texto: re.sub(r"[\u0300-\u036f]","",unicodedata.normalize("NFD", str(texto))))

#%%
# • Explorarlosdatos:¿Cómovisualizamoslasprimerasfilasdeldatasetparaentendermejorlosdatos?
## En vez de 10, poner lo que se quiera visualizar
df.columns
print(df.head(10))
    

#%%
# • Tiposdedatos:¿QuécomandoseutilizaparaverificarlostiposdedatosdecadacolumnaenelDataFrame?
df.dtypes
df.info()


#%%
# • Conversióndelacolumna'Monto':¿Cómopodemoseliminarlascomasdelacolumna'Monto'(silashay)yconvertirlaatipofloat?
try:
    df['monto'] = df.monto.apply(lambda valor: float(valor.replace(",",".")))
except (AttributeError):
    print("Ya se convirtio")
    

#%%
# • Conversióndefechas:¿Porquéesimportanteconvertirlacolumna'Fechadefactura'atipodatetime?Explicacómoloharías.

df['fecha de factura'] = pd.to_datetime(df['fecha de factura'])
if df['fecha de factura'].dtypes == '<M8[ns]':
    print("Convertido a fecha")

## R\ Es necesario convertirlo a fecha, para usar los metodos que este tiene, tanto como para extraer, comparar y ordenar,
# para aplicarle operaciones que como tipo objeto no se podrian hacer.

#%%
# 2.CreacióndeNuevasColumnasSintéticas
# • Año,mesydíadelasemana:¿Cómocreamosnuevascolumnasparaelaño,elmesyeldíadelasemanaapartirde'Fechadefactura’?
df = df.assign(anio=df['fecha de factura'].dt.year, 
               mes=df['fecha de factura'].dt.month, 
               dia_semana=df['fecha de factura'].dt.weekday+1)

#%%
# • Horadelacompra:¿Cómoextraemoslahoradelacompradelacolumna'Fechadefactura’?
for fecha in df['fecha de factura']:
    print(f"{fecha.hour}:{fecha.minute}:{fecha.second}")
    
# O no se, si solo quieres solo la hora
print(df['fecha de factura'].dt.hour)

#%%
# • Franjahoraria:Creaunanuevacolumnallamada'FranjaHoraria'utilizandocondicionalesqueclasifiquenlashorasenMañana,Tarde,NocheyMadrugada.¿QuéfuncióndePandasusaríasparaestaclasificación?
# Usario la funcion pd.cut

contenedores = [-1,6,12,18,24]
etiquetas = ['Madrugada','Manana','Tarde','Noche']

df['FranjaHoraria'] = pd.cut(df['fecha de factura'].dt.hour,
                             bins = contenedores,
                             labels = etiquetas)

#%%
# 3.AnálisisporClienteyPaís
# • Agrupaciónporcliente:Agrupalosdatospor'IDCliente'ycalcula:
# • Totaldeproductoscomprados.
Agrup_Cliente_Cant = df.loc[:,['id cliente','cantidad']]\
    .groupby(by=['id cliente']).sum()\
        .sort_values('cantidad', ascending=False)\
            .reset_index(names="id cliente")\
                .rename(columns={"cantidad": "Cantidad Total"})
        
print(Agrup_Cliente_Cant)
        
#%%
# • Montototalgastadoporcadacliente.
Agrup_Cliente_Monto = df.loc[:,['id cliente','monto']]\
    .groupby(by=['id cliente']).sum()\
        .sort_values('monto', ascending=False)\
            .reset_index(names="id cliente")\
                .rename(columns={"monto": "Monto Total"})
        
print(Agrup_Cliente_Monto)

#%%
# • Númerodefacturas.
Agrup_Cliente_Fact = df.loc[:,['id cliente','ndeg de factura']]\
    .drop_duplicates(subset=['ndeg de factura'], keep='first')\
    .groupby(by=['id cliente']).count()\
    .sort_values('ndeg de factura', ascending=0)\
        .reset_index(names="id cliente")\
            .rename(columns={"ndeg de factura": "Cantidad de facturas"})
            
print(Agrup_Cliente_Fact)
#%%
# • ¿Cuáleselclientequemáshagastado?

Cliente_mas_gasto = df.loc[:,['id cliente','monto']]\
    .groupby(by=['id cliente']).sum().\
        nlargest(1,'monto')\
            .reset_index(names="id cliente")\
                .rename(columns={"monto": "Monto Total"})
                
print(f"El cliente que mas gasto fue el de id {Cliente_mas_gasto['id cliente'][0]} con gasto de {Cliente_mas_gasto['Monto Total'][0]}")

#%%
# • Agrupaciónporpaís:¿Cómoagrupamoslasventaspor'País'paraanalizarelmontototalvendidoyelnúmerodefacturasencadapaís?
Agrup_Pais_Monto_Facturas = df.loc[:,['pais','ndeg de factura','monto']]\
    .groupby(by=['pais'])\
        .agg(
            Monto_Total = ('monto','sum'),
            Numero_Facturas = ('ndeg de factura','nunique')
            ).reset_index()

print(Agrup_Pais_Monto_Facturas)
#%%
# • ¿Quiénessonlosclientesquehangastadomásde5000y,porlotanto,puedenserconsideradoscomoclientesVIP?
# • Nota:CreaunanuevacolumnallamadaVIPenelDataFramequecontengaTruesielclientehagastadomásde5000yFalsesihagastadomenos.AsegúratedemostrarsololosclientesquesonconsideradosVIPenelresultadofinal.
df['vip'] = df.groupby('id cliente')['monto'].transform('sum') > 5000

#%%
# 4.AnálisisTemporal
# • Ventasporsemestre:Dividelasventasendossemestresycreaunanuevacolumnallamada'Semestre'.¿Quésemestretienemásventas?
df['Semestre'] = df['anio'].astype(str) + '-S' + df['mes'].apply(lambda x: '1' if x <= 6 else '2')
Mejor_Semestre = df.groupby('Semestre')['monto'].sum().sort_values(ascending=False).reset_index().nlargest(1,'monto')
print(f"El mejor semestre es el {Mejor_Semestre['Semestre'][0]} con las ventas de {Mejor_Semestre['monto'][0]}")


#%%
# • Ventasporfranjahorariaypaís:Agrupalosdatospor'País'y'FranjaHoraria'paraanalizarlasventas.¿Quépaísvendemásporlamañana?¿Yporlanoche?
ventas_franja_pais = df.groupby(['pais', 'FranjaHoraria'], observed=False)['monto'].sum().reset_index()

## Manana
mejor_ventas_manana = ventas_franja_pais[ventas_franja_pais['FranjaHoraria'] == 'Manana'].nlargest(1,'monto')
print(f"El pais que mas produce por la manana es {mejor_ventas_manana['pais'].iloc[0].strip()} \
con una cantidad de {mejor_ventas_manana['monto'].iloc[0]}")

## Noche
mejor_ventas_noche = ventas_franja_pais[ventas_franja_pais['FranjaHoraria'] == 'Noche'].nlargest(1,'monto')
print(f"El pais que mas produce por la noche es {mejor_ventas_noche['pais'].iloc[0].strip()} \
con una cantidad de {mejor_ventas_noche['monto'].iloc[0]}")

#%%
# 5.FiltrarlosFinesdeSemana:
# • 5.A Análisisdelos20clientesmásimportantes:
# • ¿Cuálessonlos20clientesquemásproductoshancompradoyhangeneradomásventasduranteelfindesemana?
fines_semana_cliente = df[df.dia_semana.isin([6,7])].loc[:,['id cliente','monto','cantidad']]\
    .groupby(by=['id cliente'])\
    .agg(
        CantidadTotal = ('cantidad','sum'),
        MontoTotal = ('monto','sum')
        )\
        .nlargest(20,'CantidadTotal')\
            .reset_index()
            
print(fines_semana_cliente)

#%%
# • ¿Cuántasfacturashangeneradoestos20clientesduranteelfindesemana?
fines_semana_cliente_factura = df[df.dia_semana.isin([6,7])].loc[:,['ndeg de factura','id cliente','cantidad']]\
    .groupby(by=['id cliente'])\
    .agg(
        CantidadTotal = ('cantidad','sum'),
        Numero_Facturas = ('ndeg de factura','nunique')
        )\
        .nlargest(20,'CantidadTotal')\
            .reset_index()
            
print(fines_semana_cliente_factura)

#%%
# • 5.B Agrupaciónporsemestre:
# • ¿Cómosedistribuyenlasventastotales,lacantidaddeproductosvendidosyelnúmerodefacturasemitidasencadasemestredelaño?

Agrup_Semestre = df.loc[:,['ndeg de factura','cantidad','monto','Semestre']]\
    .groupby(by='Semestre')\
        .agg(
            CantidadTotal = ('cantidad','sum'),
            MontoTotal = ('monto','sum'),
            Numero_Facturas = ('ndeg de factura','nunique')
            )\
            .reset_index()
            
print(Agrup_Semestre)

#%%
# • ¿Cuáleslatendenciadeventasalolargodelossemestres?

ventas_semestre = df.groupby('Semestre')['monto'].sum().sort_index()

## Que sera tendencia, yo lo imagino como la mejora, asi que se grafica
import matplotlib.pyplot as plt

ventas_semestre.plot(marker='o', title='Tendencia de Ventas por Semestre', ylabel='Monto Total de Ventas')
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.show()

#%%
# 6. Análisis Completo de Facturación por País, Cliente y Productos
# Realiza lo siguiente:
# • Agrupalosdatosporpaísycliente,ycalculaeltotaldelacantidadyelmontofacturadoporcadaclienteencadapaís.
Agrup_Cliente_Pais = df.loc[:,['id cliente','pais','cantidad','monto']]\
    .groupby(by=['pais','id cliente'])\
        .agg(
            CantidadTotal = ('cantidad','sum'),
            MontoTotal = ('monto','sum'),
            )\
            .reset_index()
            
print(Agrup_Cliente_Pais)

#%%
# • ¿Cuálessonloscincoclientesconmayormontofacturadoencadapaís?

# Tu agrupación inicial para obtener los 5 mejores clientes por país
Agrup_Cliente_Pais_5Mejores = df.loc[:,['id cliente','pais','cantidad','monto']]\
    .groupby(by=['pais','id cliente'])\
    .agg(
        CantidadTotal = ('cantidad','sum'),
        MontoTotal = ('monto','sum'),
        )\
        .groupby('pais', group_keys=False)\
            .apply(lambda x: x.nlargest(5, 'MontoTotal'))

# Imprimir el resultado con el formato deseado
print("--- Clientes con mayor monto facturado por País ---")
for pais, grupo in Agrup_Cliente_Pais_5Mejores.groupby(level='pais'):
    print(f"\n{pais}:")
    rank = 1
    for idx, fila in grupo.iterrows(): # idx will be the tuple (pais, id cliente)
        # Access id cliente from the index (the second element of the tuple)
        cliente_id = idx[1]
        print(f"  {rank}. ID Cliente: {int(cliente_id)}, Monto: ${fila['MontoTotal']:.2f}")
        rank += 1

#%%
# • Identificaelpaísconelmayormontototalfacturadoentodoslosclientes,ycalculaelpromediodemontofacturadoporclienteenesepaís.
monto_por_pais = df.groupby('pais')['monto'].sum()
pais_top = monto_por_pais.idxmax()
monto_top = monto_por_pais.max()

print(f"País con mayor facturación total: {pais_top} con {monto_top:.2f}")

df_top_pais = df[df['pais'] == pais_top]

monto_por_cliente = df_top_pais.groupby('id cliente')['monto'].sum()
promedio_monto_cliente = monto_por_cliente.mean()

print(f"Promedio de monto facturado por cliente en {pais_top}: {promedio_monto_cliente:.2f}")

#%%
# • Ordenalosclientesdecadapaísporlacantidadtotalfacturadaymuestralos3clientesconmayorescantidadesporpaís.Además,calculalacorrelaciónentrelacantidadyelmontofacturadoporcadapaísymuestraestosvalores.

clientes_por_pais = df.groupby(['pais', 'id cliente'])['monto'].sum().reset_index()
clientes_por_pais.sort_values(['pais', 'monto'], ascending=[True, False]).groupby('pais').head(3)

resumen = df.groupby('pais')[['cantidad', 'monto']].sum().reset_index()
clientes = df.groupby(['pais', 'id cliente'])[['cantidad', 'monto']].sum().reset_index()

def correlacion_pais(df_pais):
    if len(df_pais) >= 2:
        return df_pais['cantidad'].corr(df_pais['monto'])
    else:
        return None

correlacion_pais = clientes.groupby('pais').apply(correlacion_pais).dropna().reset_index(name = 'Correlacion')

print(correlacion_pais)


#%%
# • Paracadapaís,divideelmontofacturadototalporclienteencuatrogruposutilizandolafunciónpd.cutparasegmentarlosencuartiles.¿Cuántosclientespertenecenacadagrupoencadapaís?
df_clientes = df.groupby(['pais', 'id cliente'])['monto'].sum().reset_index(name='monto_total')
def segmentar_en_cuartiles(grupo):
    grupo['cuartil'] = pd.cut(grupo['monto_total'], bins=4, labels=['Q1', 'Q2', 'Q3', 'Q4'])
    return grupo

df_segmentado = df_clientes.groupby('pais', group_keys=False).apply(segmentar_en_cuartiles)
Por_cuartiles = df_segmentado.groupby(['pais', 'cuartil'])['id cliente'].count().reset_index(name='num_clientes')

print(Por_cuartiles)

#%%
# • Creaunanuevacolumnaqueindiqueeltotalfacturadoporcadaclienteentodassuscomprasyreemplazacualquiervalornegativoenlacolumna'Monto'conelvalorpromediodelmontodetodalabasededatos.
promedio_monto = df.loc[df['monto'] >= 0, 'monto'].mean()
df['monto'] = df['monto'].apply(lambda x: promedio_monto if x < 0 else x)
total_por_cliente = df.groupby('id cliente')['monto'].sum().rename('total_facturado_cliente')
df = df.merge(total_por_cliente, on='id cliente', how='left')


#%%
# 7. SegmentacióndeClientesyAnálisisdeComportamientodeCompra:
# Ahorarealizaelsiguienteanálisis:
# • Calculaelmontototalfacturadoporcadaclienteencadapaísycreaunanuevacolumna'TotalFacturado'queagregueestainformación.Acontinuación,realizaunatransformaciónusandolafuncióntransformparacalculareltotalfacturadoporclienteyagregaestanuevacolumnaalDataFrameoriginal.
#1.
total_facturado = df.groupby(["pais", "id cliente"]).agg(
    monto_total=("monto", "sum")
    ).sort_values(["pais", "monto_total"], ascending=[True, False]).reset_index()

print(total_facturado)

df["TotalFacturado"] = df.groupby(["pais", "id cliente" ])["monto"].transform("sum")

#2.
df["facturado_cliente"] = df.groupby(["id cliente" ])["monto"].transform("sum")

## Sinceramente la redaccion de este problema es muy confusa, ya que se pide dos veces lo mismo siendo la suma total de cada cliente, en ambos casos por lo tanto ambas series serian iguales.
#%%
# • Usapd.cutparaclasificaralosclientessegúnelmontototalfacturadoen4segmentos:bajo,medio-bajo,medio-altoyalto.¿Cuántosclientesexistenencadasegmentoparacadapaís?
bins = [df['TotalFacturado'].min(),df['TotalFacturado'].quantile(0.25),df['TotalFacturado'].quantile(0.50),df['TotalFacturado'].quantile(0.75),df['TotalFacturado'].max()]
labels = ['bajo', 'medio-bajo', 'medio-alto', 'alto']

df['ClasificacionMonto'] = pd.cut(df['TotalFacturado'], bins=bins, labels=labels)
Agrupacion_Cuartil_pais = df.loc[:,['id cliente','pais','ClasificacionMonto']].groupby(by=['pais','ClasificacionMonto']).nunique()

print(Agrupacion_Cuartil_pais)

#%%
# • Realizaunatabladecontingenciautilizandocrosstabquemuestrelarelaciónentreelsegmentodecliente(segúnsumontototalfacturado)yelpaísenelqueseencuentra.¿Quépaístienemásclientesenelsegmentoalto?
tabla_contigencia = pd.crosstab(df['pais'],df['ClasificacionMonto'])
print(tabla_contigencia)

Pais_con_mas_alto = tabla_contigencia.reset_index().nlargest(1,'alto')
print(Pais_con_mas_alto)
print(f"El pais con mas categoria alto es {Pais_con_mas_alto['pais'].iloc[0]} con una cantidad de {Pais_con_mas_alto['alto'].iloc[0]}")


#%%
# • Calculalacorrelaciónentrelacantidadcomprada('Cantidad')yelmontofacturado('Monto')paracadapaís.¿Existendiferenciasenlacorrelaciónentrelospaíses?
Corr_Cantidad_Monto = df.groupby("pais")[["monto", "cantidad"]]\
    .corr().reset_index().iloc[:, [0, 3]]\
        .drop_duplicates(subset=["pais"])

print(Corr_Cantidad_Monto)
#%%
# • ¿Cuálessonlos5clientesconmayorfacturaciónenelconjuntodedatos?Utilizanlargestparaobtenerestosclientesymuestralafacturacorrespondienteyelpaísdecadaunodeellos.
## Si se refiere al monto facturado es decir la suma de esto es esto.
Cliente_con_mayor_facturacion = df.groupby(['pais','id cliente'])\
    .agg(
        total_cantidad = ('cantidad', 'sum'), 
        monto_total = ('monto','sum')
        ).sort_values("monto_total", ascending=False)\
        .nlargest(5, "monto_total")\
            .reset_index()
print(Cliente_con_mayor_facturacion)
            
## Si se refiere a la factura con mayor monto es esto
Facturas_con_mayor_monto = df.groupby(['ndeg de factura','pais','id cliente'])\
    .agg(
        Monto_Total = ('monto','sum')
        )\
        .sort_values("Monto_Total", ascending=False)\
            .nlargest(5, "Monto_Total")\
                .reset_index()

print(Facturas_con_mayor_monto)

#%%
# • UtilizalafunciónunstackparatransformarelDataFrameyvereltotalfacturadopormesparacadacliente.Asegúratedeagregarunanuevacolumnaparaelmesdecadafactura.

Clientes_con_mayor_monto = df.groupby(["id cliente", "mes"])\
    .agg(
        total_facturado=("monto", "sum")
    ).sort_values(["total_facturado"], ascending=False)\
        .unstack()\
            .reset_index()

print(Clientes_con_mayor_monto)
    
#%%
# 8.AnálisisCompletodeFacturaciónyTransformacióndeDatos:
# Ahorarealizaelsiguienteanálisis:
# • Creaunanuevacolumnaqueindiqueeltotalfacturadoporclienteentodaslasfacturas.Utilizaelcomandotransformparaqueestacolumnaseaagregadaacadafilacorrespondientedecadacliente.

### OJO el tema es que se segun como dice el enunciado es con id_cliente, sin embargo esto ya se uso en: 7A creado el 
# TotalFacturado y TotalClienteGlobal, que son exactamente lo mismo y segun el titulo esto va a un analisis por factura.
# Por lo que los calculos seran sobre cada una de las facturas, las cuales en el df se pueden repetir
df["Tot_facturado_cliente"] = df.groupby(["ndeg de factura"])["monto"]\
    .transform("sum")

#%%
# • OrdenaelDataFrameporpaísymontodefacturaciónenordendescendente.Muestralosprimeros5registros.
df.sort_values(["pais","Tot_facturado_cliente"], ascending=[False, False], inplace = True)
print(df.head(5))

#%%
# • Paralosclientesquetienenunmontototaldefacturaciónmayorqueelpromediodelmontototalporpaís,reemplazalosvaloresnegativosenlacolumna'Monto'conelvalorpromediodelacolumna'Monto’.
df["avg_facturado_pais"] = df.groupby(["pais" ])["monto"].transform("mean")
df.loc[(df.Tot_facturado_cliente > df.avg_facturado_pais)  & (df.monto < 0), "monto"] =  df["avg_facturado_pais"] 

#%%
# • UtilizalafunciónstackparareorganizarelDataFrameenunaformaapiladaquetepermitaverlasrelacionesentreelclienteyelmontodelafactura.Luego,utilizaunstackparamostrarlamismainformaciónperoconlosclientescomolascolumnas.
df_unicos = df.drop_duplicates(subset=["ndeg de factura"])
df_grouped = df_unicos.groupby("id cliente")["Tot_facturado_cliente"].sum().to_frame()
stacked = df_grouped.stack()
print(stacked)
unstacked = df_grouped.unstack()
print(unstacked)

#%%
# • Realizaunacomparacióndelasventastotalesporpaísyporclienteutilizandogroupbyyluegocalculalamediadelasventasporpaís.Acontinuación,realizaunanálisisdecorrelaciónentreelmontodelafacturaylacantidadcompradaporpaís.
df_unicos = df.drop_duplicates(subset=["ndeg de factura"])
ventas_por_pais = df_unicos.groupby("pais")["Tot_facturado_cliente"].sum()
ventas_por_cliente = df_unicos.groupby("id cliente")["Tot_facturado_cliente"].sum()
print("Ventas totales por país:")
print(ventas_por_pais)

print("\nVentas totales por cliente:")
print(ventas_por_cliente)

media_ventas_por_pais = df_unicos.groupby("pais")["Tot_facturado_cliente"].mean()
print("\nMedia de ventas por país:")
print(media_ventas_por_pais)

correlaciones = df.groupby("pais").apply(
    lambda g: g["monto"].corr(g["cantidad"])
)
print("\nCorrelación entre 'monto' y 'cantidad' por país:\n", correlaciones)

## R/ Existe una rcorrelacion muy alta 
#%%
# • ¿Cuáleselporcentajedefacturacióndecadapaísrespectoaltotalfacturado?Utilizalosmétodosdeagregaciónytransformaelresultadoenunporcentaje.
df_unicos = df.drop_duplicates(subset=["ndeg de factura"])
facturacion_por_pais = df_unicos.groupby("pais")["Tot_facturado_cliente"].sum()
total_facturado = facturacion_por_pais.sum()
porcentaje_por_pais = (facturacion_por_pais / total_facturado) * 100
porcentaje_por_pais = porcentaje_por_pais.round(2)  # Porcentaje con 2 decimales
print("Porcentaje de facturación por país:")
print(porcentaje_por_pais)

#%%
# • Identificalas3facturasconlosmontosmásaltosymuestraelpaísalquepertenecen.¿Hayalgúnpatrónenlospaísesconmayoresfacturas?
Mayores_Facturas = df.groupby(by=['ndeg de factura','pais']).agg(
    Monto_Total = ('monto','sum')
    ).nlargest(3,'Monto_Total')\
    .reset_index()

Mayores_Facturas
print(Mayores_Facturas['pais'])
## R/Todos son de Reino Unido

