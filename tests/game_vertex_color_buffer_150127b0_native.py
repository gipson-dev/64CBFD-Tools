"""Exact target C in SDK32, distinct caller TU, strict aliasing/LTO/trapping UBSan."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from pathlib import Path
import hashlib,json,re,shutil,subprocess,tempfile
from tools.tests import game_vertex_color_buffer_150127b0_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FILLS=[(g.CONTEXT-16,128),(g.ACTORCOUNT-16,32),(g.POOL-16,128),(g.CTRL,128),(g.ACT,0x600),(g.VERT,0x3000),(g.COUNTSBUF,32),(g.LISTS,64),(g.DESC,0x1000),(g.INDICES,0x1000),(g.DISPLAY,128),(g.HEAP,0x16000)]
WORDS=[(g.CONTEXT,g.CTRL),(g.DL,g.DISPLAY),(g.REMAPS,g.LISTS),(g.COUNTS,g.COUNTSBUF),(g.ACTORS,g.ACT),(g.POOL,0xdead0000),(g.TABLE,0xdead0004),(g.OFFSETS,0xdead0008)]
def fnv(values):
 h=2166136261
 for v in values:h=((h^v)*16777619)&0xffffffff
 return h
def main():
 target_packet.prepare()
 N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
 for n in ('native_runtime.h','native_runtime.c'):shutil.copyfile(prior/('game_vertex_color_buffer_150127b0_'+n),N/n)
 source_path=(R/target_packet.MANIFEST['source'])if target_packet.installed()else O/'qualified-source.c';src=source_path.read_text();a,z=function_span(src,'func_150127B0');body=src[a:z];prefix=src[:src.index('/* Build the shared RGB')]
 (N/'types.h').write_text('#ifndef N111_NATIVE_TYPES\n#define N111_NATIVE_TYPES\n'+prefix+'\n#endif\n')
 (N/'target.c').write_text('#include "types.h"\n'+body+'\n')
 (N/'caller.c').write_text('extern void func_150127B0(void);\nvoid call_target(void){func_150127B0();}\n')
 helper='#define func_15012C84 collect_impl\n#define func_15012ED8 scan_impl\n#include "types.h"\n'
 for fn in ('func_15012C84','func_15012ED8'):
  a,z=function_span(src,fn);helper+=src[a:z]+'\n'
 (N/'helpers.c').write_text(helper)
 asm=['.text','.globl map_region32','.type map_region32,@function','map_region32:','pushl %ebp','pushl %ebx','pushl %esi','pushl %edi','movl 20(%esp),%ebx','movl 24(%esp),%ecx','movl $3,%edx','movl $0x32,%esi','movl $-1,%edi','xorl %ebp,%ebp','movl $192,%eax','int $0x80','popl %edi','popl %esi','popl %ebx','popl %ebp','ret','.size map_region32,.-map_region32']
 for name in sorted(set(re.findall(r'\bD_[0-9A-Fa-f]{8}\b',prefix))):asm+=['.globl '+name,'.set '+name+',0x'+name[2:]]
 asm+=['.section .note.GNU-stack,"",@progbits'];(N/'mapping.s').write_text('\n'.join(asm)+'\n')
 scalars={(p,4)for p,_ in WORDS}|{(g.ACTORCOUNT,4),(g.CURSOR,2)}
 scalars|={(p+4*i,4)for p in (g.SOURCES,g.LENGTHS,g.POOL)for i in range(4)}
 scalars|={(g.COMMANDS+2*i,2)for i in range(10)}
 scalars|={(g.ACT+160*i+off,n)for i in range(7)for off,n in ((22,2),(40,4))}
 scalars|={(g.LISTS+4*i,4)for i in range(16)}
 # A callback can select descriptor one before the two-record loop, making
 # descriptor two's retained (negative) count observable. Transport that
 # count and pointer too; do not populate it with invented descriptor data.
 scalars|={(g.DESC+i*0x100+12*j+off,4)for i in range(8)for j in range(3)for off in (4,8)}
 scalars|={(g.INDICES+i*0x100+j*0x40+2*k,2)for i in range(8)for j in range(2)for k in range(4)}
 scalars|={(g.DISPLAY+4*i,4)for i in range(8)}
 regions=[]
 for p,n in sorted(FILLS):
  if regions and p<=regions[-1][0]+regions[-1][1]:regions[-1]=(regions[-1][0],max(p+n,regions[-1][0]+regions[-1][1])-regions[-1][0])
  else:regions.append((p,n))
 selected=[];rows=[];original_store=g.store
 for c in g.cases():
  if c.fail or c.phase:continue
  initial=g.fixture(c);sem=g.Semantics(initial,c);writes=set()
  def capture(m,p,v,n=4):
   original_store(m,p,v,n)
   if n>1:writes.add((p,n))
  g.store=capture
  try:
   try:sem.run()
   except g.MemoryBoundary:continue
  finally:g.store=original_store
  # Avoid duplicate native fixtures whose sole difference is the guest SP.
  if c in selected:continue
  selected.append(c);extra=sorted(writes-scalars)
  h=fnv(sem.m[p+i]for p,n in regions for i in range(n));ch=fnv(v for t,a in sem.calls for v in(t,len(a),*a))
  changed=sorted((p,v)for p,v in g.public(sem.m).items()if v!=initial[p])
  rows.append(dict(case=c.__dict__,memoryHash=h,callsHash=ch,normalize=extra,changes=changed))
 assert rows and all(len(r['normalize'])<=64 for r in rows)
 def brace(a):return'{'+','.join(brace(v)if isinstance(v,(tuple,list))else str(v)+'u'for v in a)+'}'
 text='typedef struct {u32 flags,mask,actors,groups,pattern,mutation,seed,memoryHash,callsHash,normalizedCount;u32 normalize[64][2];u32 changedCount;const u32 (*changes)[2];} TestCase;\n'
 for name,values in [('fills',FILLS),('words',WORDS),('scalars',sorted(scalars)),('regions',regions),('maps',[(0x30000,0x10000),(0x50000,0x16000),(0x800b0000,0x10000),(0x800d0000,0x10000)])]:text+='static const u32 '+name+'[][2]='+brace(values)+';\n'
 for i,r in enumerate(rows):text+='static const u32 changes_'+str(i)+'[][2]='+brace(r['changes']or[(0,0)])+';\n'
 text+='static const TestCase cases[]={\n'
 for i,r in enumerate(rows):
  c=r['case'];values=[g.u32(c[k])for k in ('flags','mask','actors','groups','pattern','mutation','seed')]+[r['memoryHash'],r['callsHash'],len(r['normalize'])]
  text+='{'+','.join(str(v)+'u'for v in values)+','+brace(r['normalize']or[(0,0)])+','+str(len(r['changes']))+'u,changes_'+str(i)+'},\n'
 text+='};\n';(N/'cases.h').write_text(text);(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
 flags=['gcc','-m32','-msse2','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
 runroot=Path(tempfile.mkdtemp(prefix='cbfd-n111-native-'));results=[]
 def run(label,source,opt='-O2',expected=0):
  exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(N/'helpers.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_vertex_color_buffer_150127b0_native_harness.c')),str(N/'native_runtime.c'),str(N/'mapping.s'),'-o',str(exe)]
  q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  dest=runroot/exe.name;shutil.copyfile(exe,dest);dest.chmod(0o700);assert sha(dest)==sha(exe)
  q=subprocess.run([str(dest)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr);print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
  return dict(label=label,command=args,exit=q.returncode,SHA256=sha(exe))
 for opt in ('O0','O2','O3'):results.append(run(opt,N/'target.c','-'+opt))
 controls=[]
 for label,old,new in [('missing-reset','D_800BE520 = NULL;',';'),('wrong-blue','vertices[record->indices[k]].v.cn[2]','vertices[record->indices[k]].v.cn[1]'),('stale-group-size','bzero(D_800BE520, D_800B0E38[0] * 4);','bzero(D_800BE520, groupCount * 4);')]:
  assert old in body
  if label=='stale-group-size':changed=body.replace('D_800BE520 = (EnvironmentColorBytes ***)(u32)allocate_memory','groupCount = D_800B0E38[0];\n                D_800BE520 = (EnvironmentColorBytes ***)(u32)allocate_memory',1).replace(old,new)
  else:changed=body.replace(old,new)
  p=N/(label+'.c');p.write_text('#include "types.h"\n'+changed+'\n');controls.append(run(label,p,expected=42))
 q=dict(cases_per_profile=len(rows),executions=3*len(rows),profiles=results,controls=controls,SDK32=True,separate_caller_and_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,literal_address_fixed_mappings=True,big_endian_fixture_transport_only=True,all_initialized_public_bytes_compared_directly=True,ordered_helper_argument_hash_checked=True,unchecked_null_faults_guest_only=True,source_SHA256=sha(source_path),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
