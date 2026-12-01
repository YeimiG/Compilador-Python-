"""Analizador semantico: tabla de simbolos, ambitos y verificacion de tipos."""
from typing import Dict, List, NamedTuple, Optional, Tuple
from sintactico import ASTNode

class Symbol(NamedTuple):
    name: str; category: str; type: str; scope: str; line: int
    params: Tuple[str,...]=(); variadic: bool=False
    def type_label(self): return f"{self.type}({', '.join(self.params)})" if self.category=='funcion' else self.type
class SemanticError(NamedTuple):
    message: str; line: int; column: int
class SymbolTable:
    def __init__(self): self.scopes=[('global',{})]; self.all_symbols=[]
    @property
    def current_scope(self): return self.scopes[-1][0]
    def open_scope(self,name): self.scopes.append((name,{}))
    def close_scope(self):
        if len(self.scopes)>1: self.scopes.pop()
    def declare(self,symbol):
        table=self.scopes[-1][1]
        if symbol.name in table: return table[symbol.name]
        table[symbol.name]=symbol
        if symbol.scope!='-': self.all_symbols.append(symbol)
        return None
    def lookup(self,name):
        for _,scope in reversed(self.scopes):
            if name in scope: return scope[name]
        return None

ERROR='error'; NUMERIC=('int','float')
def assignable(target,value): return target==value or (target=='float' and value=='int') or value==ERROR
def binary_result(op,left,right):
    if ERROR in (left,right): return ERROR
    if op in ('+','-','*','/'):
        if left not in NUMERIC or right not in NUMERIC: return ERROR
        return 'float' if 'float' in (left,right) else 'int'
    if op in ('<','>','<=','>=','==','!='):
        if left==right or (left in NUMERIC and right in NUMERIC): return 'int'
        return ERROR
    return ERROR

class SemanticAnalyzer:
    def __init__(self):
        self.table=SymbolTable(); self.errors=[]; self.current_function=None; self.loop_depth=0
        self.table.declare(Symbol('imprimir','funcion','void','-',0,variadic=True))
    def error(self,msg,node): self.errors.append(SemanticError(msg,node.line,node.column))
    def analyze(self,ast): self.visit(ast); return self.table,self.errors
    def visit(self,node):
        method=getattr(self,f'visit_{node.kind}',None)
        if method is None: self.error(f'Construcción semántica no implementada: {node.kind}',node); return ERROR
        return method(node)
    def visit_Programa(self,node):
        # Registrar firmas antes de los cuerpos: permite llamadas adelantadas y recursión.
        for n in node.children:
            if n.kind=='Funcion':
                ret,name=n.value.split(maxsplit=1); pts=tuple(p.value.split()[0] for p in n.children[0].children)
                old=self.table.declare(Symbol(name,'funcion',ret,'global',n.line,pts))
                if old: self.error(f"La función '{name}' ya fue declarada",n)
        for n in node.children: self.visit(n)
    def visit_Funcion(self,node):
        ret,name=node.value.split(maxsplit=1); sym=self.table.lookup(name)
        prev=self.current_function; self.current_function=sym
        self.table.open_scope(f'función {name}')
        for p in node.children[0].children:
            typ,pname=p.value.split(maxsplit=1)
            old=self.table.declare(Symbol(pname,'parametro',typ,self.table.current_scope,p.line))
            if old: self.error(f"El parámetro '{pname}' está repetido",p)
        self.visit(node.children[1])
        self.table.close_scope(); self.current_function=prev
    def visit_Parametros(self,n): return None
    def visit_Bloque(self,node):
        self.table.open_scope(f'bloque {node.line}')
        for c in node.children: self.visit(c)
        self.table.close_scope()
    def visit_Declaracion(self,node):
        typ=node.value
        if typ=='void': self.error("No se pueden declarar variables de tipo 'void'",node)
        for var in node.children:
            old=self.table.declare(Symbol(var.value,'variable',typ,self.table.current_scope,var.line))
            if old: self.error(f"La variable '{var.value}' ya fue declarada en este ámbito",var)
            if var.children:
                actual=self.visit(var.children[0])
                if not assignable(typ,actual) and actual!=ERROR:
                    self.error(f"No se puede asignar {actual} a {var.value} ({typ})",var)
    def visit_If(self,node):
        self.check_condition(node.children[0],'if')
        for b in node.children[1:]: self.visit(b.children[0])
    def visit_While(self,node):
        self.check_condition(node.children[0],'while'); self.loop_depth+=1; self.visit(node.children[1]); self.loop_depth-=1
    def visit_For(self,node):
        self.table.open_scope(f'for {node.line}')
        init,cond,step,body=node.children
        if init.kind=='Declaracion': self.visit(init)
        elif init.children: self.visit(init.children[0])
        if cond.children: self.check_condition(cond,'for')
        self.loop_depth+=1; self.visit(body); self.loop_depth-=1
        if step.children: self.visit(step.children[0])
        self.table.close_scope()
    def check_condition(self,wrap,keyword):
        t=self.visit(wrap.children[0])
        if t not in NUMERIC and t!=ERROR: self.error(f"La condición del '{keyword}' debe ser numérica, se encontró '{t}'",wrap.children[0])
    def visit_Entonces(self,n): self.visit(n.children[0])
    def visit_SiNo(self,n): self.visit(n.children[0])
    def visit_Condicion(self,n): return self.visit(n.children[0])
    def visit_Variable(self,n): return self.visit(n.children[0]) if n.children else None
    def visit_SentenciaExpresion(self,n):
        self.visit(n.children[0])
    def visit_SentenciaVacia(self,n): return None
    def visit_Break(self,n):
        if not self.loop_depth: self.error("'break' solo puede utilizarse dentro de un ciclo",n)
    def visit_Continue(self,n):
        if not self.loop_depth: self.error("'continue' solo puede utilizarse dentro de un ciclo",n)
    def visit_Return(self,n):
        if self.current_function is None: self.error("'return' solo puede utilizarse dentro de una función",n); return
        expected=self.current_function.type
        if not n.children:
            if expected!='void': self.error(f"La función debe retornar un valor de tipo '{expected}'",n)
        else:
            actual=self.visit(n.children[0])
            if expected=='void': self.error("Una función void no debe retornar un valor",n)
            elif not assignable(expected,actual) and actual!=ERROR: self.error(f"Se esperaba return de tipo '{expected}' y se encontró '{actual}'",n)
    def visit_Identificador(self,n):
        s=self.table.lookup(n.value)
        if s is None: self.error(f"La variable '{n.value}' no está declarada",n); n.type=ERROR
        elif s.category=='funcion': self.error(f"'{n.value}' es una función, no una variable",n); n.type=ERROR
        else: n.type=s.type
        return n.type
    def visit_Entero(self,n): n.type='int'; return n.type
    def visit_Flotante(self,n): n.type='float'; return n.type
    def visit_Cadena(self,n): n.type='string'; return n.type
    def visit_Asignacion(self,n):
        target=n.children[0]; value=n.children[1]; s=self.table.lookup(target.value)
        actual=self.visit(value)
        if s is None: self.error(f"La variable '{target.value}' no está declarada",target); n.type=ERROR
        elif s.category!='variable' and s.category!='parametro': self.error(f"'{target.value}' no es una variable asignable",target); n.type=ERROR
        elif actual!=ERROR and not assignable(s.type,actual): self.error(f"No se puede asignar {actual} a {target.value} ({s.type})",n); n.type=ERROR
        else: n.type=s.type
        target.type=s.type if s else ERROR
        return n.type
    def visit_OpUnaria(self,n):
        t=self.visit(n.children[0])
        if t==ERROR: n.type=ERROR
        elif n.value=='-' and t in NUMERIC: n.type=t
        elif n.value=='!' and t in NUMERIC: n.type='int'
        else: self.error(f"El operador unario '{n.value}' no admite el tipo '{t}'",n); n.type=ERROR
        return n.type
    def visit_OpBinaria(self,n):
        a=self.visit(n.children[0]); b=self.visit(n.children[1]); r=binary_result(n.value,a,b)
        if r==ERROR and ERROR not in (a,b): self.error(f"Operación '{n.value}' no válida entre '{a}' y '{b}'",n)
        n.type=r; return r
    def visit_Llamada(self,n):
        s=self.table.lookup(n.value)
        argtypes=[self.visit(a) for a in n.children]
        if s is None: self.error(f"La función '{n.value}' no está declarada",n); n.type=ERROR; return n.type
        if s.category!='funcion': self.error(f"'{n.value}' no es una función",n); n.type=ERROR; return n.type
        n.param_types=s.params
        if not s.variadic:
            if len(argtypes)!=len(s.params): self.error(f"La función '{n.value}' espera {len(s.params)} argumento(s), recibió {len(argtypes)}",n)
            for i,(got,want) in enumerate(zip(argtypes,s.params),1):
                if got!=ERROR and not assignable(want,got): self.error(f"Argumento {i} de '{n.value}': se esperaba '{want}' y se recibió '{got}'",n.children[i-1])
        n.type=s.type; return n.type

def format_table(table):
    headers=('Nombre','Categoría','Tipo','Ámbito','Línea')
    rows=[(s.name,s.category,s.type_label(),s.scope,str(s.line)) for s in table.all_symbols]
    widths=[max([len(h)]+[len(r[i]) for r in rows]) for i,h in enumerate(headers)]
    fmt=lambda r:' | '.join(v.ljust(w) for v,w in zip(r,widths)).rstrip()
    return '\n'.join([fmt(headers),'-+-'.join('-'*w for w in widths)]+[fmt(r) for r in rows])
