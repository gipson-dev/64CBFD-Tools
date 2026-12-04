"""Two-TU native32 qualification with backed view matrices and full output canaries."""
import itertools,json,struct
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.tests import game_view_coefficient_commands_1515d6d0_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
BASE='''#include <ultra64.h>
extern s32 D_800BE628,D_800DCD10[4];extern u8 D_800BE9C0;
Gfx *func_1515D6D0(Gfx*,s32) __attribute__((noinline,noclone));
void func_1515EF74(u8*);
'''
HARNESS=r'''
s32 D_800BE628,D_800DCD10[4];u8 D_800BE9C0;
struct Case{u32 view,page,mutation,coef[4],words[28];};
static const struct Case cases[]={CASES};
static Gfx output[512] __attribute__((aligned(8)));static Mtx matrices[2][6];
static const struct Case *current;static u32 calls;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
void func_1515EF74(u8 *address){u32 i;u8 *want=(u8*)matrices+current->view*0x180u+current->page*64u+256u;
 if(address!=want)quit(3);if(address[0]!=0x5a||address[63]!=0x5a)quit(4);calls++;
 for(i=0;i<4;i++)D_800DCD10[i]=(s32)current->coef[i];
 if(current->mutation){D_800BE628=(s32)((u8*)matrices+128);D_800BE9C0=current->page^255u;}
 __asm__ volatile(""::"a"(0xdeadbeefu):"memory");}
static void check(const struct Case *c,u32 indirect){u32 i;Gfx *result;Gfx *(*volatile target)(Gfx*,s32)=func_1515D6D0;
 current=c;calls=0;for(i=0;i<sizeof(matrices);i++)((u8*)matrices)[i]=0x5a;
 for(i=0;i<512;i++){output[i].words.w0=0xa5a50000u+i;output[i].words.w1=0x5a5a0000u+i;}
 D_800BE628=(s32)matrices;D_800BE9C0=c->page;for(i=0;i<4;i++)D_800DCD10[i]=(s32)(0x12345678u+i);
 result=indirect?target(output,(s32)c->view):func_1515D6D0(output,(s32)c->view);
 if(result!=output+14)quit(1);if(calls!=1)quit(5);
 for(i=0;i<512;i++)if(output[i].words.w0!=(i<14?c->words[2*i]:0xa5a50000u+i)||output[i].words.w1!=(i<14?c->words[2*i+1]:0x5a5a0000u+i))quit(2);
 for(i=0;i<4;i++)if((u32)D_800DCD10[i]!=c->coef[i])quit(6);
 if((u32)D_800BE628!=(u32)matrices+(c->mutation?128u:0u)||D_800BE9C0!=(c->mutation?c->page^255u:c->page))quit(6);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,t,count=0;
 if(sizeof(void*)!=4||sizeof(Gfx)!=8||sizeof(s32)!=4||((u32)output&7))quit(9);
 for(t=0;t<2;t++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],t);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);}
'''
def body():
 b=p.BODY.replace('s32 func_1515D6D0(s32 commands_address, s32 view)','Gfx *func_1515D6D0(Gfx *gfx, s32 view)').replace('    Gfx *gfx = (Gfx *)commands_address;\n','').replace('return (s32)gfx;','return gfx;')
 assert p.recover(b).encode()==(p.O/'selected-source.c').read_bytes();return b
def program():
 seed=0x12345678;patterns=list(g.PATTERNS)
 for _ in range(32):
  row=[]
  for i in range(4):seed=(seed*1664525+1013904223)&0xffffffff;row.append(seed)
  patterns.append(tuple(row))
 g.PATTERNS=tuple(patterns);records=[];literal=lambda a:'{'+','.join('0x%Xu'%g.U(v) for v in a)+'}'
 for view,page,pattern,mutation in itertools.product((0,1),(0,1),range(len(patterns)),(0,1)):
  c=g.Case(view=view,page=page,pattern=pattern,mutation=mutation);s,out=g.context(c);initial=g.fixture(c,s,out)
  want,cursor,calls=g.reference(initial,c,s,out,0x12345678);assert cursor==out+112 and len(calls)==1
  words=[g.read(want,out+4*i) for i in range(28)]
  records.append('{'+','.join(map(str,(view,page,mutation)))+','+literal(patterns[pattern])+','+literal(words)+'}')
 return HARNESS.replace('CASES',',\n'.join(records)),2*len(records)
def main():
 selected=body();driver,expected=program();controls={
  'returned-cursor':selected.replace('return gfx;','return gfx + 1;'),
  'light-count':selected.replace('gSPNumLights(gfx++, 0)','gSPNumLights(gfx++, 1)'),
  'lighting':selected.replace('G_LIGHTING','G_FOG'),
  'high-half':selected.replace('(u32)(D_800DCD10[0] >> 16) << 16','(u32)(D_800DCD10[0] >> 15) << 16'),
  'low-half-mask':selected.replace('D_800DCD10[1] & 0xFFFF','D_800DCD10[1] & 0x7FFF'),
  'view-stride':selected.replace('* 0x180U','* 0x100U'),
  'page-stride':selected.replace('* 0x40U','* 0x20U')}
 assert all(b!=selected for b in controls.values());runs=[]
 profiles=[('positive-'+opt[1:],selected,opt,True) for opt in ('-O0','-O2','-O3')]+[('positive-lto',selected,'-O2',True)]+[(n,b,'-O2',False) for n,b in controls.items()]
 for label,source,opt,positive in profiles:
  target=p.O/('native-'+label+'-target.c');main=p.O/('native-'+label+'-driver.c');exe=p.O/('native-'+label+'.elf')
  assert not exe.exists();target.write_bytes((BASE+source).encode());main.write_bytes((BASE+driver).encode())
  cmd=native_command(opt)+(['-flto'] if label=='positive-lto' else [])
  q=p.subprocess.run(cmd+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True)
  (p.O/('native-'+label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,(label,q.stderr[-2000:])
  q=p.subprocess.run([str(exe)],capture_output=True)
  if positive:assert q.returncode==0 and len(q.stdout)==4 and struct.unpack('<I',q.stdout)[0]==expected,(label,q.returncode,q.stdout)
  else:assert q.returncode in range(1,7) and not q.stdout,(label,q.returncode,q.stdout)
  runs.append(dict(name=label,executions=expected if positive else 0,exit=q.returncode));print(json.dumps(runs[-1]),flush=True)
 report=dict(function=p.FN,separate_target_and_driver_TUs=True,typed_direct_and_volatile_function_pointer_calls=True,UBSan_trapping_all_profiles=True,fully_backed_matrix_view_page_addresses=True,all512_Gfx_canaries_cursor_helper_packet_and_terminal_globals=True,native_disjoint_objects_and_views_pages_0_1_only=True,guest_stack_aliases_and_actual_FP_helper_hardware_not_claimed=True,positive_profiles=4,cases_per_profile=expected,native_executions=4*expected,effective_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
