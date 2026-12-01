"""Generador MIPS32 para MARS 4.5. Enteros, doubles, strings y llamadas recursivas."""
from typing import Dict, List
from intermedio import Quad

RUNTIME_ERRORS={'__err_div':'[ERROR DE EJECUCION] Division entre cero','__err_stack':'[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas'}
MAX_DEPTH=1000

def is_literal(op): return bool(op) and (op[0]=='"' or op[0].isdigit() or (op[0]=='.' and len(op)>1))
def literal_type(op): return 'string' if op.startswith('"') else ('float' if '.' in op else 'int')

class MipsGenerator:
    def __init__(self,code:List[Quad],types:Dict[str,Dict[str,str]],return_types:Dict[str,str]):
        self.code,self.types,self.return_types=code,types,return_types
        self.globals={n:t for n,t in types.get('',{}).items() if not self.is_temp(n)}
        self.data=[]; self.text=[]; self.strings={}; self.doubles={}; self.func=''; self.slots={}; self.pending=[]; self.counter=0
    @staticmethod
    def is_temp(n): return n.startswith('t') and n[1:].isdigit()
    def emit(self,s): self.text.append('    '+s)
    def label(self,s): self.text.append(s+':')
    def unique(self,p): self.counter+=1; return f'{p}{self.counter}'
    def type_of(self,op):
        if is_literal(op): return literal_type(op)
        return self.types.get(self.func,{}).get(op,self.types.get('',{}).get(op,'int'))
    def address(self,n):
        if n in self.slots: return f'{self.slots[n]}($fp)'
        self.emit(f'la $t9, g_{n}'); return '0($t9)'
    def string_label(self,literal):
        if literal not in self.strings:
            name=f'str{len(self.strings)+1}'; self.strings[literal]=name; self.data.append(f'{name}: .asciiz {literal}')
        return self.strings[literal]
    def double_label(self,literal):
        if literal not in self.doubles:
            name=f'dbl{len(self.doubles)+1}'; self.doubles[literal]=name; self.data.extend(['.align 3',f'{name}: .double {literal}'])
        return self.doubles[literal]
    def load_word(self,op,reg):
        if op.startswith('"'): self.emit(f'la {reg}, {self.string_label(op)}')
        elif op[0].isdigit(): self.emit(f'li {reg}, {op}')
        else: self.emit(f'lw {reg}, {self.address(op)}')
    def load_double(self,op,reg):
        if is_literal(op): self.emit(f'la $t9, {self.double_label(op)}'); self.emit(f'l.d {reg}, 0($t9)')
        else: self.emit(f'l.d {reg}, {self.address(op)}')
    def store_word(self,reg,name): self.emit(f'sw {reg}, {self.address(name)}')
    def store_double(self,reg,name): self.emit(f's.d {reg}, {self.address(name)}')
    def generate(self):
        for n in self.globals: self.data.extend(['.align 3',f'g_{n}: .space 8'])
        self.data.extend(['.align 2','__depth: .word 0'])
        for lbl,msg in RUNTIME_ERRORS.items(): self.data.append(f'{lbl}_msg: .asciiz "{msg}"')
        self.text.extend(['.text','.globl main','main:'])
        self.emit('li $t0, -8'); self.emit('and $sp, $sp, $t0'); self.emit('move $fp, $sp')
        for name,quads in self.split_segments(): self.segment(name,quads)
        self.runtime()
        return '\n'.join(['.data']+self.data+['']+self.text)+'\n'
    def split_segments(self):
        segments=[]; current=[]; name=''
        for q in self.code:
            if q.op=='func':
                if current: segments.append((name,current))
                current=[q]; name=q.arg1
            else:
                current.append(q)
                if q.op=='end_func': segments.append((name,current)); current=[]; name=''
        if current: segments.append((name,current))
        return [(n,qs) for n,qs in segments if qs]
    def segment(self,name,quads):
        self.func=name; self.slots={}
        local_names=list(self.types.get(name,{}).keys()) if name else [n for n in self.types.get('',{}) if self.is_temp(n)]
        params=quads[0].arg2.split(', ') if name and quads[0].arg2 else []
        for k,p in enumerate(params): self.slots[p]=8+8*(len(params)-1-k)
        locals_=[x for x in local_names if x not in self.slots]
        for i,x in enumerate(locals_): self.slots[x]=-8*(i+1)
        frame_size=8*len(locals_)
        if not name and frame_size: self.emit(f'addi $sp, $sp, -{frame_size}')
        for q in quads:
            if q.op=='func': self.prologue(q.arg1,frame_size)
            elif q.op=='end_func': self.epilogue(name)
            else: self.translate(q)
    def prologue(self,name,frame_size):
        self.label(f'f_{name}'); self.emit('addi $sp, $sp, -8'); self.emit('sw $ra, 4($sp)'); self.emit('sw $fp, 0($sp)'); self.emit('move $fp, $sp')
        if frame_size: self.emit(f'addi $sp, $sp, -{frame_size}')
        self.emit('lw $t0, __depth'); self.emit('addi $t0, $t0, 1'); self.emit('sw $t0, __depth'); self.emit(f'li $t1, {MAX_DEPTH}'); self.emit('bgt $t0, $t1, __err_stack')
    def epilogue(self,name):
        if self.return_types.get(name,'void')!='void':
            msg=f"[ERROR DE EJECUCION] La funcion '{name}' termino sin retornar un valor"
            self.data.append(f'__noret_{name}: .asciiz "{msg}"'); self.emit(f'la $a0, __noret_{name}'); self.emit('j __error')
        self.label(f'f_{name}_ret'); self.emit('lw $t0, __depth'); self.emit('addi $t0, $t0, -1'); self.emit('sw $t0, __depth')
        self.emit('move $sp, $fp'); self.emit('lw $fp, 0($sp)'); self.emit('lw $ra, 4($sp)'); self.emit('addi $sp, $sp, 8'); self.emit('jr $ra')
    def translate(self,q):
        op=q.op
        if op=='=':
            if self.type_of(q.result)=='float': self.load_double(q.arg1,'$f0'); self.store_double('$f0',q.result)
            else: self.load_word(q.arg1,'$t0'); self.store_word('$t0',q.result)
        elif op in ('+','-','*','/','<','>','<=','>=','==','!='): self.binary(q)
        elif op=='neg':
            if self.type_of(q.result)=='float': self.load_double(q.arg1,'$f0'); self.emit('neg.d $f0, $f0'); self.store_double('$f0',q.result)
            else: self.load_word(q.arg1,'$t0'); self.emit('subu $t0, $zero, $t0'); self.store_word('$t0',q.result)
        elif op=='not':
            if self.type_of(q.arg1)=='float':
                self.load_double(q.arg1,'$f0'); self.emit('mtc1 $zero, $f2'); self.emit('cvt.d.w $f2, $f2'); self.emit('c.eq.d $f0, $f2'); yes=self.unique('not_true'); end=self.unique('not_end'); self.emit(f'bc1t {yes}'); self.emit('li $t0, 0'); self.emit(f'j {end}'); self.label(yes); self.emit('li $t0, 1'); self.label(end); self.store_word('$t0',q.result)
            else:
                self.load_word(q.arg1,'$t0'); self.emit('sltiu $t0, $t0, 1'); self.store_word('$t0',q.result)
        elif op=='itof': self.load_word(q.arg1,'$t0'); self.emit('mtc1 $t0, $f0'); self.emit('cvt.d.w $f0, $f0'); self.store_double('$f0',q.result)
        elif op=='label': self.label(q.result)
        elif op=='goto': self.emit(f'j {q.result}')
        elif op=='if_false':
            if self.type_of(q.arg1)=='float':
                self.load_double(q.arg1,'$f0'); self.emit('mtc1 $zero, $f2'); self.emit('cvt.d.w $f2, $f2'); self.emit('c.eq.d $f0, $f2'); self.emit(f'bc1t {q.result}')
            else:
                self.load_word(q.arg1,'$t0'); self.emit(f'beq $t0, $zero, {q.result}')
        elif op=='param':
            typ=self.type_of(q.arg1); self.emit('addi $sp, $sp, -8')
            if typ=='float': self.load_double(q.arg1,'$f0'); self.emit('s.d $f0, 0($sp)')
            else: self.load_word(q.arg1,'$t0'); self.emit('sw $t0, 0($sp)')
            self.pending.append(typ)
        elif op=='call': self.call(q)
        elif op=='return':
            if q.arg1 is not None:
                if self.type_of(q.arg1)=='float': self.load_double(q.arg1,'$f0')
                else: self.load_word(q.arg1,'$v0')
            self.emit(f'j f_{self.func}_ret')
        elif op=='halt': self.emit('li $v0, 10'); self.emit('syscall')
        else: raise ValueError(f'Cuádruplo MIPS desconocido: {op}')
    def binary(self,q):
        typ=self.type_of(q.result); op=q.op
        left_type,right_type=self.type_of(q.arg1),self.type_of(q.arg2)
        if left_type=='string' and right_type=='string' and op in ('==','!='):
            self.load_word(q.arg1,'$t0'); self.load_word(q.arg2,'$t1')
            loop,yes,no,end=self.unique('str_cmp'),self.unique('str_yes'),self.unique('str_no'),self.unique('str_end')
            self.label(loop); self.emit('lb $t2, 0($t0)'); self.emit('lb $t3, 0($t1)'); self.emit(f'bne $t2, $t3, {no}'); self.emit(f'beq $t2, $zero, {yes}'); self.emit('addi $t0, $t0, 1'); self.emit('addi $t1, $t1, 1'); self.emit(f'j {loop}')
            self.label(yes); self.emit('li $t2, 1' if op=='==' else 'li $t2, 0'); self.emit(f'j {end}')
            self.label(no); self.emit('li $t2, 0' if op=='==' else 'li $t2, 1'); self.label(end); self.store_word('$t2',q.result); return
        if (left_type=='float' or right_type=='float') and op in ('+','-','*','/'):
            self.load_double(q.arg1,'$f0'); self.load_double(q.arg2,'$f2')
            if op=='/':
                self.emit('mtc1 $zero, $f6'); self.emit('cvt.d.w $f6, $f6'); self.emit('c.eq.d $f2, $f6'); self.emit('bc1t __err_div')
            ins={'+':'add.d','-':'sub.d','*':'mul.d','/':'div.d'}[op]; self.emit(f'{ins} $f4, $f0, $f2'); self.store_double('$f4',q.result); return
        if left_type=='float' or right_type=='float':
            self.load_double(q.arg1,'$f0'); self.load_double(q.arg2,'$f2')
            cmp={'<':'c.lt.d','>':'c.lt.d','<=':'c.le.d','>=':'c.le.d','==':'c.eq.d','!=':'c.eq.d'}[op]
            if op in ('>','>='): self.emit(f'{cmp} $f2, $f0')
            else: self.emit(f'{cmp} $f0, $f2')
            yes=self.unique('cmp_true'); end=self.unique('cmp_end')
            branch='bc1f' if op=='!=' else 'bc1t'
            if op in ('>','>='): branch='bc1t'
            self.emit('li $t2, 0'); self.emit(f'{branch} {yes}'); self.emit(f'j {end}'); self.label(yes); self.emit('li $t2, 1'); self.label(end); self.store_word('$t2',q.result); return
        self.load_word(q.arg1,'$t0'); self.load_word(q.arg2,'$t1')
        ins={'+':'addu $t2, $t0, $t1','-':'subu $t2, $t0, $t1','*':'mul $t2, $t0, $t1',
             '<':'slt $t2, $t0, $t1','>':'slt $t2, $t1, $t0','<=':'sle $t2, $t0, $t1','>=':'sge $t2, $t0, $t1',
             '==':'seq $t2, $t0, $t1','!=':'sne $t2, $t0, $t1'}
        if op=='/':
            self.emit('beq $t1, $zero, __err_div'); self.emit('div $t0, $t1'); self.emit('mflo $t2')
        else: self.emit(ins[op])
        self.store_word('$t2',q.result)
    def call(self,q):
        n=int(q.arg2 or 0); arg_types=self.pending[-n:] if n else []
        if n: del self.pending[-n:]
        if q.arg1=='imprimir':
            for i,t in enumerate(arg_types):
                off=8*(n-1-i)
                if i: self.emit('li $a0, 32'); self.emit('li $v0, 11'); self.emit('syscall')
                if t=='float': self.emit(f'l.d $f12, {off}($sp)'); self.emit('li $v0, 3')
                elif t=='string': self.emit(f'lw $a0, {off}($sp)'); self.emit('li $v0, 4')
                else: self.emit(f'lw $a0, {off}($sp)'); self.emit('li $v0, 1')
                self.emit('syscall')
            self.emit('li $a0, 10'); self.emit('li $v0, 11'); self.emit('syscall')
        else: self.emit(f'jal f_{q.arg1}')
        if n: self.emit(f'addi $sp, $sp, {8*n}')
        if q.result:
            if self.type_of(q.result)=='float': self.store_double('$f0',q.result)
            else: self.store_word('$v0',q.result)
    def runtime(self):
        self.text.append('''\n# Rutinas de error de ejecución\n__err_div:\n    la $a0, __err_div_msg\n    j __error\n__err_stack:\n    la $a0, __err_stack_msg\n    j __error\n__error:\n    li $v0, 4\n    syscall\n    li $a0, 10\n    li $v0, 11\n    syscall\n    li $v0, 10\n    syscall''')
