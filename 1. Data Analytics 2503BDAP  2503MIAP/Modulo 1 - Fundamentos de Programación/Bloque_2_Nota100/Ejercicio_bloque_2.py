# -*- coding: utf-8 -*-
"""
Created on Wed Apr  9 20:05:05 2025

@author: Tomás Lacasa Zulategui, Erika Adriana Ramos, Pablo André Valenciano Blanco
"""

"""

LOS ARCHIVOS DEBEN DE ESTAR UBICADOS EN LA MISMA CARPETA QUE EL PROGRAMA

"""



def LeerArchivoPDB(direccionArchivo):
    
    file  = direccionArchivo
    titulo = ''
    fileID = ''
    autores = []
    aminoacidos = {}
    atomos = {}

    with open(file, "r") as readfile:
        for line in readfile:
            if line.startswith('TITLE'):
                titulo = line[10:].strip()
            if line.startswith('AUTHOR'):
                aux  = line[10:].split(',')
                for autor in aux:
                    autores.append(autor.strip())
            if line.startswith('HEADER'):
                fileID = line[62:66].strip()
            if line.startswith('SEQRES'):
                aux = line.strip()[19:].split(' ')
                for aminoacido in aux:
                    name = aminoacido.strip()
                    if not name in aminoacidos.keys():
                        aminoacidos[name] = 1
                    else:
                        aminoacidos[name] += 1
            if line.startswith(('ATOM', 'HETATM')):
                atomo = line[76:78].strip()
                if not atomo in atomos.keys():
                    atomos[atomo] = 1
                else:
                    atomos[atomo] += 1
         
    string_autores = f'Los autores son: {", ".join(autores)}\n'
    string_aminoacidos = ''
    for amino, cantidad in aminoacidos.items():
        string_aminoacidos += f'{amino:<10} {cantidad:<10}\n'
    string_atomos = ''
    for atomo, cantidad in atomos.items():
        string_atomos += f'{atomo:<10} {cantidad:<10}\n'
    print(f'''El documento de titulo: {titulo} cuyo id es {fileID}
{string_autores}
Lista de aminoacidos:
{"Nombre":<10} {"Cantidad":<10}
{string_aminoacidos}
Cuyo total de aminoacidos es de: {sum(aminoacidos.values())} \n
Lista de atomos:
{"Nombre":<10} {"Cantidad":<10}
{string_atomos}
Cuyo total de atomos es de: {sum(atomos.values())}\n''')

LeerArchivoPDB(r"1a00.pdb")
LeerArchivoPDB(r"9ev9.pdb")