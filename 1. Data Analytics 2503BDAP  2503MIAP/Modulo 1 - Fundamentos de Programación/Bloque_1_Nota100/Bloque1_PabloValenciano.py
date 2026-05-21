# -*- coding: utf-8 -*-
"""
Created on Thu Apr  3 10:38:54 2025

@author: pvale
"""
import time

#%%%
"""
1. Definid la función calculadora_de_pares donde, según la operación que se indique (sumar, restar, multiplicar o dividir), 
el programa lleve a cabo dicha operación para cada uno de los elementos de dos listas que se encuentren en la misma posición. 
Evitad que el programa se interrumpa si, en el caso de la división, el divisor es 0. 
"""


def calculadora_de_pares(tupla_operar, operacion):
    resultado = 0
    if operacion.lower() == "sumar":
        suma = lambda value1, value2: value1 + value2
        resultado = suma(tupla_operar[0], tupla_operar[1])
    elif operacion.lower() == "restar":
        resta = lambda value1, value2: value1 - value2
        resultado = resta(tupla_operar[0], tupla_operar[1])
    elif operacion.lower() == "multiplicar":
        multiplicacion = lambda value1, value2: value1 * value2
        resultado = multiplicacion(tupla_operar[0], tupla_operar[1])
    elif operacion.lower() == "dividir":
        try:
            division = lambda value1, value2: value1 / value2
            resultado = division(tupla_operar[0], tupla_operar[1])
        except ZeroDivisionError:
            resultado = "No se logra dividir entre 0"
    else:
        resultado = "No se indicó la operación"
    return resultado

"""
Descomentar para probar
"""

# operacion = input("Indique qué operación desea aplicar (sumar, restar, multiplicar o dividir): ").lower()

# lista_1 = [1,2,3]
# lista_2 = [0,5,6,7]

# lista_resultado = map(lambda x: calculadora_de_pares(x, operacion), zip(lista_1, lista_2))

# for entero, valor in enumerate(lista_resultado):
#     print (f"Al aplicar la operacion {operacion} sobre {lista_1[entero]} y {lista_2[entero]} es: {valor}")
#     time.sleep(2)


#%%
"""
2. Definid una función que tome una lista de strings ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel'] y 
devuelva el string que contenga un mayor número de consonantes, el número de caracteres que conforman dicho string y 
su índice en la lista.
"""

"""
Peor Optimizacion
4 ciclos for:
    Capturar Palabras sin Vocales
    Incluir en una lista la palabra con mas letras
    Encontrar los indices
    Saber la cantidad de caracteres de la palabra original
"""

# def busqueda_consonante(lista_string):
#     vocal = 'aeiou'
#     nueva_lista = []
#     lista_final = []
#     num_caracteres = 0
#     for elem in lista_string:
#         palabra_sin_vocales = ''
#         for letra in elem:
#             if not(letra in vocal.lower()):
#                 palabra_sin_vocales += letra
#         #palabra_sin_vocales = str(letra for letra in elem if not(letra in vocal))
#         nueva_lista.append(palabra_sin_vocales)
#     strings_con_mas_consonantes = []
#     max = 0
#     for palabra in nueva_lista:
#         if len(palabra) < max:
#             pass
#         elif len(palabra) == max:
#             strings_con_mas_consonantes.append(palabra)
#         else:
#             strings_con_mas_consonantes.clear()
#             strings_con_mas_consonantes.append(palabra)
#             max = len(palabra)
#     indice = []    
#     for string_max in strings_con_mas_consonantes:
#         indice.append(nueva_lista.index(string_max))
    
#     for ind in indice: 
#         lista_final.append(lista_string[ind])
#         num_caracteres = len(lista_string[ind])
    
#     return lista_final, num_caracteres, indice
    
# lista = ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel']
# listaFinal, num_caracter, lista_indices = busqueda_consonante(lista)

# for ind in lista_indices:
#     print(f"La palabra que mas consonantes tiene es: {lista[ind]} ", 
#           f"posee una cantidad de caracteres de: {num_caracter} ", 
#           f"y se encuentra en la posicion {ind} ")
    
#%%
"""
2.2 Definid una función que tome una lista de strings ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel'] y 
devuelva el string que contenga un mayor número de consonantes, el número de caracteres que conforman dicho string y 
su índice en la lista.
"""

"""
Mejora Optimizacion, se redujo a un 3 for:
    Agrega palabra original y numero de consonantes
    Evalua si la palabra contiene ese num de consonantes
    Revisa indices
Uso de diccionarios
"""

# def busqueda_consonante(lista_string):
#     vocal = 'aeiou'
#     dict_consonantes = {}
#     lista_final = []
#     indices = []
    
#     for elem in lista_string:
#         num_consonantes = 0
#         for letra in elem:
#             if not(letra in vocal):
#                 num_consonantes += 1
#         #palabra_sin_vocales = str(letra for letra in elem if not(letra in vocal))
#         dict_consonantes[elem] = num_consonantes
#     valor_max = max(dict_consonantes.values())
#     for key, value in dict_consonantes.items():
#         if value == valor_max:
#             lista_final.append(key)
    
#     for palabra_final in lista_final:
#         indices.append(lista_string.index(palabra_final))
    
#     return indices, valor_max
    
# lista = ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel']
# lista_indices, num_consonantes = busqueda_consonante(lista)

# for ind in lista_indices:
#     print(f"La palabra que mas consonantes tiene es: {lista[ind]} ", 
#           f"posee una cantidad de caracteres de: {len(lista[ind])} ",
#           f"de los cuales {num_consonantes} son consonantes ",
#           f"y se encuentra en la posicion {ind} ")

#%%
"""
2.3 Definid una función que tome una lista de strings ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel'] y 
devuelva el string que contenga un mayor número de consonantes, el número de caracteres que conforman dicho string y 
su índice en la lista.
"""

"""
Mejora Optimizada
2 for y un comprehension
Revision de consonantes y agregado al diccionario.
Indices para encontrar valores en la lista Original

"""

def busqueda_consonante(lista_string):
    vocal = 'aeiou'
    dict_consonantes = {}
    indices = []
    
    for elem in lista_string:
        num_consonantes = 0
        for letra in elem:
            if not(letra in vocal):
                num_consonantes += 1
        #palabra_sin_vocales = str(letra for letra in elem if not(letra in vocal))
        dict_consonantes[elem] = num_consonantes
    valor_max = max(dict_consonantes.values())
    indices = [lista_string.index(key) for key,value in dict_consonantes.items() if value == valor_max]
    
    return indices, valor_max

"""
Descomentar para probar
"""
    
# lista = ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel']
# lista_indices, num_consonantes = busqueda_consonante(lista)

# for ind in lista_indices:
#     print(f"La palabra que mas consonantes tiene es: {lista[ind]} ", 
#           f"posee una cantidad de caracteres de: {len(lista[ind])} ",
#           f"de los cuales {num_consonantes} son consonantes ",
#           f"y se encuentra en la posicion {ind} ")
#     time.sleep(2)

#%%
"""
Main Principal para acceder a ambas partes de la tarea
"""

if __name__ == "__main__":
    print("Tarea 1")
    num_ejercicio = 0
    while num_ejercicio != 3:
        num_ejercicio = int(input("Seleccione el ejercio \n \t 1-Calculadora de Pares \n \t 2-Retorno de String \n \t 3-Salir \n > "))
        if (num_ejercicio == 1):
            operacion = input("Indique qué operación desea aplicar (sumar, restar, multiplicar o dividir): ").lower()
            lista_1 = [1,2,3]
            lista_2 = [0,5,6,7]
            lista_resultado = map(lambda x: calculadora_de_pares(x, operacion), zip(lista_1, lista_2))
            for entero, valor in enumerate(lista_resultado):
                print (f"Al aplicar la operacion {operacion} sobre {lista_1[entero]} y {lista_2[entero]} es: {valor}")
                time.sleep(2)
            input("Presione Enter para continuar")
        elif (num_ejercicio == 2):
            lista = ['Teclado', 'Raton', 'Pantalla', 'Tecla', 'Pixel']
            lista_indices, num_consonantes = busqueda_consonante(lista)

            for ind in lista_indices:
                print(f"La palabra que mas consonantes tiene es: {lista[ind]} ", 
                      f"posee una cantidad de caracteres de: {len(lista[ind])} ",
                      f"de los cuales {num_consonantes} son consonantes ",
                      f"y se encuentra en la posicion {ind} ")
                time.sleep(2)
            input("Presione Enter para continuar")