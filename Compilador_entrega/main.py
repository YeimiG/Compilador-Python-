"""Punto de entrada: lexer -> parser -> semántico -> cuádruplos -> MIPS."""
import argparse
import sys
from lexer import Lexer
from sintactico import Parser
from semantico import SemanticAnalyzer, format_table
from intermedio import IntermediateCodeGenerator, format_code, format_quads
from mips import MipsGenerator

def print_lex_errors(errors):
    for e in errors: print(f'[ERROR LÉXICO] Línea {e.line}, columna {e.column}: {e.message}: {e.char!r}')
def print_parse_errors(errors):
    for e in errors: print(f'[ERROR SINTÁCTICO] Línea {e.line}, columna {e.column}: {e.message}')
def print_sem_errors(errors):
    for e in errors: print(f'[ERROR SEMÁNTICO] Línea {e.line}, columna {e.column}: {e.message}')
def decorated(node,level=0):
    val=f'{node.kind}: {node.value}' if node.value is not None else node.kind
    if node.type: val+=f'  [tipo={node.type}]'
    lines=['  '*level+val]
    for c in node.children: lines.extend(decorated(c,level+1))
    return lines

def compile_source(path,mode):
    try:
        with open(path,'r',encoding='utf-8') as f: source=f.read()
    except OSError as e:
        print(f'[ERROR] No se pudo abrir {path}: {e}'); return 2
    lexer=Lexer(source); tokens,lex_errors=lexer.tokenize()
    if mode=='tokens':
        print('TOKENS')
        for t in tokens:
            if t.type!='EOF': print(f'{t.line}:{t.column:<4} {t.type:<18} {t.value}')
        if lex_errors: print_lex_errors(lex_errors)
        return 1 if lex_errors else 0
    if lex_errors: print_lex_errors(lex_errors)
    parser=Parser(tokens); ast,parse_errors=parser.parse()
    if parse_errors: print_parse_errors(parse_errors)
    if mode=='ast':
        print('\nAST')
        print(ast.pretty())
        if lex_errors or parse_errors: return 1
        sem=SemanticAnalyzer(); table,sem_errors=sem.analyze(ast)
        if sem_errors: print_sem_errors(sem_errors); return 1
        print('\nAST DECORADO'); print('\n'.join(decorated(ast)))
        print('\nTABLA DE SÍMBOLOS'); print(format_table(table))
        return 0
    if lex_errors or parse_errors: return 1
    sem=SemanticAnalyzer(); table,sem_errors=sem.analyze(ast)
    if sem_errors: print_sem_errors(sem_errors); print('\nTABLA DE SÍMBOLOS'); print(format_table(table)); return 1
    if mode=='cuadruplos':
        gen=IntermediateCodeGenerator(); code=gen.generate(ast)
        print('AST DECORADO'); print('\n'.join(decorated(ast)))
        print('\nTABLA DE SÍMBOLOS'); print(format_table(table))
        print('\nCÓDIGO INTERMEDIO'); print(format_code(code))
        print('\nCUÁDRUPLOS'); print(format_quads(code))
        return 0
    if mode=='asm':
        gen=IntermediateCodeGenerator(); code=gen.generate(ast)
        asm=MipsGenerator(code,gen.types,gen.return_types).generate()
        out=path.rsplit('.',1)[0]+'.asm'
        try:
            with open(out,'w',encoding='utf-8') as f: f.write(asm)
        except OSError as e: print(f'[ERROR] No se pudo escribir {out}: {e}'); return 2
        print(f'[OK] Ensamblador generado: {out}')
        print('[INFO] Ejecutar con: java -jar Mars4_5.jar nc '+out)
        return 0
    return 0

def main():
    ap=argparse.ArgumentParser(description='Compilador educativo a MIPS32 (Python puro)')
    ap.add_argument('archivo',help='archivo fuente .txt')
    group=ap.add_mutually_exclusive_group()
    group.add_argument('--tokens',action='store_true',help='mostrar tokens')
    group.add_argument('--ast',action='store_true',help='mostrar AST y AST decorado')
    group.add_argument('--cuadruplos',action='store_true',help='mostrar código intermedio')
    group.add_argument('--asm',action='store_true',help='generar archivo MIPS .asm')
    a=ap.parse_args()
    mode='tokens' if a.tokens else 'ast' if a.ast else 'cuadruplos' if a.cuadruplos else 'asm'
    try:
        return compile_source(a.archivo,mode)
    except Exception as exc:
        # La defensa exige reportar fallos controladamente, nunca mostrar traceback.
        print(f'[ERROR DEL COMPILADOR] {type(exc).__name__}: {exc}')
        return 2
if __name__=='__main__': sys.exit(main())
