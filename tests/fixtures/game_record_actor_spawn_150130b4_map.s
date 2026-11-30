 .text
.globl map_region32
.type map_region32,@function
map_region32:
pushl %ebp
pushl %ebx
pushl %esi
pushl %edi
movl 20(%esp),%ebx
movl 24(%esp),%ecx
movl $3,%edx
movl $0x32,%esi
movl $-1,%edi
xorl %ebp,%ebp
movl $192,%eax
int $0x80
popl %edi
popl %esi
popl %ebx
popl %ebp
ret
.size map_region32,.-map_region32
.section .note.GNU-stack,"",@progbits
