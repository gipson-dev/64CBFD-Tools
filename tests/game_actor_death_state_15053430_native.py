"""Actual SDK native32 qualification with an explicit defined cast domain."""
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.tests import game_actor_death_state_15053430_guest as g
from dataclasses import astuple
import json,struct,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
def castable(value):
 if value&0x7f800000==0x7f800000:return False
 x=g.fp.floating(value);return -2147483648<=x<2147483648
def native_cases():
 for c in g.cases():
  dispatch=c.identity!=255 and c.counter==0 and bool(c.flags&0x20)
  if dispatch:
   y=g.fp.operation(c.y,g.fp.bits(50.),0,c.rm)[0]
   if not all(castable(v) for v in (c.x,y,c.z)):continue
  yield c
def main():
 source=(p.O/'selected-source.c').read_text();lo,hi=p.function_span(source,p.FN);body=source[lo:hi];cases=list(native_cases());blob=bytearray();names=list(g.ARITY)
 for c in cases:
  initial=g.fixture(c);end,calls,obs,env,value=g.reference(initial,c);assert len(calls)<=3;blob.extend(struct.pack('<16I',*map(g.U,astuple(c)),len(calls),*env,value));blob.extend(g.projection(initial));blob.extend(g.projection(end))
  for i in range(3):
   if i<len(calls):
    t,args=calls[i];name=next(n for n in names if g.symbols()[n]==t);values=[names.index(name),*args,*([0]*(6-len(args))),*obs[i][1]];projection=obs[i][0]
   else:values=[0]*9;projection=bytes(1048)
   blob.extend(struct.pack('<9I',*values));blob.extend(projection)
 assert len(blob)==len(cases)*5412;rows=p.O/'native-rows.bin';rows.write_bytes(blob);asm=p.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 prefix='''#include <ultra64.h>
#include "structs.h"
extern struct124 *D_800D1C90[187];extern s16 *D_800D2110;
void func_15060F28(struct127 *,s32);void func_1505D2B8(struct127 *,u8);
void func_151669A0(s32,s32,s32,f32,u8,s32);s32 func_1507D754(struct127 *);
void func_15055B0C(struct127 *,s32);void func_15053694(struct127 *);void func_150536D0(struct127 *);
s32 func_15053430(struct127 *);
typedef char actor812[sizeof(struct127)==812?1:-1];typedef char pointer32[sizeof(void*)==4?1:-1];
typedef char flag_offset[__builtin_offsetof(struct124,data.i.unk0)==40 && sizeof(((struct124*)0)->data.i.unk0)==1?1:-1];
'''
 fields=[('interaction_state',0,4),('id',4,1),('x_position',0x14,4),('y_position',0x18,4),('z_position',0x1c,4),('unk10E',0x10e,1),('unk13F',0x13f,1)]
 for name,off,n in fields:prefix+=f'typedef char field_{name}[__builtin_offsetof(struct127,{name})=={off} && sizeof(((struct127*)0)->{name})=={n}?1:-1];\n'
 suffix=r'''
typedef struct{u32 id,args[6],rm,flags;u8 observed[1048];}Call;
typedef struct{u32 c[12],count,rm,flags,value;u8 initial[1048],expected[1048];Call calls[3];}Row;
typedef char row5412[sizeof(Row)==5412?1:-1];extern const Row fixture_rows[ROWCOUNT];
struct ActorStore{u8 before[4];struct127 actor;u8 after[4];};static struct ActorStore store;
struct ZoneStore{u8 before[4];s16 values[256];u8 after[4];};static struct ZoneStore zones,alternate;
static struct124 definition;struct124 *D_800D1C90[187];s16 *D_800D2110;
static const Row *current;static u32 call_count,bad;static u8 initial_actor[820];
static const u32 offsets[7]={0,4,20,24,28,270,319},widths[7]={4,1,4,4,4,1,1};
static u32 get(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static u32 be(const u8*p,u32 n){u32 i,v=0;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static u32 env(u32 rm,u32 flags){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[rm]<<13)|flags;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v));}
static void emit(u8*out,u32 v,u32 n){u32 i;for(i=0;i<n;i++)out[i]=(u8)(v>>(8*(n-i-1)));}
static void project(u8*out){u32 i,at=0,v,n;const u8*actor=(const u8*)&store.actor;
 for(i=0;i<7;i++){n=widths[i];v=get(actor+offsets[i],n);emit(out+at,v,n);at+=n;}
 out[at++]=definition.data.i.unk0;v=D_800D2110==zones.values?0x50000u:D_800D2110==alternate.values?0x60000u:0;emit(out+at,v,4);at+=4;
 for(i=0;i<256;i++){emit(out+at,get(&zones.values[i],2),2);at+=2;}for(i=0;i<256;i++){emit(out+at,get(&alternate.values[i],2),2);at+=2;}if(at!=1048)bad=1;
}
static void effect(u32 id){u32 mutation=current->c[8],seed=current->c[9];
 if((mutation&1)&&id==2){definition.data.i.unk0^=255;store.actor.unk10E=240;}
 if((mutation&2)&&id==3){D_800D2110=alternate.values;store.actor.unk13F^=255;definition.data.i.unk0^=255;}
 if(mutation&4){store.actor.id=186;store.actor.unk10E=239;put(&store.actor.x_position,0xc1100000u,4);put(&store.actor.y_position,0x41000000u,4);put(&store.actor.z_position,0xc0e00000u,4);}
 if(mutation&8)setcsr(env((current->c[11]+call_count)%4,1u<<(call_count%6)));(void)seed;
}
static s32 provider(u32 id,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f){u32 actual[6]={a,b,c,d,e,f},i;u8 projected[1048];const Call*expected;
 if(call_count>=current->count){bad=1;return 0;}expected=&current->calls[call_count];if(expected->id!=id||(csr()&0x603fu)!=(env(expected->rm,expected->flags)&0x603fu))bad=1;
 for(i=0;i<6;i++)if(actual[i]!=expected->args[i])bad=1;project(projected);for(i=0;i<1048;i++)if(projected[i]!=expected->observed[i])bad=1;call_count++;effect(id);return (s32)(id==3?current->c[3]:0x6abc0000u+call_count*0x100+current->c[9]);
}
static u32 actor_arg(const void*p){if(p!=&store.actor)bad=1;return 0x30000;}
void func_15060F28(struct127*a,s32 b){(void)provider(0,actor_arg(a),(u32)b,0,0,0,0);}
void func_1505D2B8(struct127*a,u8 b){(void)provider(1,actor_arg(a),b,0,0,0,0);}
void func_151669A0(s32 a,s32 b,s32 c,f32 d,u8 e,s32 f){(void)provider(2,(u32)a,(u32)b,(u32)c,get(&d,4),e,(u32)f);}
s32 func_1507D754(struct127*a){return provider(3,actor_arg(a),0,0,0,0,0);}
void func_15055B0C(struct127*a,s32 b){(void)provider(4,actor_arg(a),(u32)b,0,0,0,0);}
void func_15053694(struct127*a){(void)provider(5,actor_arg(a),0,0,0,0,0);}
void func_150536D0(struct127*a){(void)provider(6,actor_arg(a),0,0,0,0,0);}
static s32 check(const Row*row){u32 i,j,n,at=0,v;u8 result[1048],*actor=(u8*)&store.actor,*all=(u8*)&store,*def=(u8*)&definition; s32 value;
 current=row;call_count=bad=0;for(i=0;i<820;i++)all[i]=(u8)(((s32)i-4)*29+row->c[9]*11+90);
 for(i=0;i<7;i++){n=widths[i];v=be(row->initial+at,n);put(actor+offsets[i],v,n);at+=n;}
 for(i=0;i<sizeof(definition);i++)def[i]=(u8)(i*29+row->c[9]*11+90);definition.data.i.unk0=row->initial[at++];D_800D2110=zones.values;at+=4;for(i=0;i<187;i++)D_800D1C90[i]=&definition;
 for(i=0;i<4;i++){zones.before[i]=alternate.before[i]=(u8)(((s32)i-4)*29+row->c[9]*11+90);zones.after[i]=alternate.after[i]=(u8)((i+512)*29+row->c[9]*11+90);}
 for(i=0;i<256;i++){put(&zones.values[i],be(row->initial+at,2),2);at+=2;}for(i=0;i<256;i++){put(&alternate.values[i],be(row->initial+at,2),2);at+=2;}if(at!=1048)bad=1;
 for(i=0;i<820;i++)initial_actor[i]=all[i];setcsr(env(row->c[11],0));value=func_15053430(&store.actor);
 if((u32)value!=row->value||call_count!=row->count||(csr()&0x603fu)!=(env(row->rm,row->flags)&0x603fu))bad=1;project(result);for(i=0;i<1048;i++)if(result[i]!=row->expected[i])bad=1;
 for(i=0;i<820;i++){u32 allowed=0;for(j=0;j<7;j++)if(i>=offsets[j]+4&&i<offsets[j]+widths[j]+4)allowed=1;if(!allowed&&all[i]!=initial_actor[i])bad=1;}
 for(i=0;i<187;i++)if(D_800D1C90[i]!=&definition)bad=1;
 for(i=0;i<sizeof(definition);i++)if(i!=40&&def[i]!=(u8)(i*29+row->c[9]*11+90))bad=1;
 for(i=0;i<4;i++)if(zones.before[i]!=(u8)(((s32)i-4)*29+row->c[9]*11+90)||alternate.before[i]!=zones.before[i]||zones.after[i]!=(u8)((i+512)*29+row->c[9]*11+90)||alternate.after[i]!=zones.after[i])bad=1;
 return bad?42:0;
}
static s32 main(void){u32 i;for(i=0;i<ROWCOUNT;i++)if(check(&fixture_rows[i]))return 42;return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=main();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''.replace('ROWCOUNT',str(len(cases)))
 base=native_command('-O2')+['-fstrict-aliasing','-frounding-math','-fsignaling-nans','-fsanitize=float-cast-overflow','-fno-sanitize-recover=all']
 def run(label,code,opt,wanted):
  f=p.O/(label+'.c');exe=p.O/(label+'.exe');f.write_text(prefix+code+'\n'+suffix);args=[opt if a=='-O2' else a for a in base]+[str(f),str(asm),'-o',str(exe)];q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-3000:]);q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==wanted,(label,q.returncode,q.stdout,q.stderr);return dict(comparison_exit=q.returncode,source_sha256=p.sha(f),binary_sha256=p.sha(exe),command=args)
 profiles={opt:run('native-'+opt,body,'-'+opt,0) for opt in ('O0','O2','O3')};controls=[]
 changes=[('identity-argument','if (actor->id == 0xFF) {\n        func_15060F28(actor, 1);','if (actor->id == 0xFF) {\n        func_15060F28(actor, 2);'),('phase','actor->unk10E != 0','actor->unk10E == 0'),('height','actor->y_position + 50.0f','actor->y_position + 51.0f'),('scale','0.5f, 255, 0','0.25f, 255, 0'),('query-mask','flags & 4','flags & 8'),('state','interaction_state = 42','interaction_state = 43'),('timer','actor, 1200','actor, 1201'),('zone',' = 1250;',' = 1251;'),('query-result','result == 1','result == 2'),('x-coordinate','(s32)actor->x_position','(s32)(actor->x_position + 1.0f)')]
 for label,old,new in changes:assert body.count(old)==1,(label,old);controls.append(dict(label=label,**run('native-control-'+label,body.replace(old,new),'-O2',42)))
 report=dict(function=p.FN,cases_per_profile=len(cases),executions=len(cases)*3,profiles=profiles,effective_source_controls=controls,comparison_exit42_only=True,no_signal_or_UBSan_trap_counted=True,SDK_actor_bytes=812,field_offset_width_pins=8,strict_aliasing_trapping_UBSan_and_float_cast_overflow=True,cast_domain='Native C casts only finite values in signed32 range, including rounded y+50. Noncasting paths may carry arbitrary raw floats.',excluded_from_native_cast_domain=len(list(g.cases()))-len(cases),all256_flag_values=True,rounding_modes=4,provider_rounding_and_sticky_status_mutations=True,raw_binary32_projections_exact=True,FP_backend='Masked SSE model only; no R4300 exception or NaN payload claim',source_installed=False,matching_credit=0);(p.O/'native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','effective_source_controls')}),flush=True)
if __name__=='__main__':main()
