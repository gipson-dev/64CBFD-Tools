"""Native32 valid-stream semantics; the original uninitialized home is guest-only."""
import json,struct
from tools.experiments import game_mesh_vertex_groups_151194d4_match as p
from tools.tests import game_mesh_vertex_groups_151194d4_guest as g
from tools.tests import game_mesh_vertex_groups_151194d4_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
PREFIX='#include <ultra64.h>\n'+sdk.VIEW+'void invoke_mesh(u8*,s16*,s32,s32);\n'
def protocol(c):
 ready=False;base=0
 for op,word in g.command_rows(c):
  if op==1:ready=True;base=(word&0xffffff)>>4
  elif op==5:
   assert ready,'Triangle before vertex command is outside native C input contract'
   assert all(base+((word>>(8*i))&255)//10<6 for i in range(3))
def vertex(m,a):
 return struct.pack('<3hH2h4B',*[g.H(g.read(m,a+2*i,2)) for i in range(3)],g.read(m,a+6,2),
  g.H(g.read(m,a+8,2)),g.H(g.read(m,a+10,2)),*[m[a+12+i] for i in range(4)])
def main():
 corpus=[c for c in g.cases() if c.alias==0];rows=bytearray()
 try:protocol(g.Case(alias=3))
 except AssertionError:pass
 else:raise AssertionError('Native malformed-stream control was ineffective')
 for c in corpus:
  protocol(c);initial=g.fixture(c);end,calls,stores,entries=g.reference(initial,c);cmds=g.command_rows(c)
  rows.extend(struct.pack('<8I',c.pattern,g.U(c.threshold),g.U(c.group),c.position,c.seed,len(cmds),0,0))
  for m in (initial,end):
   for i in range(6):rows.extend(vertex(m,g.VERTS+16*i))
  rows.extend(struct.pack('<3hH',*[g.H(g.read(initial,g.POSITION+2*i,2)) for i in range(3)],0))
  for i in range(8):rows.extend(struct.pack('<2I',*cmds[i]) if i<len(cmds) else bytes(8))
 assert len(rows)==296*len(corpus)
 binary=p.O/'native-rows.bin';binary.write_bytes(rows)
 assembly=p.O/'native-rows.S';assembly.write_text('.section .rodata\n.balign 8\n.global fixture_rows\nfixture_rows:\n.incbin "'+binary.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
 harness=r'''
typedef struct {u32 pattern,threshold,group,position,seed,count,pad[2];Vtx initial[6],expected[6];s16 point[3];u16 pad2;u32 commands[8][2];} Row;
typedef char row296[sizeof(Row)==296?1:-1];extern const Row fixture_rows[ROWCOUNT];
static MeshView151194D4 mesh;static Vtx vertices[6];static Gfx commands[8];static s16 point[3];
static s32 run(void){for(u32 k=0;k<ROWCOUNT;k++){const Row*r=&fixture_rows[k];
 for(u32 i=0;i<sizeof(mesh);i++)((u8*)&mesh)[i]=(u8)(i*29+r->seed*11+0x5a);
 for(u32 i=0;i<6;i++)vertices[i]=r->initial[i];for(u32 i=0;i<3;i++)point[i]=r->point[i];
 for(u32 i=0;i<8;i++){commands[i].words.w0=0;commands[i].words.w1=r->commands[i][1];((u8*)&commands[i])[0]=(u8)r->commands[i][0];}
 mesh.commands=commands;mesh.vertices=vertices;mesh.count=6;
 u8 before_mesh[160],before_commands[64];for(u32 i=0;i<160;i++)before_mesh[i]=((u8*)&mesh)[i];
 for(u32 i=0;i<64;i++)before_commands[i]=((u8*)commands)[i];
 s16*position=r->position<3?vertices[(u32[]){0,2,5}[r->position]].v.ob:point;
 invoke_mesh((u8*)&mesh,position,(s32)r->threshold,(s32)r->group);
 for(u32 i=0;i<sizeof(vertices);i++)if(((u8*)vertices)[i]!=((const u8*)r->expected)[i])return 42;
 for(u32 i=0;i<160;i++)if(((u8*)&mesh)[i]!=before_mesh[i])return 42;
 for(u32 i=0;i<64;i++)if(((u8*)commands)[i]!=before_commands[i])return 42;
 for(u32 i=0;i<3;i++)if(point[i]!=r->point[i])return 42;
 }return 0;}
static void quit(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
__attribute__((force_align_arg_pointer))void _start(void){quit(run());}
'''.replace('ROWCOUNT',str(len(corpus)))
 body=sdk.body();wrapper='\nvoid invoke_mesh(u8*m,s16*p,s32 t,s32 g){func_151194D4(m,p,t,g);}\n'
 # Preserve this one expected diagnostic. Fixture construction proves the
 # command precondition; never initialize the production local to hide it.
 flags=['-fstrict-aliasing','-fno-builtin','-Wno-error=maybe-uninitialized']
 def build(text,label,opt='-O2',extra=(),sources=()):
  source=p.O/(label+'.c');source.write_text(text);exe=p.O/label
  args=native_command(opt)+flags+list(extra)+[str(source),*[str(s) for s in sources],str(assembly),'-o',str(exe)]
  q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-build.log')).write_text(q.stdout+q.stderr)
  assert q.returncode==0,(label,q.stderr[-3000:])
  warnings=[line for line in q.stderr.splitlines() if 'warning:' in line]
  assert all('vertex_base' in line and 'uninitialized' in line and 'maybe-uninitialized' in line for line in warnings),(label,warnings)
  q=p.subprocess.run([str(exe)],cwd=p.R,capture_output=True,text=True);return q.returncode,args,warnings
 profiles=[]
 for opt in ('-O0','-O2','-O3'):
  rc,args,warnings=build(PREFIX+body+wrapper+harness,'native-'+opt[1:],opt);assert rc==0,(opt,rc)
  profiles.append(dict(profile=opt,cases=len(corpus),exit=rc,command=args,expected_protocol_warnings=warnings))
 controls=[]
 for name,old,new in [('index_scale','/ 10U','/ 11U'),('base_shift','>> 4','>> 5'),
  ('x_coordinate','vertex->v.ob[0] == position[0]','vertex->v.ob[0] == position[1]'),
  ('group_field','vertex->v.flag = (u16)group;','vertex->v.tc[0] = (s16)group;'),
  ('no_recursion','func_151194D4(mesh, vertex->v.ob, squared_threshold, group);',';')]:
  assert old in body;wrong=body.replace(old,new)
  # Removing all mark stores would make recursive progress invalid; retain
  # the second-pass flag store in this offset mutation.
  if name=='group_field':wrong=body.replace(old,new,1)
  rc,args,warnings=build(PREFIX+wrong+wrapper+harness,'native-wrong-'+name);assert rc==42,(name,rc);controls.append(name)
 target=p.O/'native-lto-target.c';caller=p.O/'native-lto-caller.c';target.write_text(PREFIX+body)
 caller.write_text('#include <ultra64.h>\nvoid func_151194D4(u8*,s16*,s32,s32);\n'+wrapper)
 rc,args,warnings=build(PREFIX+harness,'native-lto','-O3',('-flto','-Werror=lto-type-mismatch'),(target,caller));assert rc==0,('LTO',rc)
 wrong=p.O/'native-lto-wrong-caller.c';wrong.write_text('#include <ultra64.h>\nvoid func_151194D4(u8*,s16*,s32,s32,s32);void invoke_mesh(u8*m,s16*p,s32 t,s32 g){func_151194D4(m,p,t,g,7);}\n')
 args=native_command('-O3')+flags+['-flto','-Werror=lto-type-mismatch',str(p.O/'native-lto.c'),str(target),str(wrong),str(assembly),'-o',str(p.O/'native-lto-wrong')]
 q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-wrong-build.log').write_text(q.stdout+q.stderr)
 assert q.returncode!=0 and 'type' in q.stderr.lower()
 report=dict(function=p.FN,cases_per_profile=len(corpus),native_executions=3*len(corpus),profiles=profiles,
  separate_TU_LTO_cases=len(corpus),wrong_arity_rejected=True,C_mutation_controls=controls,SDK_native32_fields_and_strides=True,
  strict_aliasing_and_trapping_UBSan=True,vertex_before_triangle_protocol_checked_per_fixture=True,
  native_malformed_stream_control_rejected=True,only_maybe_uninitialized_vertex_base_warning_is_nonfatal=True,
  expected_warning_not_silenced=True,uninitialized_private_home_and_incompatible_aliases_are_guest_only=True,
  source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='profiles'}),flush=True)
if __name__=='__main__':main()
