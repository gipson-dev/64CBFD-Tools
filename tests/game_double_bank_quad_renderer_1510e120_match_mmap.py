"""Verify only the current native process can reserve the required test pages."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_callers import *
from tools.tests.game_double_bank_quad_renderer_1510e120_match_sdk import native_command
def pages():
    return sorted({a&~4095 for p,n in PARENT_REGIONS for a in range(p&~4095,((p+n+4095)&~4095),4096)})
def main():
    dest=O/'mmap-probe-v31.json';assert not dest.exists();p=O/'mmap-probe-v31.c';exe=p.with_suffix('.bin');assert not p.exists()
    text='''#include <ultra64.h>
static __attribute__((noreturn)) void done(u32 x){__asm__ volatile("int $0x80"::"a"(1),"b"(x):"memory");__builtin_unreachable();}
static u32 map(u32 wanted){u32 args[6]={wanted,4096,3,0x100022,0xffffffffu,0};u32 out;__asm__ volatile("int $0x80":"=a"(out):"0"(90),"b"(args):"memory","cc");return out;}
static const u32 pages[]={PAGES};
void _start(void){u32 i;for(i=0;i<sizeof(pages)/sizeof(*pages);i++){if(map(pages[i])!=pages[i])done(90);*(volatile u32*)pages[i]=0xa5a55a5a;if(*(volatile u32*)pages[i]!=0xa5a55a5a)done(91);}done(0);}
'''.replace('PAGES',','.join('0x%08Xu'%n for n in pages()))
    p.write_text(text);q=subprocess.run(native_command('-O2')+['-o',str(exe),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],capture_output=True,timeout=10);assert q.returncode==0 and not(q.stdout or q.stderr),(q.returncode,q.stdout,q.stderr)
    row=dict(passed=True,process_private_pages=len(pages()),page_addresses=pages(),exact_addresses_reserved_without_replacing_existing_maps=True,no_other_process_or_system_configuration_changed=True,binary_SHA256=sha(exe),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
