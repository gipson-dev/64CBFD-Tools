"""SDK32 marker body, all legal buffer aliases and full retained pixel extents."""
import struct,subprocess
from tools.experiments import game_framebuffer_marker_15040d9c_compile as q
from tools.tests import game_framebuffer_marker_15040d9c_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
N=160000
def main():
 cases=list(g.corpus(native=True));assert len(cases)==336;blob=bytearray()
 for c in cases:
  after,writes=g.reference(g.fixture(c),c);patches=sorted({at:g.read(after,at,2) for at,_ in writes}.items());assert len(patches)<=192
  assert all(any(base<=at<base+2*N for base in g.BASES) and not at&1 for at,_ in patches)
  blob.extend(struct.pack('<8I',c.a,c.b,c.scratch,c.selector,c.width,c.column,c.seed,len(patches)))
  for i in range(192):blob.extend(struct.pack('<2I',*(patches[i] if i<len(patches) else (0,0))))
 rows=q.O/'native-rows.bin';rows.write_bytes(blob);asm=q.O/'native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+rows.relative_to(q.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 (q.O/'native-view.h').write_text('#include <ultra64.h>\nextern s32 D_8002AAE8[2],D_800BE620,D_800BE9C4;\nextern u8 D_800BE9C0;\nvoid func_15040D9C(u32);\n')
 fixture=r'''#include "native-view.h"
struct Patch{u32 address,value;};struct Row{u32 a,b,scratch,selector,width,column,seed,count;struct Patch patches[192];};
extern const struct Row fixture_rows[];
struct Buffer{u16 before[4],pixels[160000],after[4];};static struct Buffer buffers[3];static const u32 bases[]={0x400000,0x600000,0x800000};
s32 D_8002AAE8[2],D_800BE620,D_800BE9C4;u8 D_800BE9C0;
static u16 pattern(u32 address,u32 seed){u32 a=(address*29u+seed*11u+90u)&255u,b=((address+1)*29u+seed*11u+90u)&255u;return(u16)((a<<8)|b);}
static u16 guard(u32 b,u32 i,u32 seed){return(u16)(0xa55au+b*13u+i*17u+seed);}
static int fail(u32 row,u32 b,u32 i,u32 actual,u32 expected){u32 out[]={row,b,i,actual,expected};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");return 20;}
int run_fixture(void){u32 row,b,i,k,at;const struct Row*c;u16 expected;
 if(sizeof(void*)!=4||sizeof(s32)!=4||sizeof(u32)!=4||sizeof(u16)!=2||sizeof(struct Row)!=1568||sizeof(struct Buffer)!=320016||__builtin_offsetof(struct Buffer,pixels)!=8)return 30;
 for(row=0;row<@@COUNT@@;row++){c=&fixture_rows[row];
  for(b=0;b<3;b++){for(i=0;i<4;i++){buffers[b].before[i]=guard(b,i,c->seed);buffers[b].after[i]=guard(b,i+4,c->seed);}for(i=0;i<160000;i++)buffers[b].pixels[i]=pattern(bases[b]+i*2,c->seed);}
  D_8002AAE8[0]=(s32)buffers[c->a].pixels;D_8002AAE8[1]=(s32)buffers[c->b].pixels;D_800BE620=(s32)c->width;D_800BE9C4=(s32)buffers[c->scratch].pixels;D_800BE9C0=(u8)c->selector;
  func_15040D9C(c->column);
  if(D_8002AAE8[0]!=(s32)buffers[c->a].pixels||D_8002AAE8[1]!=(s32)buffers[c->b].pixels||(u32)D_800BE620!=c->width||D_800BE9C4!=(s32)buffers[c->scratch].pixels||D_800BE9C0!=c->selector)return 21;
  k=0;for(b=0;b<3;b++){for(i=0;i<4;i++)if(buffers[b].before[i]!=guard(b,i,c->seed)||buffers[b].after[i]!=guard(b,i+4,c->seed))return 22;
   for(i=0;i<160000;i++){at=bases[b]+i*2;expected=pattern(at,c->seed);if(k<c->count&&c->patches[k].address==at){expected=(u16)c->patches[k].value;k++;}if(buffers[b].pixels[i]!=expected)return fail(row,b,i,buffers[b].pixels[i],expected);}
  }if(k!=c->count)return 23;
 }return 0;}
__attribute__((naked,noreturn))void _start(void){__asm__ volatile("andl $-16,%esp\n\tcall run_fixture\n\tmovl %eax,%ebx\n\tmovl $1,%eax\n\tint $0x80");}
'''.replace('@@COUNT@@',str(len(cases)))
 harness=q.O/'native-fixture.c';harness.write_text(fixture);hobj=q.O/'native-fixture.o';q.run(native_command('-O2')+['-fstrict-aliasing','-c','-o',str(hobj),str(harness)],q.R,'native-fixture-compile.log')
 text=(q.O/'selected-source.c').read_text();a=text.index('/* Preserve the carried');b=text.index('\n}\n',a)+3;body=text[a:b];line='            cursor[column + index + (u32)D_800BE620 * (row + 225) + 200] = 0xF800;\n';assert body.count(line)==2
 controls={
  'wrong-initial-buffer':body.replace('[!D_800BE9C0]','[D_800BE9C0]'),
  'wrong-current-buffer':body.replace('[D_800BE9C0]','[!D_800BE9C0]'),
  'wrong-scratch-base':body.replace('cursor = (u16 *)D_800BE9C4;','cursor = (u16 *)D_8002AAE8[0];'),
  'lost-carried-cursor':body.replace('        for (index = 0; index < 8; index++) {','        for (index = 0; index < 8; index++) {\n            cursor = (u16 *)D_8002AAE8[!D_800BE9C0];'),
  'missing-first-store':body.replace(line,'',1),
  'missing-current-store':body.replace('            cursor = (u16 *)D_8002AAE8[D_800BE9C0];\n'+line,'            cursor = (u16 *)D_8002AAE8[D_800BE9C0];\n'),
  'missing-scratch-clear':body.replace('            cursor[column + index + (u32)D_800BE620 * (row + 225) + 200] = 0;\n',''),
  'wrong-color':body.replace('0xF800','0x07C0'),
  'wrong-row':body.replace('row + 225','row + 224'),
  'wrong-column':body.replace('+ 200]','+ 201]')}
 assert len(controls)==10 and all(v!=body for v in controls.values());results=[]
 for opt,label,code in [(opt,'selected',body) for opt in ('O0','O2','O3')]+[('O2',k,v) for k,v in controls.items()]:
  source=q.O/('native-'+label+'-'+opt+'.c');source.write_text('#include "native-view.h"\n'+code);binary=source.with_suffix('');q.run(native_command('-'+opt)+['-fstrict-aliasing','-Wl,-e,_start','-o',str(binary),str(source),str(hobj),str(asm)],q.R,binary.name+'-compile.log');p=subprocess.run([str(binary)],capture_output=True,timeout=45)
  assert p.returncode==(0 if label=='selected' else 20),(label,opt,p.returncode,p.stdout.hex(),p.stderr);results.append(dict(label=label,profile=opt,exit=p.returncode));print(label,opt,p.returncode,flush=True)
 return q.report('native-screen',dict(function=q.FN,cases=len(cases),executions=len(cases)*3,profiles=['O0','O2','O3'],negative_controls=len(controls),results=results,separate_translation_units=True,fixture_profile='O2',strict_aliasing=True,trapping_UBSan=True,canonical_global_widths_and_SDK32_asserted=True,legal_buffer_alias_and_selector_combinations=54,full_buffer_pixels_per_case=480000,all_retained_pixels_guards_and_globals_checked=True,expected_patches_from_independent_guest_reference=True,guest_only_global_overlap_cases_excluded_from_portable_C_claims=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
