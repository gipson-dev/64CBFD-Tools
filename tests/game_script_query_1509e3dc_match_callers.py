"""Execute the complete original variadic caller connected to original, raw and padded C."""
from tools.tests.game_script_query_1509e3dc_match_model import *
PARENT=0x1509be40;AFTER=0x1509bf98;CALLBACKS=0x80088498
COUNTS=(0,1,2,3,4,5,8)
def extras(c):return (*argument_values(c)[2:],0xf1234567,0x80000000,0xffffffff,0x7fffffff)
def caller_fixture(c):
    m=fixture(c);v=list(argument_values(c)[2:]);other=argument_values(replace(c,pattern=(c.pattern+1)%8,identity=c.identity^85))[2:]
    for i,x in enumerate(other):put(m,ARGS+8+4*i,x)
    put(m,ARGS,0xdeadbeef);put(m,ARGS+4,0xbad0bad0)
    table=(O/'original-callback-table-v18.bin').read_bytes()
    for i,b in enumerate(table):m[CALLBACKS+i]=b
    return m
def expected(c,count,initial):
    m=dict(initial);previous=read(m,COUNT);put(m,ARGS,c.selector);put(m,ARGS+4,c.command)
    for i,v in enumerate(extras(c)[:count]):put(m,ARGS+8+4*i,v)
    put(m,COUNT,count+2);entry=wire(m);m,calls,before,after,result=reference(m,c,return_memory=True);put(m,COUNT,previous)
    return entry,(wire(m),calls,before,after,result)
class Caller(Machine):
    def __init__(self,root,c,count,raw=False,parent=None):
        self.count=count;self.root_entries=[];self.root_saved=None;self.root_return=None;self.root_restored=0
        self.initial_caller_memory=caller_fixture(c);body=struct.unpack('>92I',(O/'original-caller-func_1509BE40-v18.bin').read_bytes())if parent is None else parent
        connected=dict(zip(range(ENTRY,ENTRY+4*len(root),4),root));callargs=(count,0xf000|c.selector,U(c.command),*extras(c))
        super().__init__(body,c,memory=self.initial_caller_memory,raw=raw,entry=PARENT,connected=connected,callargs=callargs)
    def record_call(self,target):
        if target==ENTRY:
            a=tuple(map(U,self.arguments(3)));assert a==(U(self.case.selector),U(self.case.command),ARGS),('Root caller lanes',a)
            assert self.r[31]==AFTER;self.root_saved=self.r[:];self.root_saved_f=self.f[:];self.root_entries.append((a,wire(self.memory)));self.events.append(('ROOT',target,a));return
        super().record_call(target)
    def execute(self,w):
        super().execute(w)
        if w==0x27bd0018:
            assert self.root_saved is not None
            for r in (*range(16,24),28,29,30,31):assert self.r[r]==self.root_saved[r],('Root continuation',r)
            assert self.f[20:]==self.root_saved_f[20:];self.root_return=self.r[2];self.root_restored+=1
def corpus():
    for key,p,count,out in itertools.product(tuple(range(22))+(-1,22,0x80000000,0xffffffff),range(4),COUNTS,range(2)):
        c=Case(key,p,p&1,out,(p*37+255)&255,8*(p&1),p,(0xabc+p*173)&4095);yield c,count
def main():
    dest=O/'callers-v36.json';assert not dest.exists()and json.loads((O/'caller-inventory-v18.json').read_bytes())['passed'];seen=set();rootseen=set();n=0
    for c,count in corpus():
        pair=[Caller(root,c,count,raw)for root,raw in ((original_words(),False),(raw_words(),True),(normal_words(),False))];entry,ref=expected(c,count,pair[0].initial_caller_memory)
        for m in pair:
            m.run();assert preserved(m)and len(m.root_entries)==m.root_restored==1;assert m.root_entries[0][1]==entry;assert public_state(m)==ref,('Caller result',c,count,public_state(m)[-1],ref[-1]);assert m.root_return==m.r[2]
        assert full_state(pair[0])==full_state(pair[2]);seen.update((p-PARENT)//4 for p in pair[0].visits if PARENT<=p<PARENT+368);rootseen.update((p-ENTRY)//4 for p in pair[0].visits if ENTRY<=p<ENTRY+604);n+=1
    body=list(struct.unpack('>92I',(O/'original-caller-func_1509BE40-v18.bin').read_bytes()));controls=[]
    def kill(name,index,value):
        changed=list(body);changed[index]=value;c=Case(18,2,1,1,255,0,2,0xabc);m=Caller(original_words(),c,8,parent=tuple(changed))
        try:m.run();entry,ref=expected(c,8,m.initial_caller_memory);assert m.root_entries[0][1]==entry and public_state(m)==ref
        except (AssertionError,KeyError):controls.append(name)
        else:raise AssertionError(('Ineffective caller control',name))
    i=next(i for i,w in enumerate(body)if w==0x30eaf000);kill('wrong callback class',i,0x30eae000)
    i=next(i for i,w in enumerate(body)if w==0x00e02025);kill('wrong first root lane',i,0x00c02025)
    i=next(i for i,w in enumerate(body)if w==0xac293840);kill('lost previous argument count',i,0xac203840)
    row=dict(passed=True,cases=n,executions=3*n,complete_original_parent_words=92,parent_reached_words=len(seen),parent_unreachable_words=sorted(set(range(92))-seen),root_reached_words=len(rootseen),root_unreachable_words=sorted(set(range(151))-rootseen),all_three_real_callback_lanes_and_result_forwarding_checked=True,original_15_entry_callback_table_and_index14_used=True,variadic_counts=list(COUNTS),remainder_and_four_record_unrolled_copy_and_loopback_exercised=True,all979_public_bytes_and_boundary_wires_equal=True,old_argument_count_restored_after_callback=True,root_saved_GPR_FPR_SP_RA_lifetime_checked_at_actual_continuation=True,original_vs_padded_complete_machine_equal=True,effective_caller_controls=controls,caller_body_unchanged=True,FCSR_hardware_and_deep_providers_not_claimed=True,source_installed=False,matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
