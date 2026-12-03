.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
.align 3
dbl1: .double 3.0
__noret_promedio: .asciiz "[ERROR DE EJECUCION] La funcion 'promedio' termino sin retornar un valor"
__noret_factorial: .asciiz "[ERROR DE EJECUCION] La funcion 'factorial' termino sin retornar un valor"
str1: .asciiz "Promedio de notas:"
str2: .asciiz "Sin notas"
__noret_main: .asciiz "[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0
    move $fp, $sp
    jal f_main
    li $v0, 10
    syscall
f_promedio:
    addi $sp, $sp, -8
    sw $ra, 4($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -32
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    l.d $f0, 24($fp)
    l.d $f2, 16($fp)
    add.d $f4, $f0, $f2
    s.d $f4, -16($fp)
    l.d $f0, -16($fp)
    l.d $f2, 8($fp)
    add.d $f4, $f0, $f2
    s.d $f4, -24($fp)
    l.d $f0, -24($fp)
    s.d $f0, -8($fp)
    l.d $f0, -8($fp)
    la $t9, dbl1
    l.d $f2, 0($t9)
    mtc1 $zero, $f6
    cvt.d.w $f6, $f6
    c.eq.d $f2, $f6
    bc1t __err_div
    div.d $f4, $f0, $f2
    s.d $f4, -32($fp)
    l.d $f0, -32($fp)
    j f_promedio_ret
    la $a0, __noret_promedio
    j __error
f_promedio_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 4($sp)
    addi $sp, $sp, 8
    jr $ra
f_factorial:
    addi $sp, $sp, -8
    sw $ra, 4($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -32
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    lw $t0, 8($fp)
    li $t1, 1
    sle $t2, $t0, $t1
    sw $t2, -8($fp)
    lw $t0, -8($fp)
    beq $t0, $zero, L1
    li $v0, 1
    j f_factorial_ret
    j L2
L1:
    lw $t0, 8($fp)
    li $t1, 1
    subu $t2, $t0, $t1
    sw $t2, -16($fp)
    addi $sp, $sp, -8
    lw $t0, -16($fp)
    sw $t0, 0($sp)
    jal f_factorial
    addi $sp, $sp, 8
    sw $v0, -24($fp)
    lw $t0, 8($fp)
    lw $t1, -24($fp)
    mul $t2, $t0, $t1
    sw $t2, -32($fp)
    lw $v0, -32($fp)
    j f_factorial_ret
L2:
    la $a0, __noret_factorial
    j __error
f_factorial_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 4($sp)
    addi $sp, $sp, 8
    jr $ra
f_main:
    addi $sp, $sp, -8
    sw $ra, 4($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -120
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    li $t0, 0
    sw $t0, -8($fp)
    li $t0, 0
    sw $t0, -16($fp)
    li $t0, 0
    sw $t0, -24($fp)
L3:
    lw $t0, -24($fp)
    li $t1, 3
    slt $t2, $t0, $t1
    sw $t2, -32($fp)
    lw $t0, -32($fp)
    beq $t0, $zero, L4
    lw $t0, -24($fp)
    li $t1, 7
    addu $t2, $t0, $t1
    sw $t2, -40($fp)
    lw $t0, -16($fp)
    lw $t1, -40($fp)
    addu $t2, $t0, $t1
    sw $t2, -48($fp)
    lw $t0, -48($fp)
    sw $t0, -16($fp)
L5:
    lw $t0, -24($fp)
    li $t1, 1
    addu $t2, $t0, $t1
    sw $t2, -56($fp)
    lw $t0, -56($fp)
    sw $t0, -24($fp)
    j L3
L4:
L6:
    lw $t0, -8($fp)
    li $t1, 0
    slt $t2, $t1, $t0
    sw $t2, -64($fp)
    lw $t0, -64($fp)
    beq $t0, $zero, L7
    lw $t0, -8($fp)
    li $t1, 1
    subu $t2, $t0, $t1
    sw $t2, -72($fp)
    lw $t0, -72($fp)
    sw $t0, -8($fp)
    j L6
L7:
    lw $t0, -16($fp)
    li $t1, 0
    slt $t2, $t1, $t0
    sw $t2, -80($fp)
    lw $t0, -80($fp)
    beq $t0, $zero, L8
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    lw $a0, 0($sp)
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
    li $t0, 8
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -88($fp)
    li $t0, 9
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -96($fp)
    li $t0, 10
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -104($fp)
    addi $sp, $sp, -8
    l.d $f0, -88($fp)
    s.d $f0, 0($sp)
    addi $sp, $sp, -8
    l.d $f0, -96($fp)
    s.d $f0, 0($sp)
    addi $sp, $sp, -8
    l.d $f0, -104($fp)
    s.d $f0, 0($sp)
    jal f_promedio
    addi $sp, $sp, 24
    s.d $f0, -112($fp)
    addi $sp, $sp, -8
    l.d $f0, -112($fp)
    s.d $f0, 0($sp)
    l.d $f12, 0($sp)
    li $v0, 3
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
    addi $sp, $sp, -8
    li $t0, 5
    sw $t0, 0($sp)
    jal f_factorial
    addi $sp, $sp, 8
    sw $v0, -120($fp)
    addi $sp, $sp, -8
    lw $t0, -120($fp)
    sw $t0, 0($sp)
    lw $a0, 0($sp)
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
    j L9
L8:
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    lw $a0, 0($sp)
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
L9:
    li $v0, 0
    j f_main_ret
    la $a0, __noret_main
    j __error
f_main_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 4($sp)
    addi $sp, $sp, 8
    jr $ra

# Rutinas de error de ejecución
__err_div:
    la $a0, __err_div_msg
    j __error
__err_stack:
    la $a0, __err_stack_msg
    j __error
__error:
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 10
    syscall
