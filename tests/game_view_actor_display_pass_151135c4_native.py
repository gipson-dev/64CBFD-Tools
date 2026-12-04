"""Two-TU native32 display pass with backed tables and full u16 actor range."""
from dataclasses import replace
import itertools,json,struct
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.tests import game_view_actor_display_pass_151135c4_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
BASE='''#include <ultra64.h>
typedef struct {u16 actor_index,parameter;} ViewDrawItem151135C4;
extern u8 D_800BE9C0,D_800D9E20,D_800D9E21,D_800D9BD0[32];
extern s32 D_800D9E10[2];extern u16 D_800DBEE8[2];extern u8 *D_800DBEF4;
extern ViewDrawItem151135C4 **D_80089240[2];extern Mtx **D_80089250[2];extern Mtx D_80089470;
Gfx *func_151135C4(Gfx*,s32,s16) __attribute__((noinline,noclone));
Gfx *func_151733D8(Gfx*,s32);Gfx *func_1515E544(Gfx*,s32,u8,u8,u8*);Gfx *func_151137D4();
#define VIEW_DRAW_ITEM_151135C4(view,byte_offset) ((ViewDrawItem151135C4 *)((u8 *)*D_80089240[(view)] + (byte_offset)))
'''
HARNESS=r'''
u8 D_800BE9C0,D_800D9E20,D_800D9E21,D_800D9BD0[32];s32 D_800D9E10[2];u16 D_800DBEE8[2];u8 *D_800DBEF4;
ViewDrawItem151135C4 **D_80089240[2];Mtx **D_80089250[2];Mtx D_80089470;
struct Packet{u32 target,count,args[6];};struct Case{u32 mode,view,count,page,pattern,mutation,real_setup;u32 final[10],commands,words[40],packets;struct Packet calls[10];};
static const struct Case cases[]={CASES};
static Gfx output[512] __attribute__((aligned(8)));
static u8 actors[2][65536u*0xa0u];static Mtx matrices[2][65536];
static ViewDrawItem151135C4 pairs[2][16],other[2][16],*roots[2];static Mtx *matrix_roots[2];
static const struct Case *current;static u32 packet,draw_ordinal;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static u32 canon(u32 v){u32 i,start=(u32)output;if(v>=start&&v<start+sizeof(output))return 0x50000u+v-start;
 start=(u32)D_800D9BD0;if(v>=start&&v<start+32)return 0x800d9bd0u+v-start;
 if(v==(u32)&D_80089470)return 0x80089470u;
 for(i=0;i<2;i++){start=(u32)actors[i];if(v>=start&&v<start+sizeof(actors[i]))return (i?0x80500000u:0x80300000u)+v-start;
 start=(u32)matrices[i];if(v>=start&&v<start+sizeof(matrices[i]))return 0x81000000u+i*0x10000u+v-start;}return v;}
static void notify(u32 target,u32 n,u32 a,u32 b,u32 c,u32 d,u32 e,u32 f){u32 i,args[6];const struct Packet *want;
 if(packet>=current->packets)quit(4);want=&current->calls[packet++];args[0]=a;args[1]=b;args[2]=c;args[3]=d;args[4]=e;args[5]=f;
 if(want->target!=target||want->count!=n)quit(5);for(i=0;i<6;i++)if(want->args[i]!=args[i])quit(5);}
static void effects(u32 stage){u32 m=current->mutation,v=current->view&65535u;
 if(stage==1)draw_ordinal=0;if(stage==3)draw_ordinal++;
 if(stage==1&&(m&1)){D_800BE9C0=current->page^1;D_800D9E20=0x19;D_800D9E21=0x7f;D_800D9E10[v]=(s32)0xabcdef01u;}
 if(stage==2&&(m&2)){D_800DBEE8[v]=3;D_800BE9C0=current->page^1;}if(stage==2&&(m&4))D_800DBEE8[v]=0;
 if(stage==3&&draw_ordinal==1){if(m&8)D_800DBEE8[v]=0;if(m&16)D_800DBEE8[v]=3;if(m&32){roots[v]=other[v];D_800BE9C0=current->page^1;}if(m&64)D_800DBEF4=actors[1];}}
static Gfx *mark(Gfx *gfx,u32 stage,u32 value){u32 i,n=stage==2?1:2;effects(stage);for(i=0;i<n;i++){gfx[i].words.w0=0xfe000000u+stage*0x10000u+i;gfx[i].words.w1=value;}return gfx+n;}
Gfx *func_151733D8(Gfx *gfx,s32 mode){notify(0x151733d8u,2,canon((u32)gfx),(u32)mode,0,0,0,0);if(current->real_setup)return gfx;return mark(gfx,1,(u32)mode);}
Gfx *func_1515E544(Gfx *gfx,s32 a,u8 b,u8 c,u8 *d){u32 address=canon((u32)d);notify(0x1515e544u,5,canon((u32)gfx),(u32)a,b,c,address,0);return mark(gfx,2,(u32)a+b+c+address);}
Gfx *func_151137D4(Gfx *gfx,u8 *record,Mtx *matrix,s32 view,s32 parameter,s32 flags){u32 r=canon((u32)record),m=canon((u32)matrix);notify(0x151137d4u,6,canon((u32)gfx),r,m,(u32)view,(u32)parameter,(u32)flags);return mark(gfx,3,r+m+(u32)view+(u32)parameter+(u32)flags);}
'''
HARNESS+=r'''
static void check(const struct Case *c,u32 indirect){u32 i,j,a,values[10];Gfx *result;Gfx *(*volatile call)(Gfx*,s32,s16)=func_151135C4;
 current=c;packet=draw_ordinal=0;for(i=0;i<512;i++){output[i].words.w0=0xa5a50000u+i;output[i].words.w1=0x5a5a0000u+i;}
 D_800BE9C0=c->page;D_800D9E20=0x87;D_800D9E21=0xe1;D_800DBEF4=actors[0];
 for(i=0;i<2;i++){D_800D9E10[i]=(s32)(0x13570000u+i);D_800DBEE8[i]=c->count;roots[i]=pairs[i];D_80089240[i]=&roots[i];matrix_roots[i]=matrices[i];D_80089250[i]=&matrix_roots[i];
  for(j=0;j<16;j++){a=c->pattern<4?(j*3+c->pattern)%64:((j&3)==0?0:(j&3)==1?1:(j&3)==2?0x7fff:0xffff);pairs[i][j].actor_index=a;pairs[i][j].parameter=((j+c->pattern)&3)==0?0:((j+c->pattern)&3)==1?1:((j+c->pattern)&3)==2?0x8000:0xffff;other[i][j].actor_index=(a+5)&65535u;other[i][j].parameter=0xa000u+j;}}
 result=indirect?call(output,(s32)c->mode,(s16)c->view):func_151135C4(output,(s32)c->mode,(s16)c->view);
 if(result!=output+c->commands)quit(1);if(packet!=c->packets)quit(6);
 for(i=0;i<512;i++){a=i<c->commands?c->words[2*i]:0xa5a50000u+i;j=i<c->commands?c->words[2*i+1]:0x5a5a0000u+i;if(output[i].words.w0!=a||canon(output[i].words.w1)!=j)quit(2);}
 values[0]=D_800DBEE8[0];values[1]=D_800DBEE8[1];values[2]=D_800BE9C0;values[3]=D_800D9E20;values[4]=D_800D9E21;values[5]=(u32)D_800D9E10[0];values[6]=(u32)D_800D9E10[1];values[7]=canon((u32)D_800DBEF4);values[8]=roots[0]==other[0];values[9]=roots[1]==other[1];
 for(i=0;i<10;i++)if(values[i]!=c->final[i])quit(3);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,t,count=0;if(sizeof(void*)!=4||sizeof(Gfx)!=8||sizeof(Mtx)!=64||sizeof(u16)!=2||((u32)output&7))quit(9);
 for(t=0;t<2;t++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],t);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);}
'''

def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def corpus():
 rows=[replace(c,phase=0) for c in g.cases() if not c.alias and g.H(c.view) in (0,1) and c.page<2 and c.mutation<128]
 rows.extend(g.Case(mode=mode,view=view,count=4,page=page,pattern=pattern,mutation=mutation,real_setup=real) for mode,view,page,pattern,mutation,real in itertools.product((0,1),(0,1),(0,1),(4,5),(0,32,64),(0,1)))
 return list(dict.fromkeys(rows))
def program():
 literal=lambda values:'{'+','.join('0x%Xu'%g.U(v) for v in values)+'}';rows=corpus();records=[]
 for c in rows:
  s,out=g.context(c);initial=g.fixture(c,s,out);want,cursor,calls=g.reference(initial,(out,c.mode,c.view),[0x12340000+i for i in range(32)],c,s);commands=(cursor-out)//8;assert 0<=commands<=20 and len(calls)<=10
  final=[g.read(want,s['D_800DBEE8']+2*v,2) for v in (0,1)]+[want[s[n]] for n in ('D_800BE9C0','D_800D9E20','D_800D9E21')]+[g.read(want,s['D_800D9E10']+4*v) for v in (0,1)]+[g.read(want,s['D_800DBEF4'])]
  for v in (0,1):
   cell=g.read(want,s['D_80089240']+4*v);final.append(int(g.read(want,cell)==g.read(initial,cell+4)))
  packets=['{0x%Xu,%d,%s}'%(target,len(args),literal((*args,*([0]*(6-len(args)))))) for target,args in calls]
  initial_values=(c.mode,c.view,c.count,c.page,c.pattern,c.mutation,c.real_setup);words=[g.read(want,out+4*i) for i in range(commands*2)]
  records.append('{'+','.join('0x%Xu'%g.U(v) for v in initial_values)+','+literal(final)+','+str(commands)+','+literal(words)+','+str(len(calls))+',{'+','.join(packets)+'}}')
 return HARNESS.replace('CASES',',\n'.join(records)),2*len(rows)

def main():
 selected=body();driver,expected=program()
 pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(s16)==2','sizeof(u16)==2','sizeof(Gfx)==8','sizeof(Mtx)==64','sizeof(ViewDrawItem151135C4)==4','(u32)&((ViewDrawItem151135C4*)0)->parameter==2','(u32)&((Gfx*)0)->words.w0==0','(u32)&((Gfx*)0)->words.w1==4','(G_TEXTURE_GEN|G_TEXTURE_GEN_LINEAR|G_LOD|0x00400000)==0x005c0000u','(G_LOD|G_CULL_FRONT|0x00400000)==0x00500200u','G_LIGHTING==0x20000u','(G_MTX_MODELVIEW|G_MTX_LOAD|G_MTX_NOPUSH)==2','(s16)0xffffu==-1']
 sdk=BASE.replace(' __attribute__((noinline,noclone))','')+'Gfx*(*checked)(Gfx*,s32,s16)=func_151135C4;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+x+')?1:0):break;}\n' for x in pins)+'}\n'
 ido=next(r for r in json.loads((p.O/'actual-target-before-commands.json').read_bytes()) if r[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')];sdk_runs=[]
 for compiler,cmd,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+compiler+('-bad-layout' if bad else '');path=p.O/(label+'.c');path.write_bytes((sdk.replace('sizeof(Gfx)==8','sizeof(Gfx)==16') if bad else sdk).encode());r=p.subprocess.run(cmd+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/(label+'.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode!=0 if bad else r.returncode==0 and not r.stderr,(label,r.stderr[-1800:]);sdk_runs.append(dict(compiler=compiler,bad_layout=bad,exit=r.returncode))
 controls={'mode_flags':selected.replace('flags = 16;','flags = 0;'),'actor_stride':selected.replace('* 0xA0','* 0x9C'),'matrix_page':selected.replace('D_80089250[D_800BE9C0]','D_80089250[0]'),'loop_bound':selected.replace('index < D_800DBEE8[view]','index <= D_800DBEE8[view]'),'returned_cursor':selected.replace('return gfx;','return gfx + 1;'),'lighting':selected.replace('G_LIGHTING','G_FOG')}
 assert all(s!=selected for s in controls.values());runs=[]
 profiles=[('positive-'+opt[1:],selected,opt,True) for opt in ('-O0','-O2','-O3')]+[('positive-lto',selected,'-O2',True)]+[(name,source,'-O2',False) for name,source in controls.items()]
 for label,source,opt,positive in profiles:
  target=p.O/('native-'+label+'-target.c');main=p.O/('native-'+label+'-driver.c');exe=p.O/('native-'+label+'.elf');target.write_bytes((BASE+source).encode());main.write_bytes((BASE+driver).encode());cmd=native_command(opt)+(['-flto'] if label=='positive-lto' else []);r=p.subprocess.run(cmd+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+label+'.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,(label,r.stderr[-1800:]);r=p.subprocess.run([str(exe)],capture_output=True)
  if positive:assert r.returncode==0 and struct.unpack('<I',r.stdout)[0]==expected,(label,r.returncode,r.stdout)
  else:assert r.returncode in range(1,7) and not r.stdout,(label,r.returncode)
  runs.append(dict(name=label,cases=expected if positive else 0,exit=r.returncode));print(json.dumps(runs[-1]),flush=True)
 out=dict(function=p.FN,SDK_pins=len(pins),SDK_results=sdk_runs,raw_byte_exact=False,guard_rows=9,separate_target_and_driver_TUs=True,typed_direct_and_function_pointer_calls=True,full512_Gfx_output_canaries_cursor_helper_packets_and_terminal_globals=True,three_bounded_services_and_identity_setup_variant=True,native_full_u16_actor_indices_backed=True,native_views_0_1_pages_0_1_only=True,native_output_globals_tables_disjoint_and_backed=True,aliases_private_stack_and_full_helper_rendering_not_claimed=True,positive_profiles=4,cases_per_profile=expected,native_executions=4*expected,negative_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
