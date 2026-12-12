"""Connect the authentic ten-word callback and complete38-word dispatcher."""
from tools.tests.game_linked_trail_sprite_151bc104_match_model import *
PARENT,DISPATCH,TABLE=0x1506a83c,0x1506ac8c,0x80086110
def parent_words():return struct.unpack('>10I',(O/'original-parent-v3.bin').read_bytes())
from functools import lru_cache
@lru_cache(maxsize=1)
def table_bytes():
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,TABLE,60);return elf[at:at+60]
class Caller(Machine):
    def __init__(self,parent,child,c,memory=None,dispatcher=None,index=5,null=False,wrong=False):
        self.root_calls=[];self.dispatch_calls=[];self.wrong=wrong
        self.other_targets=set(struct.unpack('>15I',table_bytes()))-{0,PARENT}
        code=dict(zip(range(ENTRY,ENTRY+620,4),child));args=(ROOT,0xcafe1234);entry=PARENT;words=parent
        initial=fixture(c)if memory is None else dict(memory)
        if dispatcher is not None:
            entry=DISPATCH;words=dispatcher;args=(ROOT,U(index),0xcafe1234);code.update(zip(range(PARENT,PARENT+40,4),parent));initial.update({TABLE+i:b for i,b in enumerate(table_bytes())})
            for at,size in((0x800d1560,12),(0x800d1570,12),(0x800cc254,12)):
                initial.update({at+i:(i*23+c.seed*31+0xa5)&255 for i in range(size)})
            if null:put(initial,TABLE+20,0)
        if wrong:
            initial.update({ROOT+0x1000+i:initial[ROOT+i]for i in range(128)});initial[ROOT+0x1000+0x3b]^=0x40
        super().__init__(words,c,memory=initial,entry=entry,arguments=args,connected=code)
    def record_call(self,target):
        if target==ENTRY:
            self.root_calls.append(tuple(map(U,self.arguments(3))));self.root_home=U(self.r[29])
            if self.wrong:self.r[4]=ROOT+0x1000
        elif target==PARENT or target in self.other_targets:self.dispatch_calls.append((target,tuple(map(U,self.arguments(2)))))
        else:super().record_call(target)
    def hook(self,target):
        if target not in self.other_targets:return super().hook(target)
        put(self.memory,MARK+12,read(self.memory,MARK+12)^0x12345678)
        for i in range(4):put(self.memory,U(self.r[29]+i*4),0xb6000000+i)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
        self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0xa6000010,0xa6000011;self.r[2]=0xdeadbeef
def main():
    dest=O/'callers-v39.json';assert not dest.exists()
    for n in('guest-v35','owner-sdk-v34','caller-owner-v21'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    parent=parent_words();assert hashlib.sha256(struct.pack('>10I',*parent)).hexdigest()=='b46c3915c2c03cf4f0c25d8f17d2cca8508ea29ae76c482dc1a4617a18d93292'
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,DISPATCH,152);dblob=elf[at:at+152];assert dblob==(R/'conker/conker.us.bin').read_bytes()[0x9813c:0x981d4]
    (O/'original-dispatch-v39.bin').write_bytes(dblob);dispatcher=struct.unpack('>38I',dblob);table=struct.unpack('>15I',table_bytes());assert table[5]==PARENT and all(table)
    # The actual translated caller in game_EF410 declares this dispatcher void;
    # its original post-JALR tail also contains no result-register consumer.
    assert 'void func_1506AC8C(void *, s32, s32);'in(B/'conker/src/game_EF410.c').read_text()
    assert dispatcher[32]==0x00c0f809 and dispatcher[34:]==(0x8fbf0014,0x27bd0018,0x03e00008,0)
    bodies=(original_words(),raw_words(),normal_words());count=0;seen=set()
    for c in corpus():
        pair=[Caller(parent,w,c)for w in bodies]
        for m in pair:m.run();assert preserved(m)and m.root_calls==[(ROOT,255,1)]
        assert public_state(pair[0])==public_state(pair[1])and full_state(pair[0])==full_state(pair[2]),c
        seen.update(pc for pc in pair[0].visits if PARENT<=pc<PARENT+40);count+=1
    assert seen==set(range(PARENT,PARENT+40,4));dseen=set();dcount=0
    for index,outcome,mutation,phase in itertools.product((-2147483648,-1,0,1,5,14,15,2147483647),(0,7),(0,7),(0,8)):
        c=Case(0,outcome,mutation,phase,(outcome+mutation)%4);pair=[Caller(parent,w,c,dispatcher=dispatcher,index=index)for w in bodies]
        for m in pair:m.run();assert preserved(m)
        assert public_state(pair[0])==public_state(pair[1])and full_state(pair[0])==full_state(pair[2])
        dseen.update(pc for pc in pair[0].visits if DISPATCH<=pc<DISPATCH+152);dcount+=1
    missing=sorted((pc-DISPATCH)//4 for pc in set(range(DISPATCH,DISPATCH+152,4))-dseen);assert missing==[31],missing
    c=Case();nullpair=[Caller(parent,w,c,dispatcher=dispatcher,index=5,null=True)for w in bodies]
    for m in nullpair:m.run();assert not m.root_calls and preserved(m)
    assert public_state(nullpair[0])==public_state(nullpair[1])and full_state(nullpair[0])==full_state(nullpair[2])
    assert DISPATCH+31*4 in nullpair[0].visits
    good=Caller(parent,bodies[0],c);bad=Caller(parent,bodies[1],c,wrong=True);good.run();bad.run();assert public_state(good)!=public_state(bad)
    row=dict(passed=True,complete_original_parent_words=10,parent_reached_words=len(seen),connected_parent_cases=count,parent_executions=count*3,complete_original_dispatcher_words=38,dispatcher_cases=dcount,dispatcher_reached_with_original15_nonnull_entries=37,original_table_unreachable_word=[31],additional_null_entry_diagnostic_reaches_remaining_word=True,all_original_table_bytes_unchanged_in_positive_cases=True,actual_parent_is_original_table_slot5=True,actual_void_dispatcher_C_interface_and_no_result_consumer_qualified=True,root_home_relative_to_actual_parent_frame=True,raw_all_public_bytes_calls_and_packets_equal=True,normalized_full_CPU_RAM_and_trace_equal=True,effective_wrong_owner_forwarding_and_null_registration_controls=2,other_table_callbacks_are_bounded_observers=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
