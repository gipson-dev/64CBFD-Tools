"""Execute the original indirect dispatch window and both post-call state paths."""
import struct
from tools.tests import game_actor_record_launch_15071fdc_guest as g
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1506aeb0;END=0x1506aefc;OWNER=0xa0000;STATE=0xb0000;STATE2=0xb1000;SEQUENCE=0xc0000;TABLE=g.SYMS['D_800863FC']
rom=(q.R/'conker/conker.us.bin').read_bytes();window=struct.unpack_from('>'+str((END-START)//4)+'I',rom,START-0x15000000+0x2d4b0)
def caller(words,c,changed):
 initial=g.fixture(c)
 for base,n in((OWNER,812),(STATE,64),(STATE2,64),(SEQUENCE,64),(TABLE+94*4,4)):
  initial.update({base+i:(i*7+0x5a)&255 for i in range(-4,n+4)})
 g.put(initial,TABLE+94*4,g.ENTRY);g.put(initial,OWNER+0x2d0,STATE);g.put(initial,OWNER+0x1c4,SEQUENCE);initial[OWNER+0x138]=7
 g.put(initial,STATE+0x28,0x12345678);g.put(initial,STATE2+0x28,0x87654321);g.put(initial,STATE2+8,0x41340000)
 class Caller(g.Oracle):
  def hook(self,t):
   super().hook(t)
   if changed:g.put(self.memory,OWNER+0x2d0,STATE2)
 code=dict(zip(range(g.ENTRY,g.ENTRY+len(words)*4,4),words));code[END]=0
 m=Caller(window,initial,c,entry=START,connected=code);m.r[4]=94;m.r[17]=OWNER;m.r[18]=0x12345678;m.r[30]=TABLE;m.f[20]=0x3f400000
 m.before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(END,)
 expected,calls,obs=g.reference(initial,c)
 # Simulate a changed event state only when the callback actually invokes its helper.
 change=changed and bool(calls)
 if change:g.put(expected,OWNER+0x2d0,STATE2)
 else:expected[OWNER+0x138]=8
 try:m.run()
 except WindowBoundary:pass
 else:raise AssertionError('Original caller did not reach its continuation boundary')
 assert g.public(m.memory)==g.public(expected)and m.calls==[(g.ENTRY,(94,))]+calls and m.observations==obs
 assert m.r[2]==SEQUENCE and m.r[29]==g.STACK+c.phase and m.r[31]==0x1506aec8
 assert m.f[20]==(0x41340000 if change else 0x3f400000)
 return m
def main():
 ss=g.streams();count=0
 for c in(g.Case(),g.Case(tag=255,selected=-1,marker=0),g.Case(selected=-1,marker=1),g.Case(mode=1,counter=113,mutation=3),g.Case(mode=1,counter=112,aux=255,alias=1),g.Case(alias=2,camera=0)):
  for changed in(0,1):
   models=[caller(words,c,changed)for _,words in ss];count+=len(models)
   assert all(g.visible(m)==g.visible(models[0])for m in models[1:]);assert g.full(models[0])==g.full(models[2])
 return q.report('caller-screen',dict(function=q.FN,original_indirect_dispatch_window=[hex(START),hex(END)],table='D_800863FC',index=94,executions=count,both_state_paths_executed=True,callback_return_ignored_and_V0_reloaded=True,postcall_state_pointer_reloaded=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
