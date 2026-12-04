"""Two-TU native capture pass against guest-independent expected packets/state."""
from dataclasses import replace
import itertools,json,struct
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools.tests import game_framebuffer_capture_pass_151d6778_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
BASE='''#include <ultra64.h>
extern s32 D_800BE570,D_800BE9F0,D_800BE620,D_800BE624;
extern u8 D_800BE574,D_800BEAC0,D_800BE9C0;
extern u32 D_8002AAE8[2];
Gfx *func_151D6778(Gfx*) __attribute__((noinline,noclone));
Gfx *func_151D6418(Gfx*,u32,u32,u32);
Gfx *func_151D5E90(Gfx*,u32,u32,u32);
Gfx *func_1501A680(Gfx*);
s32 allocate_memory(s32,s32,s32,s32);
'''
HARNESS=r'''
s32 D_800BE570,D_800BE9F0,D_800BE620,D_800BE624;u8 D_800BE574,D_800BEAC0,D_800BE9C0;u32 D_8002AAE8[2]={0x80700000u,0x80800000u};
struct Packet{u32 target,count,args[4];};struct Case{u32 initial[9],final[7],commands,words[20],packets;struct Packet calls[3];};
static const struct Case cases[]={CASES};
static Gfx output[512] __attribute__((aligned(8)));static const struct Case *current;static u32 packet;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static u32 canon(u32 value){u32 start=(u32)output;return value>=start&&value<=start+sizeof(output)?0x50000u+value-start:value;}
static void notify(u32 target,u32 count,u32 a,u32 b,u32 c,u32 d){
 const struct Packet *want;if(packet>=current->packets)quit(4);want=&current->calls[packet++];if(want->target!=target||want->count!=count||want->args[0]!=a||want->args[1]!=b||want->args[2]!=c||want->args[3]!=d)quit(5);
}
static void effects(u32 stage){
 u32 m=current->initial[8],view=current->initial[7];
 if(stage==1&&(m&1)){D_800BE620=1;D_800BE624=2;D_800BE9C0=view^1;}
 if(stage==2&&(m&2)){D_800BE570=(s32)0x80500000u;D_800BE620=7;D_800BE624=3;D_800BE9C0=view^1;D_800BE574=0;}
 if(stage==3&&(m&4)){D_800BE570=(s32)0x80600000u;D_800BE620=3;D_800BE624=1;}
 if(stage==4&&(m&8)){D_800BE570=(s32)0x80f00000u;D_800BE574=127;}
}
static Gfx *mark(Gfx *gfx,u32 stage,u32 value){u32 i,n=stage==4?1:2;effects(stage);for(i=0;i<n;i++){gfx[i].words.w0=0xfe000000u+stage*0x10000u+i;gfx[i].words.w1=value;}return gfx+n;}
s32 allocate_memory(s32 a,s32 b,s32 c,s32 d){notify(0x10003c40u,4,(u32)a,(u32)b,(u32)c,(u32)d);effects(1);return current->initial[6]?(s32)0x80400000u:0;}
Gfx *func_151D6418(Gfx *gfx,u32 a,u32 b,u32 c){notify(0x151d6418u,4,canon((u32)gfx),a,b,c);return mark(gfx,2,a);}
Gfx *func_151D5E90(Gfx *gfx,u32 a,u32 b,u32 c){notify(0x151d5e90u,4,canon((u32)gfx),a,b,c);return mark(gfx,3,a);}
Gfx *func_1501A680(Gfx *gfx){notify(0x1501a680u,1,canon((u32)gfx),0,0,0);return mark(gfx,4,0x13579bdfu);}
static void check(const struct Case *c,u32 typed){
 u32 i,values[7];Gfx *result;Gfx *(*volatile call)(Gfx*)=func_151D6778;current=c;packet=0;
 for(i=0;i<512;i++){output[i].words.w0=0xa5a50000u+i;output[i].words.w1=0x5a5a0000u+i;}
 D_800BE620=(s32)c->initial[0];D_800BE624=(s32)c->initial[1];D_800BE9F0=(s32)c->initial[2];D_800BE574=c->initial[3];D_800BEAC0=c->initial[4];D_800BE570=c->initial[5]?(s32)0x80300000u:0;D_800BE9C0=c->initial[7];
 result=typed?call(output):func_151D6778(output);if(result!=output+c->commands)quit(1);if(packet!=c->packets)quit(6);
 for(i=0;i<512;i++){u32 a=i<c->commands?c->words[2*i]:0xa5a50000u+i,b=i<c->commands?c->words[2*i+1]:0x5a5a0000u+i;if(output[i].words.w0!=a||output[i].words.w1!=b)quit(2);}
 values[0]=(u32)D_800BE620;values[1]=(u32)D_800BE624;values[2]=(u32)D_800BE570;values[3]=D_800BE574;values[4]=D_800BEAC0;values[5]=D_800BE9C0;values[6]=(u32)D_800BE9F0;
 for(i=0;i<7;i++)if(values[i]!=c->final[i])quit(3);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,t,count=0;if(sizeof(void*)!=4||sizeof(Gfx)!=8||sizeof(f32)!=4||sizeof(u32)!=4||((u32)output&7))quit(9);
 for(t=0;t<2;t++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],t);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def corpus():
 rows=[replace(c,phase=0) for c in g.cases() if not c.alias]
 rows +=[g.Case(width=w,height=h,capture=c,allocation=a,mutation=m) for w,h,c,a,m in itertools.product((-4095,-1,511,1024,4095),(-4095,-1,1,511,4095),(0,1),(0,1),(0,15))]
 return list(dict.fromkeys(rows))
def program():
 literal=lambda vs:'{'+','.join('0x%Xu'%g.U(v) for v in vs)+'}';rows=corpus();records=[]
 for c in rows:
  s,out=g.context(c);memory=g.fixture(c,s,out);registers=[0x12340000+i for i in range(32)];want,cursor,calls=g.reference(memory,(out,),registers,c,s);commands=(cursor-out)//8;assert 0<=commands<=10 and len(calls)<=3
  initial=(c.width,c.height,c.mode,c.alpha,c.disabled,c.capture,c.allocation,c.view,c.mutation);final=tuple(g.read(want,s[n]) if n not in ('D_800BE574','D_800BEAC0','D_800BE9C0') else want[s[n]] for n in ('D_800BE620','D_800BE624','D_800BE570','D_800BE574','D_800BEAC0','D_800BE9C0','D_800BE9F0'))
  words=[g.read(want,out+4*i) for i in range(commands*2)];packets=['{0x%Xu,%d,%s}'%(target,len(args),literal((*args,*([0]*(4-len(args)))))) for target,args in calls]
  records.append('{%s,%s,%d,%s,%d,{%s}}'%(literal(initial),literal(final),commands,literal(words),len(calls),','.join(packets)))
 return HARNESS.replace('CASES',',\n'.join(records)),len(rows)*2
def main():
 selected=body();driver,expected=program();pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(f32)==4','sizeof(Gfx)==8','(u32)&((Gfx*)0)->words.w0==0','(u32)&((Gfx*)0)->words.w1==4','G_IM_FMT_RGBA==0','G_IM_SIZ_16b==2','G_SC_NON_INTERLACE==0','(G_ZBUFFER|G_SHADE|G_CULL_BACK|G_LIGHTING|G_SHADING_SMOOTH)==0x00220405u','(G_TP_PERSP|G_TF_BILERP|G_TC_FILT|G_CD_MAGICSQ|G_AD_DISABLE|(15u<<G_MDSFT_BLENDMASK))==0x00082c3fu','(GBL_c1(G_BL_CLR_IN,G_BL_A_IN,G_BL_CLR_MEM,G_BL_A_MEM)|GBL_c2(G_BL_CLR_IN,G_BL_A_IN,G_BL_CLR_MEM,G_BL_A_MEM)|Z_CMP|Z_UPD|CVG_DST_FULL|ALPHA_CVG_SEL)==0x00552230u','(s32)0xffffffffu==-1']
 sdk=BASE.replace(' __attribute__((noinline,noclone))','')+'Gfx*(*checked)(Gfx*)=func_151D6778;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+x+')?1:0):break;}\n' for x in pins)+'}\n';ido=next(r for r in json.loads((p.O/'actual-target-before-commands.json').read_bytes()) if r[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')];results=[]
 for compiler,cmd,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+compiler+('-bad-layout' if bad else '');path=p.O/(label+'.c');path.write_bytes((sdk.replace('sizeof(Gfx)==8','sizeof(Gfx)==16') if bad else sdk).encode());r=p.subprocess.run(cmd+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/(label+'.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode!=0 if bad else r.returncode==0 and not r.stderr,(label,r.stderr[-1800:]);results.append(dict(compiler=compiler,bad_layout=bad,exit=r.returncode))
 controls={'disable_gate':selected.replace('D_800BEAC0 != 0','D_800BEAC0 == 0'),'allocation_size':selected.replace('* 2u, 1, 3, 1','* 4u, 1, 3, 1'),'capture_reload':selected.replace('D_800BE620, D_800BE570)','D_800BE620, capture)'),'view':selected.replace('D_8002AAE8[D_800BE9C0]','D_8002AAE8[0]'),'return':selected.replace('return gfx;','return gfx + 1;'),'filter':selected.replace('G_TF_BILERP','G_TF_POINT')};assert all(s!=selected for s in controls.values());runs=[]
 for label,source,opt,positive in [('positive-'+opt[1:],selected,opt,True) for opt in ('-O0','-O2','-O3')]+[('positive-lto',selected,'-O2',True)]+[(n,s,'-O2',False) for n,s in controls.items()]:
  target=p.O/('native-'+label+'-target.c');main=p.O/('native-'+label+'-driver.c');exe=p.O/('native-'+label+'.elf');target.write_bytes((BASE+source).encode());main.write_bytes((BASE+driver).encode());cmd=native_command(opt)+(['-flto'] if label=='positive-lto' else []);r=p.subprocess.run(cmd+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+label+'.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,(label,r.stderr[-1800:]);r=p.subprocess.run([str(exe)],capture_output=True)
  if positive:assert r.returncode==0 and struct.unpack('<I',r.stdout)[0]==expected,(label,r.returncode,r.stdout)
  else:assert r.returncode in range(1,7) and not r.stdout,(label,r.returncode)
  runs.append(dict(name=label,cases=expected if positive else 0,exit=r.returncode));print(json.dumps(runs[-1]),flush=True)
 out=dict(function=p.FN,SDK_pins=len(pins),SDK_results=results,raw_byte_exact=True,guard_rows=0,separate_target_and_driver_TUs=True,typed_direct_and_function_pointer_calls=True,full512_Gfx_output_canaries_cursor_helper_packets_and_terminal_globals=True,four_bounded_services_with_mutation_effects=True,allocation_wrap_and_failure_checked=True,native_signed_FP_dimensions_through4095_and_huge_only_before_FP=True,native_output_globals_disjoint_and_backed=True,aliases_and_FP_exceptions_not_claimed=True,positive_profiles=4,cases_per_profile=expected,native_executions=4*expected,negative_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
