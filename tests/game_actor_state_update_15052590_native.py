"""SDK native32 target, provider snapshots, signed-heading exhaustion and controls."""
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.tests import game_actor_state_update_15052590_guest as g
from dataclasses import astuple
import json,struct,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
def canonical(blob):
 b=bytearray(blob);at=0
 for off,size in g.SPANS:
  if off in (0x40,0x28,0xc4):
   value=int.from_bytes(b[at:at+4],'big')
   if value&0x7f800000==0x7f800000 and value&0x7fffff:b[at:at+4]=(0x7fc00000).to_bytes(4,'big')
  at+=size
 assert len(b)==36;return bytes(b)
def main():
 source=(p.O/'selected-owner-source.c').read_text();lo,hi=p.function_span(source,p.FN);body=source[lo:hi];cases=[*g.cases(),g.Case()];blob=bytearray();names=list(g.ARITY)
 for c in cases:
  initial=g.fixture(c);end,calls,obs,env=g.reference(initial,c);blob.extend(struct.pack('<20I',*map(g.U,astuple(c)),len(calls),*env));blob.extend(g.projection(initial));blob.extend(canonical(g.projection(end)))
  for i in range(13):
   if i<len(calls):
    target,args=calls[i];name=next(n for n in names if g.symbols()[n]==target);values=[names.index(name),*args,*([0]*(6-len(args))),*obs[i][1]];projection=canonical(obs[i][0])
   else:values=[0]*9;projection=bytes(36)
   blob.extend(struct.pack('<9I',*values));blob.extend(projection)
 assert len(blob)==len(cases)*1088;rows=p.O/'native-rows.bin';rows.write_bytes(blob);asm=p.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 headings=[]
 for h in range(65536):
  value=((h+0x4000)&65535)^32768;value-=32768;headings.append(g.fp.operation(g.fp.operation(value&0xffffffff,0,32,0)[0],0x3bb40000,2,0)[0])
 table=p.O/'native-headings.bin';table.write_bytes(struct.pack('<65536I',*headings));hasm=p.O/'native-headings.S';hasm.write_text('.section .rodata\n.balign 4\n.global heading_values\nheading_values:\n.incbin "'+table.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 prefix='''#include <ultra64.h>
#include "structs.h"
extern u8 D_800C35EA,D_800C3E78;extern s32 D_800C3654;extern f32 D_80099344;
void func_150AFC68(s32,s32,s32,s32,u8,s32);s32 func_150229E4(struct127 *);
void func_15053750(struct127 *);void func_1504BB88(struct127 *);s32 func_15056B08(s32);
void func_150585F0(struct127 *,f32);void func_15059140(struct127 *);void func_150597FC(struct127 *);
s32 func_150562FC(struct127 *);s32 func_15054F74(struct127 *);s32 func_150535F4(struct127 *);
s32 func_1502178C(struct127 *,s32,s32);void func_15052590(struct127 *);
typedef char actor812[sizeof(struct127)==812?1:-1];typedef char pointer32[sizeof(void*)==4?1:-1];
'''
 fields=[('unk25C',0x25c,4),('unk80',0x80,1),('stunned',0x104,1),('unk13D',0x13d,1),('unk7A',0x7a,2),('unk40',0x40,4),('unk28',0x28,4),('unk184',0x184,4),('health',0x1ca,1),('unkC4',0xc4,4)]
 for name,off,size in fields:prefix+=f'typedef char field_{name}[__builtin_offsetof(struct127,{name})=={off} && sizeof(((struct127*)0)->{name})=={size}?1:-1];\n'
 suffix=r'''
typedef struct {u32 id,args[6],rm,flags;u8 observed[36];} Call;
typedef struct {u32 c[17],count,rm,flags;u8 initial[36],expected[36];Call calls[13];} Row;
typedef char row1088[sizeof(Row)==1088?1:-1];
extern const Row fixture_rows[ROWCOUNT];extern const u32 heading_values[65536];
struct ActorStore {u8 before[4];struct127 actor;u8 after[4];};static struct ActorStore store;
static u8 initial_bytes[820];static const Row *current;static u32 call_count,bad;
u8 D_800C35EA,D_800C3E78;s32 D_800C3654;f32 D_80099344;
static const u32 offsets[10]={604,128,260,317,122,64,40,388,458,196};
static const u32 widths[10]={4,1,1,1,2,4,4,4,1,4};
static u32 get(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static u32 be(const u8*p,u32 n){u32 i,v=0;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static u32 env(u32 rm,u32 flags){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[rm]<<13)|flags;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v));}
static u32 nan(u32 v){return (v&0x7f800000u)==0x7f800000u&&(v&0x7fffffu);}
static void project(u8*out){u32 i,j,v,n,at=0;const u8*actor=(const u8*)&store.actor;
 for(i=0;i<10;i++){n=widths[i];v=get(actor+offsets[i],n);if((i==5||i==6||i==9)&&nan(v))v=0x7fc00000u;
  for(j=0;j<n;j++)out[at++]=(u8)(v>>(8*(n-j-1)));}
 out[at++]=D_800C35EA;for(i=0;i<4;i++)out[at++]=((u8*)&D_800C3654)[i];out[at++]=D_800C3E78;v=get(&D_80099344,4);for(i=0;i<4;i++)out[at++]=(u8)(v>>(8*(3-i)));
 if(at!=36)bad=1;
}
static void effect(u32 id){u32 mutation=current->c[12],seed=current->c[13];
 if((mutation&1)&&id==0)D_800C3E78=(u8)(D_800C3E78+0x45);
 if(mutation&2){
  if(id==2)store.actor.stunned^=1;
  if(id==3)store.actor.unk13D^=3;
  if(id==4||id==5)store.actor.unk7A^=0x8001;
  if(id==6){static const u32 v[]={0,0x80000000u,0x40000000u},s[]={14,13,0x8000000eu};put(&store.actor.unk28,v[seed%3],4);put(&store.actor.unk184,s[seed%3],4);}
  if(id==7)store.actor.unk13D^=1;
 }
 if((mutation&4)&&id==0){D_800C35EA=1;((u8*)&D_800C3654)[0]=(u8)(seed&1);}
 if((mutation&8)&&id==7){static const u32 a[]={0xc0e00000u,0x80000001u,0x7fc12345u};put(&store.actor.unkC4,a[seed%3],4);put(&D_80099344,0x3e000000u,4);}
 if(mutation&16)setcsr(env((current->c[15]+call_count)%4,1u<<(call_count%6)));
}
static s32 provider(u32 id,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f){u32 actual[6]={a,b,c,d,e,f},i;u8 projected[36];const Call*expected;
 if(call_count>=current->count){bad=1;return 0;}expected=&current->calls[call_count];
 if(expected->id!=id||(csr()&0x603fu)!=(env(expected->rm,expected->flags)&0x603fu))bad=1;
 for(i=0;i<6;i++)if(actual[i]!=expected->args[i])bad=1;project(projected);for(i=0;i<36;i++)if(projected[i]!=expected->observed[i])bad=1;
 call_count++;effect(id);return (s32)(id==1?current->c[3]:id==10?current->c[11]:0x6abc0000u+call_count*0x100+current->c[13]);
}
static u32 actor_arg(const void*p){if(p!=&store.actor)bad=1;return 0x30000;}
void func_150AFC68(s32 a,s32 b,s32 c,s32 d,u8 e,s32 f){(void)provider(0,(u32)a,(u32)b,(u32)c,(u32)d,e,(u32)f);}
s32 func_150229E4(struct127*a){return provider(1,actor_arg(a),0,0,0,0,0);}
void func_15053750(struct127*a){(void)provider(2,actor_arg(a),0,0,0,0,0);}
void func_1504BB88(struct127*a){(void)provider(3,actor_arg(a),0,0,0,0,0);}
s32 func_15056B08(s32 a){return provider(4,actor_arg((void*)(u32)a),0,0,0,0,0);}
void func_150585F0(struct127*a,f32 b){(void)provider(5,actor_arg(a),get(&b,4),0,0,0,0);}
void func_15059140(struct127*a){(void)provider(6,actor_arg(a),0,0,0,0,0);}
void func_150597FC(struct127*a){(void)provider(7,actor_arg(a),0,0,0,0,0);}
s32 func_150562FC(struct127*a){return provider(8,actor_arg(a),0,0,0,0,0);}
s32 func_15054F74(struct127*a){return provider(9,actor_arg(a),0,0,0,0,0);}
s32 func_150535F4(struct127*a){return provider(10,actor_arg(a),0,0,0,0,0);}
s32 func_1502178C(struct127*a,s32 b,s32 c){return provider(11,actor_arg(a),(u32)b,(u32)c,0,0,0);}
static s32 check(const Row*row){u32 i,j,n,at=0,v;u8 result[36],*actor=(u8*)&store.actor,*all=(u8*)&store;
 current=row;call_count=bad=0;for(i=0;i<820;i++)all[i]=(u8)(((s32)i-4)*29+row->c[13]*11+90);
 for(i=0;i<10;i++){n=widths[i];v=be(row->initial+at,n);put(actor+offsets[i],v,n);at+=n;}
 D_800C35EA=row->initial[at++];for(i=0;i<4;i++)((u8*)&D_800C3654)[i]=row->initial[at++];D_800C3E78=row->initial[at++];put(&D_80099344,be(row->initial+at,4),4);
 for(i=0;i<820;i++)initial_bytes[i]=all[i];setcsr(env(row->c[15],0));func_15052590(&store.actor);
 if(call_count!=row->count||(csr()&0x603fu)!=(env(row->rm,row->flags)&0x603fu))bad=1;project(result);for(i=0;i<36;i++)if(result[i]!=row->expected[i])bad=1;
 for(i=0;i<820;i++){u32 allowed=0;for(j=0;j<10;j++)if(i>=offsets[j]+4&&i<offsets[j]+widths[j]+4)allowed=1;if(!allowed&&all[i]!=initial_bytes[i])bad=1;}
 return bad?42:0;
}
static void big(u8*p,u32 v){p[0]=(u8)(v>>24);p[1]=(u8)(v>>16);p[2]=(u8)(v>>8);p[3]=(u8)v;}
static s32 main(void){u32 i,j,stage;Row row;
 for(i=0;i<ROWCOUNT;i++)if(check(&fixture_rows[i]))return 42;
 for(i=0;i<65536;i++){
  row=fixture_rows[ROWCOUNT-1];row.c[6]=i;row.initial[7]=(u8)(i>>8);row.initial[8]=(u8)i;
  row.expected[7]=(u8)(i>>8);row.expected[8]=(u8)i;big(row.expected+9,heading_values[i]);
  stage=0;for(j=0;j<row.count;j++){
   if(row.calls[j].id==6)stage=1;row.calls[j].observed[7]=(u8)(i>>8);row.calls[j].observed[8]=(u8)i;if(stage)big(row.calls[j].observed+9,heading_values[i]);
  }if(check(&row))return 42;
 }return 0;
}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=main();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''.replace('ROWCOUNT',str(len(cases)))
 # All 65536 signed headings produce exact finite float results; the other
 # arithmetic/environment expectations come from the masked-SSE opcode model.
 base=native_command('-O2')+['-fstrict-aliasing','-frounding-math','-fsignaling-nans','-fno-sanitize-recover=all']
 def run(label,text,opt,expected):
  c=p.O/(label+'.c');exe=p.O/(label+'.exe');c.write_text(prefix+text+'\n'+suffix);args=[opt if a=='-O2' else a for a in base]+[str(c),str(asm),str(hasm),'-o',str(exe)];q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr[-3000:]);q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr);return dict(comparison_exit=q.returncode,source_sha256=p.sha(c),binary_sha256=p.sha(exe),command=args)
 profiles={opt:run('native-'+opt,body,'-'+opt,0) for opt in ('O0','O2','O3')}
 controls=[]
 for label,old,new in [('event-mask','actor->unk25C & 0x80','actor->unk25C & 0x40'),('clear-mask','actor->unk25C &= ~0x80;','actor->unk25C &= ~0x40;'),('gate-byte','((u8 *)&D_800C3654)[0]','((u8 *)&D_800C3654)[1]'),('abort','func_150229E4(actor) != 0','func_150229E4(actor) == 0'),('counter','actor->unk80 = 10;','actor->unk80 = 11;'),('stun','actor->stunned == 0','actor->stunned != 0'),('scale','func_150585F0(actor, 0.05f);','func_150585F0(actor, 0.1f);'),('signed-heading','(s16)(actor->unk7A + 0x4000)','(u16)(actor->unk7A + 0x4000)'),('health-state','(actor->unk184 & 0x1F) == 0xE','(actor->unk184 & 0x1F) == 0xD'),('approach','0.0f - actor->unkC4','actor->unkC4 - 0.0f'),('finish','func_150535F4(actor) == 0','func_150535F4(actor) != 0')]:
  assert body.count(old)==1,(label,old);controls.append(dict(label=label,**run('native-control-'+label,body.replace(old,new),'-O2',42)))
 report=dict(function=p.FN,cases_per_profile=len(cases),exhaustive_heading_cases_per_profile=65536,profiles=profiles,effective_source_controls=controls,comparison_exit42_only=True,no_signal_or_UBSan_trap_counted=True,SDK_actor_bytes=812,field_offset_width_pins=len(fields),strict_aliasing_trapping_UBSan=True,rounding_modes=4,provider_rounding_and_sticky_status_mutations=True,raw_finite_float_results_exact=True,nonfinite_projection_compares_NaN_class_not_payload=True,FP_backend='Masked SSE binary32; not R4300 exception or NaN payload emulation',source_installed=False,matching_credit=0)
 (p.O/'native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','effective_source_controls')}),flush=True)
if __name__=='__main__':main()
