"""Real-SDK native32, independent guest-model rows and separate-TU ABI checks."""
import json, struct
from dataclasses import dataclass
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools.tests import game_object_height_modes_1511dbc4_sdk as sdk
from tools.tests import game_object_height_modes_1511dbc4_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
@dataclass(frozen=True)
class NativeCase(g.Case):quiet_cos:int=1

def main():
 corpus=[NativeCase(**vars(c)) for c in g.cases() if c.alias==0];rows=bytearray()
 for c in corpus:
  initial=g.fixture(c);end,calls,observations,env=g.reference(initial,c)
  meta=(c.mode,c.fresh,c.value,c.rm,c.mutation,c.seed,c.ticks,0)
  rows.extend(struct.pack('<8I',*meta))
  for memory in (initial,end):
   obj=bytearray(g.data(memory,g.OBJ,160));obj[124:128]=bytes(4);rows.extend(obj)
   rows.extend(struct.pack('<4I',*[g.read(memory,g.STATE+4*i) for i in range(4)]))
   rows.extend(struct.pack('<8I',*[g.read(memory,g.OTHER+4*i) for i in range(8)]))
   rows.extend(struct.pack('<3I',*[g.read(memory,a) for a in (g.INIT,g.SCALE,g.TICKS)]))
  ptr=g.read(end,g.OBJ+124);assert ptr in (0,g.STATE,g.OTHER)
  rows.extend(struct.pack('<2I',{0:0,g.STATE:1,g.OTHER:2}[ptr],len(calls)))
  for i in range(2):
   if i<len(calls):
    target,args=calls[i];a=list(args)+[0]*(4-len(args));rm,flags=observations[i]
    rows.extend(struct.pack('<7I',1 if target==g.ALLOCATE else 2,*a,rm,flags))
   else:rows.extend(bytes(28))
  rows.extend(struct.pack('<3I',env.rm,env.flags,g.read(end,g.MARK)))
 assert len(rows)==548*len(corpus)
 binary=p.O/'native-rows.bin';binary.write_bytes(rows)
 assembly=p.O/'native-rows.S';assembly.write_bytes(('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+binary.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n').encode())
 prefix='#include <ultra64.h>\n'+sdk.VIEW+'\nextern f32 D_800A3210,D_800A3214;extern s32 D_800BE9E4;\ns32 allocate_memory(s32,s32,s32,s32);f32 cosf(f32);void invoke_height(u8*);\n'
 body=sdk.body()
 harness=r'''
f32 D_800A3210,D_800A3214;s32 D_800BE9E4;
typedef struct {u8 object[160];u32 state[4],other[8],globals[3];} Snapshot;
typedef struct {u32 kind,args[4],rm,flags;} Observation;
typedef struct {u32 mode,fresh,value,rm,mutation,seed,ticks,pad;Snapshot initial,expected;
u32 ptr,count;Observation calls[2];u32 final_rm,final_flags,marker;} Row;
typedef char row548[sizeof(Row)==548?1:-1];extern const Row fixture_rows[ROWCOUNT];
static ObjectView1511DBC4 object;static f32 states[4],other[8];
static const Row *current;static u32 ordinal,bad,marker;
static const u32 values[]={0,0x80000000,0x3f800000,0xbf800000,0x42b30000,0x42b40000,0x42b50000,0x7f7fffff,
0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345,1,0x80000001,0x4b800001};
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 environment(u32 rm,u32 flags){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[rm]<<13)|flags;}
static void store(f32*p,u32 v){u8*b=(u8*)p;for(u32 i=0;i<4;i++)b[i]=(u8)(v>>(8*i));}
static u32 load(const f32*p){const u8*b=(const u8*)p;return b[0]|((u32)b[1]<<8)|((u32)b[2]<<16)|((u32)b[3]<<24);}
static u32 mapped(u32 i){return i>=8&&i<12?19-i:i;}
static void call(u32 kind,u32 a,u32 b,u32 c,u32 d){
 u32 i=ordinal++;if(i>=current->count){bad=1;return;}const Observation*o=&current->calls[i];
 if(o->kind!=kind||o->args[0]!=a||o->args[1]!=b||o->args[2]!=c||o->args[3]!=d||
 (csr()&0x603fu)!=(environment(o->rm,o->flags)&0x603fu))bad=1;
}
static void effect(u32 target){marker=0x13579bdfu^target;
 if(current->mutation){object.flags=(u8)(((object.flags^0xa4)&0xfc)|((current->mode+1)&3));
 store(&object.height,values[(current->value+7)%16]);object.state=other;
 D_800BE9E4=(s32)(current->ticks^0x80000001u);store(&D_800A3210,values[(current->value+3)%16]);
 if(target==0x15047c00u)store(states,values[(current->value+11)%16]);
 static const u32 flags[]={1,0,32,33};setcsr(environment((current->rm+1)%4,flags[current->mode]));}}
__attribute__((noinline))s32 allocate_memory(s32 a,s32 b,s32 c,s32 d){call(1,(u32)a,(u32)b,(u32)c,(u32)d);effect(0x10003c40u);return (s32)(u32)states;}
__attribute__((noinline))f32 cosf(f32 a){call(2,load(&a),0,0,0);effect(0x15047c00u);
 union {u32 u;f32 f;}v;v.u=values[(current->value+9)%16];if((v.u&0x7f800000u)==0x7f800000u&&(v.u&0x7fffffu))v.u|=0x400000u;return v.f;}
static s32 run(void){for(u32 k=0;k<ROWCOUNT;k++){current=&fixture_rows[k];const Snapshot*s=&current->initial;
 for(u32 i=0;i<160;i++)((u8*)&object)[mapped(i)]=s->object[i];
 for(u32 i=0;i<4;i++)store(&states[i],s->state[i]);for(u32 i=0;i<8;i++)store(&other[i],s->other[i]);
 object.state=current->fresh?0:states;store(&D_800A3210,s->globals[0]);store(&D_800A3214,s->globals[1]);D_800BE9E4=(s32)s->globals[2];
 ordinal=bad=0;marker=0x5a7794b1u;setcsr(environment(current->rm,0));invoke_height((u8*)&object);
 s=&current->expected;if(bad||ordinal!=current->count||(csr()&0x603fu)!=(environment(current->final_rm,current->final_flags)&0x603fu))return 42;
 for(u32 i=0;i<160;i++)if(!(i>=124&&i<128)&&((u8*)&object)[mapped(i)]!=s->object[i])return 42;
 for(u32 i=0;i<4;i++)if(load(&states[i])!=s->state[i])return 42;for(u32 i=0;i<8;i++)if(load(&other[i])!=s->other[i])return 42;
 f32*expected=current->ptr==0?0:current->ptr==1?states:other;if(object.state!=expected)return 42;
 if(load(&D_800A3210)!=s->globals[0]||load(&D_800A3214)!=s->globals[1]||(u32)D_800BE9E4!=s->globals[2])return 42;
 if(current->count&&marker!=current->marker)return 42;
 }return 0;}
static void quit(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
__attribute__((force_align_arg_pointer))void _start(void){quit(run());}
'''.replace('ROWCOUNT',str(len(corpus)))
 wrapper='\nvoid invoke_height(u8*object){func_1511DBC4(object);}\n'
 flags=['-frounding-math','-fno-fast-math','-fstrict-aliasing','-fno-builtin']
 profiles=[]
 def build(text,label,opt='-O2',extra=(),sources=()):
  f=p.O/(label+'.c');exe=p.O/label;f.write_bytes(text.encode());args=native_command(opt)+flags+list(extra)+[str(f),*[str(s) for s in sources],str(assembly),'-o',str(exe)]
  q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-build.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(label,q.stderr[-3000:])
  q=p.subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);return q.returncode,args
 for opt in ('-O0','-O2','-O3'):
  rc,args=build(prefix+body+wrapper+harness,'native-'+opt[1:],opt);assert rc==0,(opt,rc)
  profiles.append(dict(profile=opt,cases=len(corpus),exit=rc,command=args))
 controls=[]
 for label,old,new in [('allocate_size','allocate_memory(16, 1, 0, 0)','allocate_memory(17, 1, 0, 0)'),
   ('allocate_flag','allocate_memory(16, 1, 0, 0)','allocate_memory(16, 2, 0, 0)'),
   ('initial_step','existing[3] = D_800A3210;','existing[2] = D_800A3210;'),
   ('amplitude','* 0.5f','* 1.0f'),('phase_step','3.0f *','4.0f *'),
   ('clamp','mode = 3;','mode = 2;'),('flag_mask','&= ~3;','&= ~2;')]:
  assert old in body;rc,args=build(prefix+body.replace(old,new)+wrapper+harness,'native-wrong-'+label);assert rc==42,(label,rc);controls.append(label)
 target=p.O/'native-lto-target.c';caller=p.O/'native-lto-caller.c';target.write_bytes((prefix+body).encode());caller.write_bytes(('#include <ultra64.h>\nvoid func_1511DBC4(u8*);'+wrapper).encode())
 rc,args=build(prefix+harness,'native-lto','-O3',('-flto','-Werror=lto-type-mismatch'),(target,caller));assert rc==0,('LTO',rc)
 bad=p.O/'native-lto-wrong-caller.c';bad.write_bytes(b'#include <ultra64.h>\nvoid func_1511DBC4(u8*,s32);void invoke_height(u8*p){func_1511DBC4(p,7);}\n')
 args=native_command('-O3')+flags+['-flto','-Werror=lto-type-mismatch',str(p.O/'native-lto.c'),str(target),str(bad),str(assembly),'-o',str(p.O/'native-lto-wrong')]
 q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-wrong-build.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'type' in q.stderr.lower()
 report=dict(function=p.FN,cases_per_profile=len(corpus),native_executions=len(corpus)*3,profiles=profiles,separate_TU_LTO_cases=len(corpus),wrong_arity_rejected=True,
             C_mutation_controls=controls,real_SDK_32bit_layout=True,strict_aliasing_and_trapping_UBSan=True,rounding_modes=4,
             native_public_object_and_state_are_disjoint=True,adversarial_aliases_are_guest_only=True,
             cosine_provider_quiets_NaN_return_for_native32_x87_ABI=True,actual_native_original_caller_not_claimed=True,
             source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='profiles'}),flush=True)
if __name__=='__main__':main()
