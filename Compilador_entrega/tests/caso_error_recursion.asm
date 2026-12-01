.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_repetir: .asciiz "[ERROR DE EJECUCION] La funcion 'repetir' termino sin retornar un valor"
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
f_repetir:
    addi $sp, $sp, -8
    sw $ra, 4($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -16
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    lw $t0, 8($fp)
    li $t1, 1
    addu $t2, $t0, $t1
    sw $t2, -8($fp)
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    jal f_repetir
    addi $sp, $sp, 8
    sw $v0, -16($fp)
    lw $v0, -16($fp)
    j f_repetir_ret
    la $a0, __noret_repetir
    j __error
f_repetir_ret:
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
    addi $sp, $sp, -8
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    addi $sp, $sp, -8
    li $t0, 0
    sw $t0, 0($sp)
    jal f_repetir
    addi $sp, $sp, 8
    sw $v0, -8($fp)
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    lw $a0, 0($sp)
    li $v0, 1
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    addi $sp, $sp, 8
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
