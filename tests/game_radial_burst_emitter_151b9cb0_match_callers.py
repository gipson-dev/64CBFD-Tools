"""Complete literal 74-word type-7 dispatcher connected to the complete callback."""
from tools.tests.game_radial_burst_emitter_151b9cb0_match_guest import *
PARENT,TABLE,HEADS,DEPTH,NEXT=0x151670C0,0x8008B4A8,0x800DCE50,0x800DD190,0x800DD198
def parent_fixture(c,shape):
    m=fixture(c);rom=(R/'conker/conker.us.bin').read_bytes();table=rom[0x22FF68:0x22FF68+101*52]
    for i,v in enumerate(table):m[TABLE+i]=v
    for i in range(832):m[HEADS+i]=0
    for i in range(32):m[NEXT+i]=(i*11+91)&255
    m[DEPTH]=1;put(m,RECORD+8,0)
    if shape:put(m,HEADS+7*4,RECORD)
    if shape==2:put(m,HEADS+416+7*4,RECORD)
    return m
def parent_reference(c,shape):
    m=parent_fixture(c,shape);calls=[];obs=[]
    for row in range(2):
        node=read(m,HEADS+row*416+7*4)
        if node:
            assert node==RECORD;m[DEPTH]=2;put(m,NEXT+8,read(m,node+8));calls.append((ENTRY,(RECORD,)));obs.append(observe(m))
            m,cc,oo=reference(c,m);calls+=cc;obs+=oo;m[DEPTH]=1
    return m,calls,obs
class Caller(Machine):
    def record_call(self,t):
        if t==ENTRY:
            assert self.arguments(1)==(RECORD,);self.child_calls=0;self.target_home=self.r[29];self.calls.append((t,(RECORD,)));self.events.append(('CALL',t,(RECORD,)));self.observations.append(observe(self.memory));return
        return super().record_call(t)
    def hook(self,t):
        effect(self.memory,self.case,t,self.child_calls,self.target_home);self.child_calls+=1
        for i in range(17 if t==SPAWN else 4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0xDEADBEEF
def main():
    dest=O/'callers-v24.json';assert not dest.exists()and json.loads((O/'interfaces-v17.json').read_bytes())['passed']
    parent=struct.unpack('>74I',(O/'original-parent-v17.bin').read_bytes());ws=words();cases=list(corpus());chosen=cases[:32]+cases[256:280]+cases[448:454];count=0;seen=set()
    for c in chosen:
      for shape in(0,1,2):
        want,calls,obs=parent_reference(c,shape);ms=[]
        for w in ws:
            linked=dict(zip(range(ENTRY,ENTRY+588,4),w));m=Caller(parent,c,parent_fixture(c,shape),entry=PARENT,arguments=(),connected=linked);m.run()
            assert m.calls==calls,(c,shape,'calls');assert m.observations==obs,(c,shape,'observations');assert public(m.memory)==public(want),(c,shape,'public')
            assert m.r[16:24]==m.before_r[16:24]and m.r[28:]==m.before_r[28:]and m.f[20:]==m.before_f[20:]
            ms.append(m);seen.update(m.visits)
        assert state(ms[0])==state(ms[1]);count+=1
    killed=[];c=Case();want,calls,obs=parent_reference(c,1)
    for label in('wrong-registration','missing-node-argument'):
        initial=parent_fixture(c,1);bad=list(parent)
        if label=='wrong-registration':put(initial,TABLE+7*52,0)
        else:
            assert bad.count(0x02002025)==1;bad[bad.index(0x02002025)]=0x00002025
        m=Caller(tuple(bad),c,initial,entry=PARENT,arguments=(),connected=dict(zip(range(ENTRY,ENTRY+588,4),ws[1])))
        try:m.run();assert m.calls==calls and m.observations==obs and public(m.memory)==public(want)
        except(AssertionError,KeyError):killed.append(label)
        else:raise AssertionError(('Ineffective parent control',label))
    reached=len(set(range(PARENT,PARENT+296,4))&seen)
    row=dict(passed=True,complete_parent_words=74,parent_frame=64,registration_table='D_8008B4A8',descriptor_stride=52,descriptor_index=7,callback_offset=0,cases=count,executions=count*2,reachable_parent_words=reached,complete_original_and_current_parent_literal=True,both_rows_empty_and_single_node_and_repeated_record_paths=True,actual_node_pointer_forwarded_and_return_ignored=True,all_public_bytes_calls_observations_saved_registers_and_original_raw_states_equal=True,effective_controls=killed,actual_allocator_cleanup_and_deep_sprite_factory_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
