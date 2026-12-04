"""Typed native32 framebuffer: explicit endian pixels, full guards, separate ABI TU."""
import json,struct
from dataclasses import replace
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests import game_vertex_colour_blend_151739b0_semantics as g
from tools.tests import game_vertex_colour_blend_151739b0_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
SIZE=3800
PROBE=sdk.PROTO+'void invoke_blend(s32 a,s32 b,s32 c,s32 d,s32 e){func_151739B0(a,b,c,d,e);}'+'\n'
DRIVER='\nu8 *D_800B0DF0,*D_800B0E10,*D_800B0E34,*D_800BE510,*D_800DBEF4;\nVertexColourGroup1A0E60 **D_800B0E30;\nu8 ***D_800BE520;u16 *D_800BE524;u8 D_800BE9C0;\nstatic VertexColourGroup1A0E60 groups[2][4],*group_table[2];\nstatic u8 current[2][4][12],overrides[2][4][12],*override_records[2][4],**override_table[2],base[512],flags[64],counts[16];\nstatic u16 indices[2][4][4],offsets[2];\nstatic ActorColourLayout1A0E60 actors[2];\nstatic u8 vertices[5][288];\nextern const u8 fixture_data[],fixture_end[];\nvoid invoke_blend(s32,s32,s32,s32,s32);\nstatic u32 be32(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}\nstatic u16 be16(const u8*p){return (u16)(((u16)p[0]<<8)|p[1]);}\nstatic s32 fail(u32 n,u32 why){u32 msg[2];msg[0]=n;msg[1]=why;__asm__ volatile("int $0x80"::"a"(4),"b"(2),"c"(msg),"d"(8):"memory");return (s32)why;}\ns32 run_cases(void){const u8*row=fixture_data;u32 n=0,s,r,e,i,v;\n if(((u32)fixture_end-(u32)fixture_data)%3800)return 9;\n while(row<fixture_end){\n  for(s=0;s<2;s++){\n   group_table[s]=groups[s];override_table[s]=override_records[s];offsets[s]=be16(row+916+2*s);\n   for(v=0;v<2;v++)actors[s].vertices[v]=vertices[1+s*2+v]+16;\n   for(r=0;r<4;r++){\n    groups[s][r].colours=current[s][r];groups[s][r].indices=indices[s][r];groups[s][r].count=(s32)be32(row+36+(s*4+r)*4);\n    override_records[s][r]=overrides[s][r];\n    for(e=0;e<12;e++){current[s][r][e]=row[68+(s*4+r)*12+e];overrides[s][r][e]=row[228+(s*4+r)*12+e];}\n    for(e=0;e<4;e++)indices[s][r][e]=be16(row+164+(s*4+r)*8+2*e);\n   }\n  }\n  for(i=0;i<512;i++)base[i]=row[324+i];for(i=0;i<64;i++)flags[i]=row[836+i];for(i=0;i<16;i++)counts[i]=row[900+i];\n  for(v=0;v<5;v++)for(i=0;i<288;i++)vertices[v][i]=row[920+v*288+i];\n  D_800B0DF0=flags;D_800B0E10=vertices[0]+16;D_800B0E34=counts;D_800BE510=base;D_800B0E30=group_table;D_800BE520=override_table;D_800BE524=offsets;D_800DBEF4=(u8*)actors;D_800BE9C0=(u8)be32(row+20);\n  invoke_blend((s32)be32(row),(s32)be32(row+4),(s32)be32(row+8),(s32)be32(row+12),(s32)be32(row+16));\n  for(v=0;v<5;v++)for(i=0;i<288;i++)if(vertices[v][i]!=row[2360+v*288+i])return fail(n,1);\n  for(s=0;s<2;s++){\n   if(group_table[s]!=groups[s]||override_table[s]!=override_records[s]||offsets[s]!=be16(row+916+2*s))return fail(n,2);\n   for(v=0;v<2;v++)if(actors[s].vertices[v]!=vertices[1+s*2+v]+16)return fail(n,2);\n   for(r=0;r<4;r++){\n    if(groups[s][r].colours!=current[s][r]||groups[s][r].indices!=indices[s][r]||(u32)groups[s][r].count!=be32(row+36+(s*4+r)*4)||override_records[s][r]!=overrides[s][r])return fail(n,2);\n    for(e=0;e<12;e++)if(current[s][r][e]!=row[68+(s*4+r)*12+e]||overrides[s][r][e]!=row[228+(s*4+r)*12+e])return fail(n,3);\n    for(e=0;e<4;e++)if(indices[s][r][e]!=be16(row+164+(s*4+r)*8+2*e))return fail(n,3);\n   }\n  }\n  for(i=0;i<512;i++)if(base[i]!=row[324+i])return fail(n,3);for(i=0;i<64;i++)if(flags[i]!=row[836+i])return fail(n,3);for(i=0;i<16;i++)if(counts[i]!=row[900+i])return fail(n,3);\n  if(D_800B0DF0!=flags||D_800B0E10!=vertices[0]+16||D_800B0E34!=counts||D_800BE510!=base||D_800B0E30!=group_table||D_800BE520!=override_table||D_800BE524!=offsets||D_800DBEF4!=(u8*)actors||D_800BE9C0!=(u8)be32(row+20))return fail(n,4);\n  row+=3800;n++;\n }return 0;\n}\n'
def cases():
 for c in g.cases():
  if -32768<=c.weight<=32767:yield c
 for weight,mode,flags,group,actor,view in g.itertools.product((-32768,32767),(0,1,2),(3,4),(0,1),(0,1),(0,1)):
  yield g.Case(weight=weight,mode=mode,flags=flags,set=group,actor=actor,view=view,seed=5)
 for count,selector in ((1,1),(3,3)):
  yield g.Case(count=count,selector=selector,weight=256,seed=3)
def fixture_rows():
 corpus=list(cases());chunks=[]
 for c in corpus:
  m=g.fixture(c);expected,_=g.reference(m,c)
  fields=[c.set,c.mode,c.weight,c.selector,c.actor,c.view,c.flags,c.count,c.seed]
  data=struct.pack('>9I',*(g.U(v) for v in fields))
  data+=struct.pack('>8I',*(g.read(m,g.GROUPS+s*48+r*12+8) for s in range(2) for r in range(4)))
  for base,n in ((g.CURRENT,96),(g.INDEX,64),(g.OV_DATA,96),(g.BASE,512),(g.FLAGS,64),(g.COUNTS,16),(g.OFFSETS,4)):data+=bytes(m[base+i] for i in range(n))
  bases=[g.GLOBAL]+[g.vertex_base(s,v) for s in range(2) for v in range(2)]
  for memory in (m,expected):
   for base in bases:data+=bytes(memory[base-16+i] for i in range(288))
  assert len(data)==SIZE;chunks.append(data)
 path=p.O/'native-fixtures.bin';data=b''.join(chunks)
 if path.exists():assert path.read_bytes()==data
 else:path.write_bytes(data)
 (p.O/'native-case-map.json').write_bytes((json.dumps([vars(c) for c in corpus],indent=2)+'\n').encode());return path,corpus
def assembly(data,label):
 path=p.O/(label+'.S');path.write_bytes(('.section .rodata\n.balign 4\n.globl fixture_data\nfixture_data:\n.incbin "'+data.relative_to(p.R).as_posix()+'"\n.globl fixture_end\nfixture_end:\n.text\n.globl _start\n_start:\n andl $-16,%esp\n call run_cases\n movl %eax,%ebx\n movl $1,%eax\n int $0x80\n.section .note.GNU-stack,"",@progbits\n').encode());return path
def command(opt):return native_command(opt)+['-fstrict-aliasing','-fno-builtin']
def execute(label,body,asm,opt='-O2',negative=False):
 src=p.O/(label+'.c');src.write_bytes((sdk.HEADER+body+PROBE+DRIVER).encode());binary=p.O/label
 q=p.subprocess.run(command(opt)+[str(src),str(asm),'-o',str(binary)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-3000:])
 q=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);(p.O/(label+'-run.bin')).write_bytes(q.stdout+q.stderr);assert q.returncode!=0 if negative else q.returncode==0,(label,q.returncode,q.stdout,q.stderr);return dict(label=label,exit=q.returncode)
def main():
 data,corpus=fixture_rows();asm=assembly(data,'native-rows');body=sdk.body();rows=[execute('native-'+opt[1:],body,asm,opt) for opt in ('-O0','-O2','-O3')]
 paths=[]
 for name,text in [('target',sdk.HEADER+body),('probe',sdk.HEADER+PROBE),('driver',sdk.HEADER+DRIVER)]:
  path=p.O/('native-lto-'+name+'.c');path.write_bytes(text.encode());paths.append(str(path))
 q=p.subprocess.run(command('-O3')+['-flto',*paths,str(asm),'-o',str(p.O/'native-lto')],cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr[-3000:]
 q=p.subprocess.run([str(p.O/'native-lto')],cwd=p.R,capture_output=True);(p.O/'native-lto-run.bin').write_bytes(q.stdout+q.stderr);assert q.returncode==0,(q.returncode,q.stdout,q.stderr)
 controls=[]
 for label,old,new in [('weight_shift','* weight >> 8','* weight >> 7'),('RGB_alpha','vertex[14]','vertex[15]'),('override_flag','D_800B0DF0[0x21] & 4','D_800B0DF0[0x21] & 8'),('selector_boundary','selector >= count','selector > count'),('mode_gate','mode == 1 &&','mode != 0 &&'),('count_sign','group->count > 0','(u32)group->count > 0')]:
  assert old in body;controls.append(execute('native-control-'+label,body.replace(old,new),asm,negative=True))
 bad=p.O/'native-wrong-arity.c';bad.write_bytes((sdk.HEADER+sdk.PROTO+'void(*wrong)(s32,s32,s32,s32)=func_151739B0;\n').encode());q=p.subprocess.run(command('-O2')+['-c',str(bad),'-o',str(bad.with_suffix('.o'))],cwd=p.R,capture_output=True,text=True);(p.O/'native-wrong-arity.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'incompatible' in q.stderr
 report=dict(function=p.FN,cases_per_profile=len(corpus),native_executions=3*len(corpus),separate_TU_LTO_cases=len(corpus),results=rows,semantic_runtime_controls=controls,typed_colour_groups_indices_actors_and_disjoint_pixel_arrays=True,strict_aliasing_and_trapping_UBSan=True,five_word_void_ABI=True,explicit_endian_colour_index_count_and_expected_full_RGBA_data=True,all1440_output_bytes_including_front_back_guards_checked=True,all_input_groups_indices_colours_globals_unchanged=True,native_weight_domain_bounded_to_signed16_no_signed_multiply_overflow=True,arbitrary_wrapped32_weights_guest_only=True,incompatible_aliases_guest_only=True,wrong_arity_rejected=True,original_full_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
