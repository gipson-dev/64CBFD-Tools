"""Complete original dispatcher, real jump table and connected constructor."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
import tools.tests.game_cash_label_constructor_151d6bfc_match_guest as g
from dataclasses import replace
from functools import lru_cache

PARENT=0x15097a8c;FIND=0x1505eef4;FIRST=0x15193660;SECOND=0x151937f4;CONTEXT=0x60000

@lru_cache(maxsize=2)
def table_bytes(nested=False):
    address,size,rom=(0x8009e198,24,0x242c58)if nested else(0x8009df50,568,0x242a10)
    image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,address,size)
    blob=image[at:at+size]
    with (C/'conker.us.bin').open('rb')as f:f.seek(rom);assert f.read(size)==blob
    return blob

class Caller(g.Machine):
    def __init__(self,words,c,command,parent_found,selector,raw=False):
        self.parent_found=parent_found;self.root_entries=[];self.sibling_count=0
        self.caller_phase=c.phase;root=replace(c,phase=c.phase-296,channel=255,owner=1)
        memory=g.fixture(c);table=table_bytes()
        memory.update({0x8009df50+i:v for i,v in enumerate(table)})
        memory.update({0x8009e198+i:v for i,v in enumerate(table_bytes(True))})
        memory.update({CONTEXT+i:(i*13+90)&255 for i in range(32)})
        g.put(memory,CONTEXT+8,selector)
        parent=struct.unpack('>2146I',(O/'inventory-v3/func_15097A8C.bin').read_bytes())
        code={g.ENTRY+4*i:w for i,w in enumerate(words)}
        super().__init__(parent,replace(c,channel=255,owner=1),raw=raw,memory=memory,entry=PARENT,arguments=(17,command,CONTEXT),connected_extra=code)
        self.c=root
        self.r[29]=g.STACK+c.phase;self.before[29]=self.r[29]
    def record_call(self,t):
        if t in (FIND,FIRST,SECOND,g.ENTRY):
            a=tuple(map(g.U,self.arguments(1 if t==FIND else 3)))
            self.calls.append((t,a));self.events.append(('CALL',t,a))
            if t==g.ENTRY:
                assert a==(g.ACTOR,255,1)
                assert self.r[29]==g.STACK+self.caller_phase-296
                self.initial=dict(self.memory)
                self.c=replace(self.c,value=g.read(self.memory,SYMBOLS['D_800D2148']))
                self.root_entries.append((self.r[29],a))
        else:super().record_call(t)
    def hook(self,t):
        if t not in (FIND,FIRST,SECOND):return super().hook(t)
        a=self.calls[-1][1]
        if t==FIND:assert a==(17,)
        else:
            assert a==(g.ACTOR,255,1)
            self.sibling_count+=1
            if self.c.seed&1:
                self.memory[g.ACTOR+59]^=0x11*self.sibling_count
                g.put(self.memory,SYMBOLS['D_800D2148'],g.U(g.read(self.memory,SYMBOLS['D_800D2148'])+3))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
        self.r[2]=(g.ACTOR if self.parent_found else 0)if t==FIND else 0x87654321

def main():
    dest=O/'callers-v23.json';assert not dest.exists()
    table=struct.unpack('>142I',table_bytes())
    commands=[i+1 for i,p in enumerate(table)if p==0x15099674]
    assert len(commands)==1,commands
    nested=struct.unpack('>6I',table_bytes(True));selectors=[i for i,p in enumerate(nested)if p==0x150997c0]
    assert len(selectors)==1,selectors
    command=commands[0];selector=selectors[0];programs=g.streams();seen=set();cases=0;entries=0
    rows=[]
    for seed,state in enumerate((-2,-1,0,1,2,254,255,0x7fffffff)):
        for text in (0,1):
            rows.append((g.Case(seed=seed,state=state,value=(0x80000000,600)[seed%2],model=seed%2,text=text,mutation=seed%8,phase=8*(seed%2)),command,True,selector))
    rows.extend((g.Case(),cmd,found,selector)for cmd,found in((command,False),(0,True),(143,True)))
    rows.extend((g.Case(),command,True,sub)for sub in(6,0xffffffff))
    for c,cmd,found,sub in rows:
        models=[Caller(words,c,cmd,found,sub,raw=i==1).run()for i,words in enumerate(programs)]
        a,b,d=models;active=found and cmd==command and sub==selector
        assert g.state(a)==g.state(d)
        if active:
            for m in models:g.Machine.verify(m)
            assert g.semantic(a)==g.semantic(b)
            assert all(m.r[2]==1 and m.sibling_count==2 and len(m.root_entries)==1 for m in models)
        else:
            expected=int(found and cmd==command and g.U(sub)>=6)
            assert g.state(a)==g.state(b)and a.r[2]==expected and not a.root_entries,(cmd,found,sub,a.r[2],a.root_entries,g.state(a)==g.state(b))
        seen|={pc for pc in a.visits if PARENT<=pc<PARENT+2146*4}
        entries+=len(a.root_entries);cases+=1
    result=dict(passed=True,complete_original_dispatcher_words=2146,original_jump_table_entries=142,
                nested_jump_table_entries=6,selected_command=command,selected_nested_selector=selector,cases=cases,executions=3*cases,root_entries=entries,
                parent_words_visited=len(seen),unvisited_parent_words=2146-len(seen),
                original_normalized_complete_state_equal=True,raw_semantics_object_map_equal=True,
                lookup_null_command_bounds_sibling_effects_and_ignored_root_result=True,
                all5_actual_child_providers_connected=True,parent_lookup_and2_siblings_bounded=True,
                current_parent_C_still_unfinished_and_uncredited=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
