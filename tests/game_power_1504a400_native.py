from tools.experiments import game_power_1504a400_packet as target_packet
"""Actual SDK32 C versus independent guest-derived result and call rows."""
from pathlib import Path
import json,subprocess
from tools.tests import game_power_1504a400_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
    target_packet.prepare()
    root=O/'replay-native';root.mkdir(exist_ok=True);rows=[]
    source_path=R/target_packet.MANIFEST['source']if target_packet.installed()else O/'qualified-source.c';source=source_path.read_text().replace('func_1504A400(','subject(')
    for c in g.cases():
        result,calls=g.reference(c);rows.append('{'+','.join('0x%xu'%x for x in(c.base,c.exponent,result,len(calls),*(a for _,a in calls),*([0]*(2-len(calls)))))+'}')
    text='''#include <ultra64.h>
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4,"SDK32 ABI");
typedef union{u32 u;f32 f;} Bits;
static struct Row{u32 base,exponent,result,count,arg0,arg1;} const rows[]={ROWS};
static const struct Row *current;static u32 calls,error;
static f32 helper(u32 which,f32 value){Bits v,r;v.f=value;
 if(calls>=current->count||which!=calls||v.u!=(calls?current->arg1:current->arg0))error=1;
 /* Expected helper results were produced by the independently guest-checked
    log/exp models; this native fixture checks argument/lifetime/return ABI. */
 r.u=0;switch(current-rows){HELPERS}calls++;return r.f;}
f32 func_1504A620(f32 value){return helper(0,value);}
f32 func_1504A2B0(f32 value){return helper(1,value);}
SOURCE
static int run(void){u32 i;for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
 Bits a,b,r;current=rows+i;calls=error=0;a.u=current->base;b.u=current->exponent;
 r.f=subject(a.f,b.f);if(error||calls!=current->count||r.u!=current->result)return 1;
 }return 0;}
void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result));__builtin_unreachable();}
'''
    helpers=[]
    for i,c in enumerate(g.cases()):
        _,calls=g.reference(c)
        if calls:
            a=g.log.reference(c.base);b=g.e.reference(calls[1][1]);helpers.append('case %d:r.u=calls?0x%xu:0x%xu;break;'%(i,b,a))
    text=text.replace('ROWS',',\n'.join(rows)).replace('HELPERS','\n'.join(helpers)).replace('SOURCE',source)
    def run(src,label,opt):
        path=root/(label+'.c');path.write_text(src);exe=root/label
        args=native_command(opt)+['-fsanitize=float-cast-overflow','-fstrict-aliasing',str(path),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        return subprocess.run([str(exe)],capture_output=True,timeout=20)
    profiles={}
    for opt in('-O0','-O2','-O3'):
        q=run(text,'native'+opt,opt);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stderr)
        profiles[opt]=dict(cases=len(rows),SDK32=True,UBSan=True,float_cast_overflow_checked=True,strict_aliasing=True)
    controls={'zero-exponent':source.replace('return 1.0f;','return 2.0f;'),'initial-decrement':source.replace('exponent--;\n','exponent++;\n'),'negative-division':source.replace('factor /= base;','factor *= base;')}
    for label,bad in controls.items():
        assert bad!=source;q=run(text.replace(source,bad),'control-'+label,'-O2');assert q.returncode==1,(label,q.returncode,q.stderr)
    q=dict(profiles=profiles,effective_controls=list(controls),executions=len(rows)*3,actual_C_source=True,typed_two_float_call_and_float_return=True,source_installed=target_packet.installed(),matching_credit=0,limits='Allocated SDK32 and bounded finite casts; opaque helper return rows, not native libm, full caller, guest home mutation, FCSR or hardware acceptance.')
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
