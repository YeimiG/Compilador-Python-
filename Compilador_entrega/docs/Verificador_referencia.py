
pila = []        # una tabla (diccionario) por ámbito; la última es el tope
errores = []     # aquí se anotan los mensajes

def entrar_ambito():
    pila.append({})                 # se apila una tabla vacía

def salir_ambito():
    pila.pop()                      # se quita la tabla del tope

def insertar(nombre, tipo):
    if nombre in pila[-1]:          # solo mira la tabla del tope
        return False                # ya estaba en este ámbito
    pila[-1][nombre] = tipo
    return True

def buscar(nombre):
    for ambito in reversed(pila):   # del tope hacia abajo
        if nombre in ambito:
            return ambito[nombre]
    return None                     # no existe en ninguna tabla


def tipo_de(nodo):
    if nodo[0] == "num":            # ("num", 2)
        return "int"
    if nodo[0] == "dec":            # ("dec", 2.5)
        return "float"
    if nodo[0] == "id":             # ("id", "a")
        t = buscar(nodo[1])         # antes: tabla[nodo[1]]
        if t is None:
            errores.append("la variable " + nodo[1] + " no está declarada")
            return "error"
        return t
    t1 = tipo_de(nodo[1])           # primero los hijos...
    t2 = tipo_de(nodo[2])
    if t1 == "error" or t2 == "error":
        return "error"              # no repetir el mismo problema
    if t1 == "float" or t2 == "float":
        return "float"
    return "int"                    # ...después el padre


def compatible(destino, origen):
    return destino == origen or (destino == "float" and origen == "int")


def verificar(nodo):
    if nodo[0] == "bloque":                       # ("bloque", [sentencias])
        entrar_ambito()
        for sentencia in nodo[1]:
            verificar(sentencia)
        salir_ambito()
    elif nodo[0] == "decl":                       # ("decl", tipo, nombre)
        if not insertar(nodo[2], nodo[1]):
            errores.append("la variable " + nodo[2] +
                           " ya fue declarada en este ámbito")
    elif nodo[0] == "asig":                       # ("asig", nombre, expresión)
        destino = buscar(nodo[1])                 # tipo de la variable
        valor = tipo_de(nodo[2])                  # tipo de la expresión
        if destino is None:
            errores.append("la variable " + nodo[1] + " no está declarada")
        elif valor != "error" and not compatible(destino, valor):
            errores.append("no se puede asignar " + valor +
                           " a " + nodo[1] + " (" + destino + ")")


def correr(nombre, programa):
    pila.clear()
    errores.clear()
    verificar(programa)
    print(nombre, "->", errores if errores else "sin errores")

if __name__ == "__main__":
    # El programa de la pregunta de entrada
    correr("Entrada", ("bloque", [
        ("decl", "int", "a"), ("decl", "int", "n"),
        ("asig", "n", ("+", ("id", "a"), ("num", 2))),                  # (1)
        ("bloque", [("decl", "float", "a"),
                    ("asig", "n", ("+", ("id", "a"), ("num", 2)))]),    # (2)
        ("asig", "n", ("+", ("id", "a"), ("num", 2)))]))                # (3)

    correr("A sombreado", ("bloque", [
        ("decl", "int", "x"), ("decl", "float", "y"),
        ("bloque", [("decl", "int", "x"), ("asig", "x", ("num", 1)),
                    ("asig", "y", ("+", ("id", "x"), ("dec", 2.5)))]),
        ("asig", "x", ("num", 3))]))

    correr("B fuera de ámbito", ("bloque", [
        ("bloque", [("decl", "int", "z")]),
        ("asig", "z", ("num", 1))]))

    correr("C redeclaración", ("bloque", [
        ("decl", "int", "a"), ("decl", "float", "a")]))

    correr("D float a int", ("bloque", [
        ("decl", "int", "n"), ("decl", "float", "f"),
        ("asig", "n", ("id", "f"))]))

    correr("E sin cascada", ("bloque", [
        ("decl", "int", "k"),
        ("asig", "k", ("*", ("+", ("id", "w"), ("num", 1)), ("num", 2)))]))

    correr("F varios errores", ("bloque", [
        ("decl", "int", "x"), ("decl", "int", "x"),
        ("asig", "y", ("num", 1)),
        ("bloque", [("decl", "float", "t")]),
        ("asig", "x", ("id", "t"))]))
