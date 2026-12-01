"""Generador de código intermedio de tres direcciones (cuádruplos)."""
from typing import Dict, List, NamedTuple, Optional
from sintactico import ASTNode

class Quad(NamedTuple):
    op: str; arg1: Optional[str]=None; arg2: Optional[str]=None; result: Optional[str]=None
    def __str__(self):
        op,a,b,r=self
        if op=='=': return f'{r} = {a}'
        if op in BINARY_OPS: return f'{r} = {a} {op} {b}'
        if op=='neg': return f'{r} = -{a}'
        if op=='not': return f'{r} = !{a}'
        if op=='itof': return f'{r} = (float) {a}'
        if op=='label': return f'{r}:'
        if op=='goto': return f'goto {r}'
        if op=='if_false': return f'if_false {a} goto {r}'
        if op=='param': return f'param {a}'
        if op=='call': return f'{r} = call {a}, {b}' if r else f'call {a}, {b}'
        if op=='return': return f'return {a}' if a is not None else 'return'
        if op=='func': return f'func {a}({b or ""}):'
        return op
BINARY_OPS={'+','-','*','/','<','>','<=','>=','==','!='}
DEFAULTS={'int':'0','float':'0.0','string':'""'}

class IntermediateCodeGenerator:
    def __init__(self):
        self.code=[]; self.temp_count=0; self.label_count=0; self.scopes=[{}]; self.rename_count={}
        self.global_names=set(); self.functions={}; self.current_return_type=None; self.current_function=''
        self.types={'':{}}; self.return_types={}; self.loop_labels=[]
    def emit(self,op,arg1=None,arg2=None,result=None): self.code.append(Quad(op,arg1,arg2,result))
    def new_temp(self,type_):
        self.temp_count+=1; name=f't{self.temp_count}'; self.types.setdefault(self.current_function,{})[name]=type_ or 'int'; return name
    def new_label(self): self.label_count+=1; return f'L{self.label_count}'
    def declare(self,name,type_):
        visible=any(name in s for s in self.scopes) or (len(self.scopes)>1 and name in self.global_names)
        if visible: self.rename_count[name]=self.rename_count.get(name,0)+1; ir=f'{name}.{self.rename_count[name]}'
        else: ir=name
        self.scopes[-1][name]=ir; self.types.setdefault(self.current_function,{})[ir]=type_; return ir
    def resolve(self,name):
        for s in reversed(self.scopes):
            if name in s: return s[name]
        return name
    def convert(self,op,src,dst):
        if src=='int' and dst=='float':
            t=self.new_temp('float'); self.emit('itof',op,None,t); return t
        return op
    def generate(self,ast):
        funcs=[n for n in ast.children if n.kind=='Funcion']
        for n in ast.children:
            if n.kind=='Declaracion': self.global_names.update(v.value for v in n.children)
        for f in funcs: self.functions[f.value.split(maxsplit=1)[1]]=f
        for n in ast.children:
            if n.kind!='Funcion': self.statement(n)
        if 'main' in self.functions: self.emit('call','main','0')
        self.emit('halt')
        for f in funcs: self.function(f)
        return self.code
    def function(self,node):
        ret,name=node.value.split(maxsplit=1); old_func=self.current_function; old_ret=self.current_return_type
        self.current_function=name; self.types.setdefault(name,{})
        self.scopes.append({}); params=[]
        for p in node.children[0].children:
            typ,pname=p.value.split(maxsplit=1); ir=self.declare(pname,typ); params.append(ir)
        self.return_types[name]=ret; self.current_return_type=ret
        self.emit('func',name,', '.join(params))
        self.statement(node.children[1]); self.emit('end_func')
        self.scopes.pop(); self.current_function=old_func; self.current_return_type=old_ret
    def statement(self,node):
        method=getattr(self,f'stmt_{node.kind}',None)
        if method is None: raise ValueError(f'No se puede generar código para sentencia {node.kind}')
        method(node)
    def stmt_Declaracion(self,node):
        typ=node.value
        for var in node.children:
            name=self.declare(var.value,typ)
            if var.children:
                value=self.expr(var.children[0]); value=self.convert(value,var.children[0].type,typ)
            else: value=DEFAULTS.get(typ,'0')
            self.emit('=',value,None,name)
    def stmt_SentenciaExpresion(self,node): self.expr(node.children[0],want_result=False)
    def stmt_SentenciaVacia(self,node): return None
    def stmt_Bloque(self,node):
        self.scopes.append({})
        for c in node.children: self.statement(c)
        self.scopes.pop()
    def stmt_If(self,node):
        cond=node.children[0].children[0]; otherwise=self.new_label(); end=self.new_label()
        self.emit('if_false',self.expr(cond),None,otherwise); self.statement(node.children[1].children[0])
        if len(node.children)>2:
            self.emit('goto',None,None,end); self.emit('label',None,None,otherwise)
            self.statement(node.children[2].children[0]); self.emit('label',None,None,end)
        else: self.emit('label',None,None,otherwise)
    def stmt_While(self,node):
        start,end=self.new_label(),self.new_label(); self.emit('label',None,None,start)
        cond=self.expr(node.children[0].children[0]); self.emit('if_false',cond,None,end)
        self.loop_labels.append((end,start)); self.statement(node.children[1]); self.loop_labels.pop()
        self.emit('goto',None,None,start); self.emit('label',None,None,end)
    def stmt_For(self,node):
        init,cond,step,body=node.children; self.scopes.append({})
        if init.kind=='Declaracion': self.stmt_Declaracion(init)
        elif init.children: self.expr(init.children[0],want_result=False)
        start,end,step_label=self.new_label(),self.new_label(),self.new_label()
        self.emit('label',None,None,start)
        if cond.children: self.emit('if_false',self.expr(cond.children[0]),None,end)
        self.loop_labels.append((end,step_label)); self.statement(body); self.loop_labels.pop()
        self.emit('label',None,None,step_label)
        if step.children: self.expr(step.children[0],want_result=False)
        self.emit('goto',None,None,start); self.emit('label',None,None,end); self.scopes.pop()
    def stmt_Return(self,node):
        value=self.expr(node.children[0]) if node.children else None
        if value is not None: value=self.convert(value,node.children[0].type,self.current_return_type)
        self.emit('return',value)
    def stmt_Break(self,node):
        if self.loop_labels: self.emit('goto',None,None,self.loop_labels[-1][0])
    def stmt_Continue(self,node):
        if self.loop_labels: self.emit('goto',None,None,self.loop_labels[-1][1])
    def expr(self,node,want_result=True):
        k=node.kind
        if k in ('Entero','Flotante','Cadena'): return node.value
        if k=='Identificador': return self.resolve(node.value)
        if k=='Asignacion':
            target=self.resolve(node.children[0].value); rhs=self.expr(node.children[1]); rhs=self.convert(rhs,node.children[1].type,node.type)
            self.emit('=',rhs,None,target); return target
        if k=='OpUnaria':
            a=self.expr(node.children[0]); t=self.new_temp(node.type)
            self.emit('neg' if node.value=='-' else 'not',a,None,t); return t
        if k=='OpBinaria':
            a=self.expr(node.children[0]); b=self.expr(node.children[1]); typ=node.type or 'int'
            comparison=node.value in ('<','>','<=','>=','==','!=')
            operand_type='float' if 'float' in (node.children[0].type,node.children[1].type) else typ
            if typ=='float' or (comparison and operand_type=='float'):
                a=self.convert(a,node.children[0].type,'float'); b=self.convert(b,node.children[1].type,'float')
            t=self.new_temp(typ); self.emit(node.value,a,b,t); return t
        if k=='Llamada': return self.call(node,want_result)
        raise ValueError(f'Expresión no implementada: {k}')
    def call(self,node,want_result):
        args=[]
        # Evaluar primero todos los argumentos y emitir params en orden fuente.
        for i,a in enumerate(node.children):
            value=self.expr(a)
            if i < len(getattr(node,'param_types',())):
                value=self.convert(value,a.type,node.param_types[i])
            args.append(value)
        for value in args: self.emit('param',value)
        typ=node.type or 'void'; result=self.new_temp(typ) if want_result and typ!='void' else None
        self.emit('call',node.value,str(len(args)),result); return result or '0'

def format_code(code):
    lines=[]; inside=False
    for i,q in enumerate(code):
        if q.op=='func': inside=True
        indent='' if q.op in ('func','end_func','label') or not inside else '    '
        lines.append(f'{i:>4}: {indent}{q}')
        if q.op=='end_func': inside=False
    return '\n'.join(lines)
def format_quads(code):
    rows=[(str(i),q.op,q.arg1 or '',q.arg2 or '',q.result or '') for i,q in enumerate(code)]
    heads=('#','op','arg1','arg2','resultado'); widths=[max([len(h)]+[len(r[i]) for r in rows]) for i,h in enumerate(heads)]
    fmt=lambda r:' | '.join(v.ljust(w) for v,w in zip(r,widths)).rstrip()
    return '\n'.join([fmt(heads),'-+-'.join('-'*w for w in widths)]+[fmt(r) for r in rows])
