"""Pruebas automatizadas básicas de las cuatro opciones y reportes de error."""
import subprocess, sys
CASES=[
 ('tests/caso_valido.txt','--tokens',0),
 ('tests/caso_valido.txt','--ast',0),
 ('tests/caso_valido.txt','--cuadruplos',0),
 ('tests/caso_valido.txt','--asm',0),
 ('tests/caso_recursion.txt','--asm',0),
 ('tests/caso_error_division.txt','--asm',0),
 ('tests/caso_error_lexico.txt','--tokens',1),
 ('tests/caso_error_sintactico.txt','--ast',1),
 ('tests/caso_error_semantico.txt','--cuadruplos',1),
 ('tests/caso_seis_verificaciones.txt','--cuadruplos',1),
 ('tests/caso_error_recursion.txt','--asm',0),
 ('tests/caso_error_sin_return.txt','--asm',0),
]
failed=0
for path,opt,expected in CASES:
    p=subprocess.run([sys.executable,'main.py',path,opt],capture_output=True,text=True)
    ok=p.returncode==expected
    print(('OK  ' if ok else 'FAIL')+f' {path} {opt} (exit={p.returncode}, esperado={expected})')
    if not ok:
        print(p.stdout); print(p.stderr); failed+=1
print(f'\nResultado: {len(CASES)-failed}/{len(CASES)} pruebas correctas.')
sys.exit(1 if failed else 0)
