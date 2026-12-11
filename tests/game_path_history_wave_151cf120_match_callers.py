"""Connect the complete original dispatcher and its authentic three callback tables."""
from tools.tests.game_path_history_wave_151cf120_match_model import *
from functools import lru_cache
PARENT,RETIRE,OTHER_ROOT,TIMER=0x15147740,0x1516972c,0x31000,0x800be9e4
TABLES=((0x8008a200,60),(0x8008a23c,72),(0x8008a284,32))
RETURN=0x151478a0
@lru_cache(maxsize=1)
def tables():
    elf=(B/'conker/build/conker.us.elf').read_bytes()
    return{at:elf[elf_slot_offset(elf,at,n):elf_slot_offset(elf,at,n)+n]for at,n in TABLES}
def initial(c,first,second,action,flags,life,delta):
    m=fixture(c);m[ROOT+0x2f]=first;m[ROOT+0x30]=second;m[ROOT+0x24]=action&255
    put(m,ROOT+0x1e,flags,2);put(m,ROOT+0x1c,life,2);put(m,TIMER,delta)
    for at,blob in tables().items():m.update({at+i:b for i,b in enumerate(blob)})
    for i in range(160):m[OTHER_ROOT+i]=m[ROOT+i]
    put(m,OTHER_ROOT+0x94,RECORDS_B);put(m,OTHER_ROOT+0x98,STATE_B)
    return m
class Caller(Machine):
    def __init__(self,parent,child,c,memory,other_return=1,wrong=False,poison=False):
        self.other_return=other_return;self.wrong=wrong;self.poison=poison;self.pending=False
        self.other_targets={int.from_bytes(blob[i:i+4],'big')for blob in tables().values()for i in range(0,len(blob),4)}-{0,ENTRY}
        assert RETIRE not in self.other_targets
        connected=dict(zip(range(ENTRY,ENTRY+608,4),child))
        super().__init__(parent,c,memory=memory,entry=PARENT,arguments=(ROOT,),connected=connected)
    def execute(self,w):
        if self.pending and self.current_pc==RETURN:
            self.pending=False
            if self.poison:self.r[2]=0
        return super().execute(w)
    def record_call(self,target):
        if target==SINE:return super().record_call(target)
        assert target in self.other_targets|{ENTRY,RETIRE},hex(target)
        args=(U(self.r[4]),);assert args==(ROOT,);self.calls.append((target,args));self.events.append(('CALL',target,args));self.observations.append(wire(self.memory))
        if target==ENTRY:
            self.pending=True
            if self.wrong:self.r[4]=OTHER_ROOT
    def hook(self,target):
        if target==SINE:
            # Provider stage counts only sine invocations; dispatcher calls are
            # also present in the full transcript but are not sine stages.
            transcript=self.calls;self.calls=[r for r in transcript if r[0]==SINE]
            try:return super().hook(target)
            finally:self.calls=transcript
        assert target==RETIRE or target in self.other_targets
        if target==RETIRE:put(self.memory,MARK,read(self.memory,MARK)+1);self.memory[ROOT]=0xfe
        else:put(self.memory,MARK,read(self.memory,MARK)+0x100)
        for i in range(4):self.put(self.r[29]+i*4,0xb6000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
        self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0xa6000010,0xa6000011;self.r[2]=0xdeadbeef if target==RETIRE else self.other_return
def run(parent,child,c,memory,other_return=1,wrong=False,poison=False):
    m=Caller(parent,child,c,memory,other_return,wrong,poison);m.run();assert preserved(m)and not m.pending;return m
def corpus_parent():
    i=0
    for first,second,action,flags,other_return in itertools.product((0,1,14,15,255),(0,1,17,18,255),(-128,-1,3,8),(0,1,16,17),(0,1)):
        c=Case(11+i%19,(0,63)[i&1],(i&1)*8,i%19)
        yield c,first,second,action,flags,(-32768,-1,0,1,300,32767)[i%6],(0,1,32768,-1)[i%4],other_return;i+=1
    for scenario,mutation,phase in itertools.product((4,16,17,18),(0,63),(0,8)):
        yield Case(scenario+11,mutation,phase,scenario),0,0,3,16,300,1,1
    for action,answer in itertools.product((0,7),(0,1)):
        yield Case(15,0,8,4),0,0,action,16,300,1,answer
def reachable(parent):
    seen=set();pending=[0]
    while pending:
        i=pending.pop()
        if i in seen or not 0<=i<len(parent):continue
        seen.add(i);w=parent[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;fun=w&63
        if op in(1,4,5,0x14,0x15):
            seen.add(i+1);pending.append(i+1+((w&65535)^32768)-32768)
            if not(op==4 and rs==rt==0):pending.append(i+2)
        elif op==3 or(op==0 and fun==9):seen.add(i+1);pending.append(i+2)
        elif op==0 and fun==8:seen.add(i+1)
        else:pending.append(i+1)
    return seen
def main():
    dest=O/'callers-v38.json';assert not dest.exists()
    for n in('linked-interface-v5','guest-v35','native-v32-source26'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    parent=struct.unpack('>100I',(O/'original-parent-v5.bin').read_bytes());assert parent[(RETURN-PARENT)//4-2]==0x0320f809
    original=original_words();raw=raw_words(26);normal=tuple(bound_blob((O/'derived-v34.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v34-relocations.json').read_bytes()).items()},SYMBOLS));assert normal==original
    count=callbacks=retirements=observers=0;seen=set()
    for c,first,second,action,flags,life,delta,answer in corpus_parent():
        memory=initial(c,first,second,action,flags,life,delta);pair=[run(parent,w,c,memory,answer)for w in(original,raw,normal)]
        assert public_state(pair[0])==public_state(pair[1]),(c,first,second,action,flags,life,delta,answer)
        assert full_state(pair[0])==full_state(pair[2])
        seen.update(pc for pc in pair[0].visits if PARENT<=pc<PARENT+400)
        callbacks+=sum(t==ENTRY for t,_ in pair[0].calls);retirements+=sum(t==RETIRE for t,_ in pair[0].calls);observers+=sum(t not in(ENTRY,RETIRE,SINE)for t,_ in pair[0].calls);count+=1
    missing=sorted((x-PARENT)//4 for x in set(range(PARENT,PARENT+400,4))-seen);assert missing==[76],missing
    assert reachable(parent)==set(range(100))-{76}and parent[76]==0x2401ffff
    c=Case(15,0,8,4);memory=initial(c,0,0,3,16,300,1);expected=run(parent,original,c,memory)
    wrong_table=dict(memory);put(wrong_table,0x8008a284+12,int.from_bytes(tables()[0x8008a284][:4],'big'))
    bad=(run(parent,raw,c,wrong_table),run(parent,raw,c,memory,wrong=True),run(parent,raw,c,memory,poison=True))
    for m in bad:assert public_state(m)!=public_state(expected)
    assert any(t==RETIRE for t,_ in bad[-1].calls)
    row=dict(passed=True,complete_original_parent_words=100,parent_reached_words=len(seen),unreachable_literal_duplicate_words=[76],all_reachable_parent_words_covered=True,whole_parent_path_coverage_claim=False,connected_parent_cases=count,parent_executions=count*3,connected_root_invocations=callbacks,retirement_calls=retirements,other_callback_observer_calls=observers,all_three_original_table_bytes_retained=True,actual_third_table_slot3_JALR_and_return_consumer=True,return_PC='%08X'%RETURN,other_callbacks_and_retire_are_bounded_observers=True,other_callback_success_and_failure_returns=[0,1],effective_wrong_registration_forwarding_and_zero_result_controls=3,raw_public_bytes_calls_observations_equal=True,normalized_complete_CPU_memory_private_stack_and_trace_equal=True,actual_creator_capacity25_and_both_stack_phases_covered=True,FCSR_deep_sine_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
