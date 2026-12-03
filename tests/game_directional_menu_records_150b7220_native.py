"""Native32 real SDK, endian-aware defined bytes, FP environment and LTO ABI."""
import json,struct,subprocess
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests import game_directional_menu_records_150b7220_guest_qualification as gq
from tools.tests import game_directional_menu_records_150b7220_sdk_layout as sdk_layout
from tools.tests.test_game_projected_packet_draw import native_command
UNKNOWN={4,5,6,7,26,27,56,58,59}
def main():
    typ,body=sdk_layout.parts();cases=list(gq.cases());rows=bytearray()
    for c in cases:
        initial=gq.g.fixture(c);end,calls,states,env=gq.reference(initial,c)
        rows.extend(struct.pack('<8I',*[gq.g.U(n) for n in (c.x,c.y,c.size,c.priority,c.width,c.mutation,c.rm,c.environment)]))
        for call,(rm,flags) in zip(calls,states):rows.extend(struct.pack('<2I',rm,flags));rows.extend(call[3])
    assert len(rows)==304*len(cases)
    binary=p.O/'native-rows.bin';binary.write_bytes(rows);assembly=p.O/'native-rows.S';assembly.write_bytes(('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+binary.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n').encode())
    prefix='#include <ultra64.h>\n'+typ+'\n#define D_80091924 ((u8*)0x80091924u)\ns32 D_800BE638;\nvoid *func_15169900(void*,s32);\nvoid invoke_descriptor(s32,s32,s32,s32);\n'
    suffix=r'''
typedef struct {u32 rm,flags;u8 bytes[60];} Observation;
typedef struct {u32 a[4],width,mutation,rm,environment;Observation calls[4];} Row;
typedef char row304[sizeof(Row)==304?1:-1];extern const Row fixture_rows[ROWCOUNT];
static const Row *current;static u32 ordinal,bad;
static u32 csr(void){u32 x;__asm__ volatile("stmxcsr %0":"=m"(x));return x;}
static void setcsr(u32 x){__asm__ volatile("ldmxcsr %0"::"m"(x):"memory");}
static u32 env(u32 rm,u32 flags){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[rm]<<13)|flags;}
static const u8 fields[][2]={{0,4},{4,4},{8,4},{12,4},{16,4},{20,2},{22,2},{24,2},{28,4},{32,4},{36,2},{38,2},{40,2},{42,2},{44,2},{46,2}};
static u32 mapped(u32 off){for(u32 i=0;i<sizeof(fields)/sizeof(fields[0]);i++){u32 a=fields[i][0],n=fields[i][1];if(a<=off&&off<a+n)return a+n-1-(off-a);}return off;}
static u32 defined(u32 i){return !(i>=4&&i<=7)&&i!=26&&i!=27&&i!=56&&i!=58&&i!=59;}
__attribute__((noinline))void *func_15169900(void *arg,s32 priority){u8 *b=arg;u32 i,n=ordinal++;
 if(n>=4){bad=1;return 0;}const Observation *want=&current->calls[n];
 if((u32)priority!=current->a[3]||(csr()&0x603fu)!=(env(want->rm,want->flags)&0x603fu))bad=1;
 for(i=0;i<60;i++)if(defined(i)&&b[mapped(i)]!=want->bytes[i])bad=1;
 if(current->mutation){for(i=0;i<60;i++)b[mapped(i)]=(u8)(b[mapped(i)]+i*13+n*17);D_800BE638=(s32)(0xa0000000u+n);}
 if(current->environment){static const u32 flags[]={0,1,32,33};setcsr(env((current->rm+n+1)%4,flags[n]));}
 return(void*)(0x90000u+n*256u);
}
static void quit(s32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static s32 run(void){for(u32 i=0;i<ROWCOUNT;i++){current=&fixture_rows[i];D_800BE638=(s32)current->width;ordinal=bad=0;setcsr(env(current->rm,0));invoke_descriptor((s32)current->a[0],(s32)current->a[1],(s32)current->a[2],(s32)current->a[3]);if(bad||ordinal!=4)return 42;}return 0;}
__attribute__((force_align_arg_pointer))void _start(void){quit(run());}
'''.replace('ROWCOUNT',str(len(cases)))
    wrapper='\nvoid invoke_descriptor(s32 x,s32 y,s32 duration,s32 priority){func_150B7220(x,y,duration,priority);}\n'
    profiles=[]
    flags=['-frounding-math','-fno-fast-math','-fstrict-aliasing']
    for opt in ('-O0','-O2','-O3'):
        label='native-'+opt[1:];f=p.O/(label+'.c');exe=p.O/label;f.write_bytes((prefix+body+wrapper+suffix).encode());args=native_command(opt)+flags+[str(f),str(assembly),'-o',str(exe)]
        q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-build.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-3000:]
        q=subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0,(label,q.returncode,q.stderr);profiles.append(dict(profile=opt,cases=len(cases),exit=0,command=args,source_sha256=p.sha(f)))
    controls=[]
    mutations=[('width_shift','D_800BE638 >> 1','D_800BE638 >> 2'),('packed_center','(u32)x << 16','(u32)x << 15'),('duration_word','descriptor.field0C = duration;','descriptor.field0C = (s16)duration;'),('first_mode','descriptor.field16 = 0;','descriptor.field16 = 1;'),('second_flag','descriptor.field39 = 8;','descriptor.field39 = 9;'),('third_mode','descriptor.field16 = 0x100;','descriptor.field16 = 0x101;'),('last_coordinate','(u32)x + (u32)extent','(u32)x - (u32)extent'),('priority_byte','func_15169900(&descriptor, priority);','func_15169900(&descriptor, (u8)priority);')]
    for label,old,new in mutations:
        assert old in body;f=p.O/('native-wrong-'+label+'.c');exe=f.with_suffix('');f.write_bytes((prefix+body.replace(old,new)+wrapper+suffix).encode());args=native_command('-O2')+flags+[str(f),str(assembly),'-o',str(exe)]
        q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert q.returncode==0,(label,q.stderr[-1500:]);q=subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);assert q.returncode==42,(label,q.returncode,q.stderr);controls.append(label)
    target=p.O/'native-lto-target.c';providers=p.O/'native-lto-providers.c';caller=p.O/'native-lto-caller.c'
    target.write_bytes((prefix.replace('s32 D_800BE638;','extern s32 D_800BE638;')+body).encode());providers.write_bytes((prefix+suffix).encode());caller.write_bytes(('#include <ultra64.h>\nvoid func_150B7220(s32,s32,s32,s32);'+wrapper).encode())
    exe=p.O/'native-lto';args=native_command('-O3')+flags+['-flto','-Werror=lto-type-mismatch',str(target),str(providers),str(caller),str(assembly),'-o',str(exe)]
    q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-build.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-3000:];q=subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0,(q.returncode,q.stderr)
    wrong=p.O/'native-lto-wrong-caller.c';wrong.write_bytes(('#include <ultra64.h>\nvoid func_150B7220(s32,s32,s32);'+wrapper.replace('func_150B7220(x,y,duration,priority);','func_150B7220(x,y,duration);')).encode())
    badargs=[str(wrong) if arg==str(caller) else str(p.O/'native-lto-wrong') if arg==str(exe) else arg for arg in args];q=subprocess.run(badargs,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-wrong.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'lto-type-mismatch' in q.stderr,q.stderr[-3000:]
    report=dict(function=p.FN,cases_per_profile=len(cases),native_executions=len(cases)*3,profiles=profiles,defined_descriptor_bytes_compared_each_call=51,unspecified_initial_byte_offsets=sorted(UNKNOWN),provider_mutates_all60_bytes_endian_aware=True,all_four_rounding_modes_and_provider_environments=True,trapping_UBSan_and_strict_aliasing=True,effective_source_controls=controls,comparison_exit_only=42,separate_TU_LTO_cases=len(cases),LTO_translation_units=3,effective_wrong_arity_LTO_control=True,actual_original_C_caller_not_executed=True,source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='profiles'}),flush=True)
if __name__=='__main__':main()
