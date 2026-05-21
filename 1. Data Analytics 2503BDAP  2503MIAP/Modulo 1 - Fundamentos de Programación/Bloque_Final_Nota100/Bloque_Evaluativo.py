# -*- coding: utf-8 -*-
"""
Created on Thu Apr 24 10:39:28 2025

@author: pvale
"""
import os
import requests
import re
from datetime import datetime as dt


"""
Escoged SOLO dos ejercicios y entregadlos en un solo archivo .py: 

1 (4 puntos). SUMA DE LOS PRIMEROS N PRIMOS: Escribid una función que calcule la suma de los primeros N números primos. 
Es decir, 
     
 N = 3, total_suma_primos = 2 + 3 + 5 = 10
 N=8, total_suma_primos = 2 + 3 + 5 + 7+ 11 + 13 + 17 = 58

Apunte: Recordemos que un número primo es todo aquel número que solo es divisible (su resto es 0) entre 1 y él mismo. 
Por lo tanto, los primeros números primos son 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47… etc.
"""

def suma_primos(cuantos):
    numero = 2
    lista_primos = [2]
    while len(lista_primos) < cuantos:
        numero += 1
        es_primo = True
        for primo in lista_primos:
            if numero % primo == 0:
                es_primo = False
                break
            else:
                continue
        if es_primo == True:
            lista_primos.append(numero)
    return sum(lista_primos)
      

"""
2 (4 puntos). La fórmula molecular es una forma sencilla de expresar el número de átomos que conforman una molécula. 
Cread la función calc_masa_mol() que tome una fórmula molecular (string) y devuelva su masa molecular. 
Conseguid que funcione, por lo menos, para estos 3 casos:
Metano: 'C H4'
Glucosa: 'C6 H12 O6'
Grupo Hemo: 'C34 H32 FE N4 O4' 

(El C pesa 12.011; El H pesa 1.007; El O pesa 15.999; El N pesa 14.006; El Fe pesa 55.845)
"""

def calc_masa_mol(molecula, masas):
    atomo_numero = molecula.split(" ")
    total_masas = 0
    print(f'{"Atomo":<5} -> {"Cantidad":<10} -> {"Masa molecular por atomo"}')
    for atomico in atomo_numero:
        patron_atomo = r'[a-zA-Z]+'
        patron_numero = r"\d+"
        atomo = re.search(patron_atomo, atomico).group()
        numero = re.search(patron_numero, atomico)
        if numero == None:
            numero = 1
        else:
            numero = int(numero.group())
        print(f'{atomo:<5} -> {numero:<10} -> {numero*masas[atomo.lower()]:.3f}')
        total_masas += numero*masas[atomo.lower()]
    return total_masas
    
"""
3 (6 puntos). Tomad el archivo mbox.txt y extraed la información sobre todos aquellos que han enviado un correo (From), 
de forma que creéis una función capaz de reproducir vuestro propio archivo mbox_output.txt (subido en esta entrada).
"""
def generar_output():
    archivo = "mbox_output.txt"
    if os.path.exists(archivo):
        os.remove(archivo)
    url = f"https://www.py4e.com/code3/mbox.txt"
    response = requests.get(url)
    texto = response.text
    lineas = texto.splitlines()
    
    def extraer_nombre(linea):
        patron = r'\b[\w\.]+@'
        nombre_completo = re.search(patron, linea).group().replace("@","")
        nombre = " ".join(nombre_completo.split("."))
        return nombre.title()
    
    def extraer_extension(linea):
        patron = r'@[\w\.]+\b'
        extension = re.search(patron, linea).group().replace("@","")
        return extension
    
    def extraer_fecha(linea):
        patron = r"\b([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{2}:\d{2}:\d{2})\s+(\d{4})"
        fecha = re.search(patron, linea)
        
        mes, dia, hora, año = fecha.groups()
        fecha_str = f"{mes} {dia} {año} {hora}"
        fecha_obj = dt.strptime(fecha_str, "%b %d %Y %H:%M:%S")
        return fecha_obj.strftime("%A, %Y-%m-%d %H:%M:%S")
    
    def extraer_correo(linea):
          patron = r'\b[\w\.]+@[\w\.]+\b'
          correo = re.search(patron, linea).group()
          return correo 
    
    with open(archivo, mode='a', encoding='utf-8') as documento:
        for linea in lineas:
            if linea.startswith("From "):
                texto= f'{extraer_nombre(linea)}\n{extraer_extension(linea)}\n{extraer_fecha(linea)}\n{extraer_correo(linea)}\n{"-"*38}\n'
                documento.write(texto)
        documento.write("mbox_output.txt\nMostrando mbox_output.txt.")
    return



"""
Menu Principal
"""


def menu(titulo, opciones):
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')  # Compatibilidad multiplataforma
        print(f'{titulo}\n')
        for i, opcion in enumerate(opciones, start=1):
            print(f'{i}- {opcion}')
        try:
            choose_option = int(input('> '))
            if 1 <= choose_option <= len(opciones):
                return opciones[choose_option - 1]
            else:
                print("Opción inválida. Intente de nuevo.")
        except ValueError:
            print("Entrada no válida. Ingrese un número.")
        input("Presione Enter para continuar...")


if __name__ == '__main__':
    while True:
        var = menu("Seleccione la opcion",["Ejercicio 1","Ejercicio 2", "Ejercicio 3","Salir"])
        if var == "Ejercicio 1":
            try:
                valor = int(input("Ingrese un número entero positivo: "))
                if valor <= 0:
                    raise ValueError("El número debe ser mayor que 0.")
                else:
                    total = suma_primos(valor)
                    print(f'El valor total de sumar {valor} primos es {total}')
                    input("Presione Enter para continuar...")
            except ValueError as e:
                print(f"Entrada inválida: {e}")
        elif var == "Ejercicio 2":
            masas = {'c': 12.011, 'h': 1.007, 'o':15.999, 'n':14.006, 'fe':55.845}
            molecula = input("Ingrese la molecula con el siguiente formato ('C34 H32 FE N4 O4') \n> ")
            total = calc_masa_mol(molecula, masas)
            print(f'La masa molecular es {total:.3f}')
            input("Presione Enter para continuar...")
        elif var == "Ejercicio 3":
            generar_output()
            print(f'El archivo mbox_output.txt fue creado en {os.getcwd()}')
            input("Presione Enter para continuar...")
        else:
            break