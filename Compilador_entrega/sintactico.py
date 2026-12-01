"""Parser descendente recursivo y AST. Sintaxis tipo C definida para el proyecto."""
from typing import List, Optional, Tuple
from lexer import Token

class ASTNode:
    def __init__(self, kind: str, value: Optional[str]=None, children: Optional[List['ASTNode']]=None, line: int=0, column: int=0):
        self.kind, self.value, self.children = kind, value, children or []
        self.line, self.column, self.type = line, column, None
    def pretty(self, prefix: str="", is_last: bool=True, is_root: bool=True) -> str:
        label = self.kind if self.value is None else f'{self.kind}: {self.value}'
        if is_root: lines, child_prefix = [label], ''
        else:
            lines=[prefix+('└── ' if is_last else '├── ')+label]
            child_prefix=prefix+('    ' if is_last else '│   ')
        for i,c in enumerate(self.children): lines.append(c.pretty(child_prefix,i==len(self.children)-1,False))
        return '\n'.join(lines)

class ParseError(Exception):
    def __init__(self,message,line,column): super().__init__(message); self.message,self.line,self.column=message,line,column

TYPE_WORDS={'int','float','string','void'}
SYNC_WORDS={';','}','if','while','for','return','int','float','string','void'}

class Parser:
    def __init__(self,tokens: List[Token]):
        self.tokens=list(tokens)
        if not self.tokens or self.tokens[-1].type!='EOF':
            last=self.tokens[-1] if self.tokens else Token('EOF','',1,1)
            self.tokens.append(Token('EOF','',last.line,last.column+len(last.value)))
        self.pos=0; self.errors=[]
    @property
    def current(self): return self.tokens[min(self.pos,len(self.tokens)-1)]
    def peek(self,k=1): return self.tokens[min(self.pos+k,len(self.tokens)-1)]
    def at_end(self): return self.current.type=='EOF'
    def check(self,*values): return self.current.value in values
    def advance(self):
        t=self.current
        if not self.at_end(): self.pos+=1
        return t
    def describe(self,t): return 'fin de archivo' if t.type=='EOF' else repr(t.value)
    def error(self,msg,tok=None):
        t=tok or self.current; return ParseError(msg,t.line,t.column)
    def expect(self,value,context=''):
        if self.check(value): return self.advance()
        raise self.error(f"Se esperaba '{value}' {context} pero se encontró {self.describe(self.current)}".strip())
    def expect_id(self,context=''):
        if self.current.type=='ID': return self.advance()
        raise self.error(f"Se esperaba un identificador {context} pero se encontró {self.describe(self.current)}".strip())
    def synchronize(self):
        start=self.pos
        while not self.at_end():
            if self.check(';'):
                self.advance(); return
            if self.check('}') or self.current.value in SYNC_WORDS:
                if self.pos==start and not self.check('}'): self.advance()
                return
            self.advance()
        if self.pos==start and not self.at_end(): self.advance()
    def parse(self):
        root=ASTNode('Programa')
        while not self.at_end():
            before=self.pos
            try: root.children.append(self.external())
            except ParseError as e:
                self.errors.append(e); self.synchronize()
            if self.pos==before and not self.at_end(): self.advance()
        return root,self.errors
    def is_type(self): return self.current.value in TYPE_WORDS
    def external(self):
        if not self.is_type(): raise self.error(f'Sentencia no válida: se encontró {self.describe(self.current)}')
        typ=self.advance(); name=self.expect_id('después del tipo')
        if self.check('('): return self.function_after(typ,name)
        return self.declaration_after(typ,name, consumed_type=True)
    def function_after(self,typ,name):
        self.expect('('); params=[]
        if not self.check(')'):
            while True:
                if not self.is_type(): raise self.error('Se esperaba el tipo del parámetro')
                pt=self.advance(); pn=self.expect_id('en los parámetros')
                params.append(ASTNode('Parametro',f'{pt.value} {pn.value}',line=pt.line,column=pt.column))
                if not self.check(','): break
                self.advance()
        self.expect(')'); body=self.block()
        return ASTNode('Funcion',f'{typ.value} {name.value}',[ASTNode('Parametros',children=params),body],typ.line,typ.column)
    def declaration_after(self,typ,first,consumed_type=False):
        vars=[]
        def add(tok):
            init=None
            if self.check('='): self.advance(); init=self.expression()
            vars.append(ASTNode('Variable',tok.value,[init] if init else [],tok.line,tok.column))
        add(first)
        while self.check(','):
            self.advance(); add(self.expect_id('en la declaración'))
        self.expect(';','al finalizar la declaración')
        return ASTNode('Declaracion',typ.value,vars,typ.line,typ.column)
    def block(self):
        tok=self.expect('{','para iniciar un bloque'); nodes=[]
        while not self.at_end() and not self.check('}'):
            before=self.pos
            try: nodes.append(self.statement())
            except ParseError as e: self.errors.append(e); self.synchronize()
            if self.pos==before: self.advance()
        self.expect('}','para cerrar el bloque')
        return ASTNode('Bloque',children=nodes,line=tok.line,column=tok.column)
    def statement(self):
        if self.check('{'): return self.block()
        if self.is_type():
            typ=self.advance(); first=self.expect_id('después del tipo')
            if self.check('('): raise self.error('Las funciones solo pueden declararse en el nivel global')
            return self.declaration_after(typ,first,True)
        if self.check('if'): return self.if_statement()
        if self.check('while'): return self.while_statement()
        if self.check('for'): return self.for_statement()
        if self.check('return'):
            t=self.advance(); expr=None if self.check(';') else self.expression(); self.expect(';')
            return ASTNode('Return',children=[expr] if expr else [],line=t.line,column=t.column)
        if self.check('break','continue'):
            t=self.advance(); self.expect(';'); return ASTNode('Break' if t.value=='break' else 'Continue',line=t.line,column=t.column)
        if self.check(';'): t=self.advance(); return ASTNode('SentenciaVacia',line=t.line,column=t.column)
        e=self.expression(); self.expect(';','al finalizar la expresión')
        return ASTNode('SentenciaExpresion',children=[e],line=e.line,column=e.column)
    def if_statement(self):
        t=self.advance(); self.expect('('); cond=self.expression(); self.expect(')'); then=self.statement(); ch=[ASTNode('Condicion',children=[cond]),ASTNode('Entonces',children=[then])]
        if self.check('else'): self.advance(); ch.append(ASTNode('SiNo',children=[self.statement()]))
        return ASTNode('If',children=ch,line=t.line,column=t.column)
    def while_statement(self):
        t=self.advance(); self.expect('('); cond=self.expression(); self.expect(')'); body=self.statement()
        return ASTNode('While',children=[ASTNode('Condicion',children=[cond]),body],line=t.line,column=t.column)
    def for_statement(self):
        t=self.advance(); self.expect('('); init=None; cond=None; step=None
        if not self.check(';'):
            if self.is_type():
                ty=self.advance(); nm=self.expect_id(); init=self.declaration_for(ty,nm)
            else: init=ASTNode('Inicio',children=[self.expression()])
        self.expect(';')
        if not self.check(';'): cond=ASTNode('Condicion',children=[self.expression()])
        self.expect(';')
        if not self.check(')'): step=ASTNode('Paso',children=[self.expression()])
        self.expect(')'); body=self.statement()
        return ASTNode('For',children=[init or ASTNode('Inicio'),cond or ASTNode('Condicion'),step or ASTNode('Paso'),body],line=t.line,column=t.column)
    def declaration_for(self,typ,first):
        vars=[]
        def add(tok):
            x=self.expression() if self.check('=') and self.advance() else None
            vars.append(ASTNode('Variable',tok.value,[x] if x else [],tok.line,tok.column))
        add(first)
        while self.check(','): self.advance(); add(self.expect_id())
        return ASTNode('Declaracion',typ.value,vars,typ.line,typ.column)
    # precedence: assignment, equality, relational, additive, multiplicative, unary, primary
    def expression(self): return self.assignment()
    def assignment(self):
        left=self.equality()
        if self.check('='):
            op=self.advance(); right=self.assignment()
            if left.kind!='Identificador': raise self.error('El lado izquierdo de una asignación debe ser una variable',op)
            return ASTNode('Asignacion',children=[left,right],line=op.line,column=op.column)
        return left
    def equality(self):
        n=self.relational()
        while self.check('==','!='):
            op=self.advance(); r=self.relational(); n=ASTNode('OpBinaria',op.value,[n,r],op.line,op.column)
        return n
    def relational(self):
        n=self.additive()
        while self.check('<','>','<=','>='):
            op=self.advance(); r=self.additive(); n=ASTNode('OpBinaria',op.value,[n,r],op.line,op.column)
        return n
    def additive(self):
        n=self.multiplicative()
        while self.check('+','-'):
            op=self.advance(); r=self.multiplicative(); n=ASTNode('OpBinaria',op.value,[n,r],op.line,op.column)
        return n
    def multiplicative(self):
        n=self.unary()
        while self.check('*','/'):
            op=self.advance(); r=self.unary(); n=ASTNode('OpBinaria',op.value,[n,r],op.line,op.column)
        return n
    def unary(self):
        if self.check('-','!'):
            op=self.advance(); return ASTNode('OpUnaria',op.value,[self.unary()],op.line,op.column)
        return self.primary()
    def primary(self):
        t=self.current
        if t.type=='INT_LITERAL': self.advance(); return ASTNode('Entero',t.value,line=t.line,column=t.column)
        if t.type=='FLOAT_LITERAL': self.advance(); return ASTNode('Flotante',t.value,line=t.line,column=t.column)
        if t.type=='STRING_LITERAL': self.advance(); return ASTNode('Cadena',t.value,line=t.line,column=t.column)
        if t.type=='ID':
            self.advance()
            if self.check('('):
                self.advance(); args=[]
                if not self.check(')'):
                    while True:
                        args.append(self.expression())
                        if not self.check(','): break
                        self.advance()
                self.expect(')'); return ASTNode('Llamada',t.value,args,t.line,t.column)
            return ASTNode('Identificador',t.value,line=t.line,column=t.column)
        if self.check('('): self.advance(); n=self.expression(); self.expect(')'); return n
        raise self.error(f'Expresión no válida: se encontró {self.describe(t)}')
