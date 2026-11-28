"""Full original84word startup caller, void-result poisons and typed declaration."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
from dataclasses import replace
import ast,hashlib,itertools,json,re,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.tests import game_resource_slot_initializer_1500ac14_guest as child
from tools.tests.test_game_character_effect_pair import WindowCode
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
PARENT,ROM,SITE,AFTER=0x1500e470,0x3b920,0x1500e574,0x1500e57c
CTX,CONTROL,CALLBACK=0x60000,0x61000,0x15ffff00
COUNTS={0x100226f0:2,0x15012720:0,0x15012370:0,0x151ef640:1,0x151732e0:1,0x15004fe0:1,0x150127b0:0,0x1519582c:0,0x15008be0:0,0x15008b90:0,0x1500e5c0:0,0x1500aba0:1,0x1500bec0:0,0x151872b0:1,0x15178eb0:0,0x15012fe0:0,0x151645c4:1,CALLBACK:0}
class Code(WindowCode):
 ends=()
 def __getitem__(self,pc):
  if pc==AFTER:self.owner.r[2]=self.owner.return_poison
  return super().__getitem__(pc)
def run(parent,words,c,arg,category,flag,poison):
 logical=replace(c,phase=c.phase-24);initial=child.fixture(logical)
 for p in(CTX,CONTROL):initial.update({p+i:(c.seed+i*13)&255 for i in range(64)})
 child.put(initial,0x800b0df0,CTX);child.put(initial,CTX+10,category,1);child.put(initial,0x800d2e4c,CONTROL);child.put(initial,CONTROL+4,flag,1);child.put(initial,0x80082d90+category*4,CALLBACK)
 # Data touched by the parent is explicit; no lazy zero reads hide missing ABI.
 for p,n in((0x800dd190,1),(0x800dd198,24),(0x800dd404,3),(0x800e0930,8),(0x800e0940,4),(0x8008cd00,1),(0x80088b60,1),(0x800be4e0,4),(0x800e0a10,1)):
  for j in range(n):initial.setdefault(p+j,0xa5)
 connected={child.objects.ENTRY+i*4:w for i,w in enumerate(words)}
 m=child.Oracle(parent,c,initial,connected=connected,entry=PARENT);m.case=logical;m.r[4]=child.U(arg);m.before=m.r[:];m.before_f=m.f[:];m.saved_f=m.f[20:];m.return_poison=poison;m.code=Code(m.code,m)
 record=m.record_call;hook=m.hook;parent_calls=[];at_entry=None;child_expected=None
 def record_call(t):
  nonlocal at_entry,child_expected
  if t==child.CALL:return record(t)
  if t==child.objects.ENTRY:
   a=();at_entry=dict(m.memory);child_expected=child.reference(at_entry,logical)
  else:
   assert t in COUNTS,hex(t);a=tuple(map(child.U,m.arguments(COUNTS[t])));parent_calls.append((t,a))
   if t==0x151ef640:assert a==(64,)
   if t in(0x151732e0,0x15004fe0,0x1500aba0,0x151872b0):assert a==(child.U(arg),)
   if t==0x151645c4:assert a==(int(not(flag&128)),)
  m.calls.append((t,a));m.events.append(('CALL',t,a))
 def provider(t):
  if t==child.CALL:return hook(t)
  assert t in COUNTS
  if t==0x100226f0:
   a=m.calls[-1][1];assert a==(0x800dd198,24)
   for j in range(24):child.put(m.memory,a[0]+j,0,1)
  for j in range(4):child.put(m.memory,m.r[29]+j*4,0xb5000000+j)
  for reg in(1,2,3,*range(4,16),24,25):m.r[reg]=0xa5000000+reg
  m.f[:20]=[0xa5000000+j for j in range(20)];m.hi,m.lo=0xa5000010,0xa5000011;m.r[2]=0x800001a7 if t==0x15012720 else 0x87543210
 m.record_call=record_call;m.hook=provider;m.run()
 assert at_entry is not None and not m.trapped
 wanted,expected_calls,trap=child_expected;assert not trap
 for p,v in wanted.items():
  if p>=0x80000000 and not child.STACK-512<=p<child.STACK+528:assert m.memory[p]==v,('Connected target output',hex(p))
 assert m.logical_calls==expected_calls
 assert child.read(m.memory,0x800dd190,1)==255 and child.read(m.memory,0x800dd404,1)==255
 assert child.read(m.memory,0x800dd405,1)==child.read(m.memory,0x800dd406,1)==0
 assert all(child.read(m.memory,p)==0 for p in(0x800e0930,0x800e0934,0x800e0940,0x800be4e0))
 assert child.read(m.memory,0x800e0a10,1)==0xa7
 assert sum(t==CALLBACK for t,a in parent_calls)==bool(category)
 return m
def source_owner():
 old=(B/'conker/src/game_3B920.c').read_text();new=old.replace('#include "variables.h"','#include "variables.h"\n\n/* This initializer has no parameters or consumed result. */\nvoid func_1500AC14(void);',1)
 (O/'caller-selected-source.c').write_text(new);from tools.experiments import game_resource_slot_initializer_1500ac14_compile as helper;ns=dict(compile_actual=helper.compile_actual)
 before=ns['compile_actual']('game_3B920',old,'caller-ABI-before',False);after=ns['compile_actual']('game_3B920',new,'caller-ABI-after',True)
 assert same_functions(before,after)==1 and normalized_pools(before)==normalized_pools(after)
 # Complete the actual three-command recipe; code, guard bindings and all
 # canonical metadata must equal the frozen caller object.
 target=after;plan=O/'caller-ABI-after-make';obj=plan/'src/game_3B920.c.o';p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+plan.relative_to(C).as_posix(),obj.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0
 commands=[shlex.split(line)for line in p.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==3 and commands[0][0].endswith('/cc')
 for args in commands[1:]:
  args=[str(target_packet.TOOLROOT/a.removeprefix("../tools/"))if a.startswith("../tools/")else a for a in args]
  if '>'in args:
   i=args.index('>')
   with(C/args[i+1]).open('w')as f:q=subprocess.run(args[:i],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
   assert q.returncode==0 and not q.stderr
  else:
   q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
 assert obj.read_bytes()==(B/'conker/build/src/game_3B920.c.o').read_bytes()
 return dict(actual_source_declaration_repaired=True,raw_functions_unchanged=1,complete_padded_caller_equals_frozen=True,source_sha256=hashlib.sha256(new.encode()).hexdigest())
def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();parent=list(struct.unpack_from('>84I',rom,ROM));assert [(int(a,16),int(w,16))for a,w in re.findall(r'/\*\s*[0-9A-F]+\s+([0-9A-F]{8})\s+([0-9A-F]{8})\s*\*/',(R/'conker/asm/nonmatchings/game_3B920/func_1500E470.s').read_text())]==[(PARENT+i*4,w)for i,w in enumerate(parent)]
 (O/'original-parent.bin').write_bytes(rom[ROM:ROM+336]);jal=0x0c000000|((child.objects.ENTRY>>2)&0x3ffffff);hits=[];literals=[]
 for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
  if w==jal:hits.append(i*4)
  if w==child.objects.ENTRY:literals.append(i*4)
 assert hits==[0x3ba24]and not literals,(hits,literals)
 retail=child.objects.original();raw=child.objects.bound(O/'selected-owner.o');seen=set();childseen=[set(),set()];fixtures=0
 for pattern,mutation,category,flag,phase in itertools.product((0,1,3,5),range(8),(0,1),(0,128),(0,8)):
  c=child.cases.Case(fixtures%19,pattern,mutation,False,phase);arg=(0,1,-1,0x80000001)[fixtures%4];models=[]
  for k,words in enumerate((retail,raw)):
   for poison in(0,0xffffffff,0x80000001):
    m=run(parent,words,c,arg,category,flag,poison);models.append(m);seen.update(p for p in m.visits if PARENT<=p<PARENT+336);childseen[k].update(p for p in m.visits if child.objects.ENTRY<=p<child.objects.ENTRY+368)
  assert all((m.memory,m.calls,m.events,m.r,m.f)==(models[0].memory,models[0].calls,models[0].events,models[0].r,models[0].f)for m in models[1:]),('Connected caller state',c,category,flag)
  fixtures+=1
 assert seen=={PARENT+i*4 for i in range(84)}
 q=dict(original_parent_words=84,all84_parent_words_executed=True,complete_original_parent_executed=True,fixtures=fixtures,executions=fixtures*6,child_reachable_words=[len(s)for s in childseen],zero_argument_words_qualified=True,three_residual_V0_poisons_ignored=True,complete_terminal_registers_memory_calls_and_events_equal=True,sole_aligned_ROM_JAL=hits[0],aligned_entry_literals=0,larger_startup_providers_opaque=True,bzero_24bytes_modeled=True,source_installed=target_packet.installed(),matching_credit=0,**source_owner())
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
