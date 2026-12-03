.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
.align 3
dbl1: .double 3.0
__noret_promedio: .asciiz "[ERROR DE EJECUCION] La funcion 'promedio' termino sin retornar un valor"
.align 3
dbl2: .double 8.5
.align 3
dbl3: .double 9.0
.align 3
dbl4: .double 7.5
str1: .asciiz "Promedio:"
.align 3
dbl5: .double 6.0
str2: .asciiz "Estado: Aprobado"
str3: .asciiz "Estado: Reprobado"
str4: .asciiz "Iteraciones while:"
str5: .asciiz "Suma for:"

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
f_main:
    addi $sp, $sp, -8
    sw $ra, 4($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -112
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    la $t9, dbl2
    l.d $f0, 0($t9)
    s.d $f0, -8($fp)
    la $t9, dbl3
    l.d $f0, 0($t9)
    s.d $f0, -16($fp)
    la $t9, dbl4
    l.d $f0, 0($t9)
    s.d $f0, -24($fp)
    addi $sp, $sp, -8
    l.d $f0, -8($fp)
    s.d $f0, 0($sp)
    addi $sp, $sp, -8
    l.d $f0, -16($fp)
    s.d $f0, 0($sp)
    addi $sp, $sp, -8
    l.d $f0, -24($fp)
    s.d $f0, 0($sp)
    jal f_promedio
    addi $sp, $sp, 24
    s.d $f0, -40($fp)
    l.d $f0, -40($fp)
    s.d $f0, -32($fp)
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    addi $sp, $sp, -8
    l.d $f0, -32($fp)
    s.d $f0, 0($sp)
    lw $a0, 8($sp)
    li $v0, 4
    syscall
    li $a0, 32
    li $v0, 11
    syscall
    l.d $f12, 0($sp)
    li $v0, 3
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 16
    l.d $f0, -32($fp)
    la $t9, dbl5
    l.d $f2, 0($t9)
    c.le.d $f2, $f0
    li $t2, 0
    bc1t cmp_true1
    j cmp_end2
cmp_true1:
    li $t2, 1
cmp_end2:
    sw $t2, -48($fp)
    lw $t0, -48($fp)
    beq $t0, $zero, L1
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
    j L2
L1:
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    lw $a0, 0($sp)
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
L2:
    li $t0, 0
    sw $t0, -56($fp)
L3:
    lw $t0, -56($fp)
    li $t1, 3
    slt $t2, $t0, $t1
    sw $t2, -64($fp)
    lw $t0, -64($fp)
    beq $t0, $zero, L4
    lw $t0, -56($fp)
    li $t1, 1
    addu $t2, $t0, $t1
    sw $t2, -72($fp)
    lw $t0, -72($fp)
    sw $t0, -56($fp)
    j L3
L4:
    addi $sp, $sp, -8
    la $t0, str4
    sw $t0, 0($sp)
    addi $sp, $sp, -8
    lw $t0, -56($fp)
    sw $t0, 0($sp)
    lw $a0, 8($sp)
    li $v0, 4
    syscall
    li $a0, 32
    li $v0, 11
    syscall
    lw $a0, 0($sp)
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 16
    li $t0, 0
    sw $t0, -80($fp)
    li $t0, 1
    sw $t0, -88($fp)
L5:
    lw $t0, -88($fp)
    li $t1, 3
    sle $t2, $t0, $t1
    sw $t2, -96($fp)
    lw $t0, -96($fp)
    beq $t0, $zero, L6
    lw $t0, -80($fp)
    lw $t1, -88($fp)
    addu $t2, $t0, $t1
    sw $t2, -104($fp)
    lw $t0, -104($fp)
    sw $t0, -80($fp)
L7:
    lw $t0, -88($fp)
    li $t1, 1
    addu $t2, $t0, $t1
    sw $t2, -112($fp)
    lw $t0, -112($fp)
    sw $t0, -88($fp)
    j L5
L6:
    addi $sp, $sp, -8
    la $t0, str5
    sw $t0, 0($sp)
    addi $sp, $sp, -8
    lw $t0, -80($fp)
    sw $t0, 0($sp)
    lw $a0, 8($sp)
    li $v0, 4
    syscall
    li $a0, 32
    li $v0, 11
    syscall
    lw $a0, 0($sp)
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 16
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
