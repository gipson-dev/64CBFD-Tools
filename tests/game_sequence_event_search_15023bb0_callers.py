"""Two complete original callers with real search streams and bounded color service."""
from dataclasses import dataclass
import itertools,json,struct
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests import game_sequence_event_search_15023bb0_semantics as g
from tools.tests import game_sequence_event_search_15023bb0_guest as qualified
DRAW=0x1517ee40;PALETTE=0x80084110;COMMANDS=0xa0000
CALLERS=(('func_1501DAAC',0x1501daac,219),('func_15023264',0x15023264,86))
@dataclass(frozen=True)
class Case(g.Case):
    kind:int=0;active:int=1;fallback_type:int=1;caller:int=0
def fixture(c):
    m=g.fixture(c)
    m.update({0x800c3c80+i:(i*13+0x6a)&255 for i in range(0x30)})
    m.update({PALETTE+i:(i*17+11)&255 for i in range(-384,384)})
    m.update({COMMANDS+i:0 for i in range(16)})
    m[g.SYMS['D_800C363A']+c.slot]=c.active
    for slot in (0,1):g.put(m,g.SYMS['D_800C35F0']+4*slot,COMMANDS)
    g.put(m,COMMANDS,c.fallback_type,2)
    if c.kind:
        for i,value in enumerate((30,14,104,68,119,1,0),4):
            at=g.DATA+i*8;m[at]=3 if c.kind==3 else 5;m[at+1]=(0,0,1,0,255,0,1)[i-4];g.put(m,at+2,value,2);m[at+4]=0;m[at+5]=(c.kind-1)&1;g.put(m,at+6,1 if c.kind==1 else 0,2)
        g.put(m,g.DATA+2,0x8000 if c.kind==1 else 30,2)
    return m
def body(caller):
    name,entry,n=CALLERS[caller];blob=(p.O/('original-caller-'+name+'.bin')).read_bytes();meta=next(row for row in json.loads((p.O/'original-callers.json').read_bytes()) if row['function']==name);assert p.hashlib.sha256(blob).hexdigest()==meta['SHA256'] and len(blob)==n*4
    return list(struct.unpack('>'+str(n)+'I',blob)),entry
class Machine(g.Machine):
    def __init__(self,c,target):
        self.case=c;self.search_args=[];self.search_sites=[];self.model=target is None;words,entry=body(c.caller)
        code=dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target)) if target is not None else {}
        super().__init__(words,c,initial=fixture(c),entry=entry,connected=code,args=(c.slot,0x87654321))
        self.caller_home=g.STACK+c.phase;self.search_home=self.caller_home-128
    def record_call(self,target):
        assert target in (g.ENTRY,DRAW)
        args=tuple(map(g.U,self.arguments(11 if target==g.ENTRY else 6)))
        if target==g.ENTRY:
            self.search_args.append(args);self.search_sites.append(self.r[31]-8)
            assert args[0]==g.DATA+24 and args[2]==0 and args[10]==self.case.slot
            assert args[3]==self.search_home+(0x74 if self.case.caller==0 else 0x6c)
            assert args[1]==(5 if self.case.caller==0 else 3)
        self.calls.append((target,args));self.events.append(('CALL',target,args))
    def hook(self,target):
        args=self.calls[-1][1]
        if target==g.ENTRY:
            assert self.model
            c=g.replace(self.case,tag=g.S(args[1]),index=g.S(args[2]),check=g.S(args[4]),value=g.S(args[5]),check4=g.S(args[6]),value4=g.S(args[7]),check5=g.S(args[8]),value5=g.S(args[9]),slot=g.S(args[10]))
            expected,value,_=g.reference(self.memory,c,output_override=args[3],previous_override=args[0]);g.put(expected,self.search_home+12,args[3]);self.memory.clear();self.memory.update(expected)
        else:
            assert len(args)==6;value=0x1234abcd
            for i in range(4):self.put(self.r[29]+4*i,0xa5000000+i,4)
            self.f[:20]=[0xa7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa6000000+reg
        self.r[2]=g.U(value)
def observable(m):
    # The model omits only the search callee's two saved-register stack words.
    lo=m.search_home-16;hi=m.search_home
    return ({a:v for a,v in m.memory.items() if not lo<=a<hi},m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.search_args,m.search_sites)
def corpus():
    for caller,slot,pattern,kind,active,root,phase,fallback in itertools.product((0,1),(0,1),(0,3,5,7),(0,1,2,3),(0,1),(0,1),(0,8),(0,1)):
        yield Case(caller=caller,slot=slot,pattern=pattern,kind=kind,active=active,root=root,phase=phase,limit=12,fallback_type=fallback)
def main():
    programs=qualified.streams();cases=list(corpus());target_entries=0;visited=set();sites=set();caller_words=set();colors=0
    for i,c in enumerate(cases):
        model=Machine(c,None).run();runs=[Machine(c,words).run() for words in programs]
        assert all(observable(m)==observable(model) for m in runs),('Original caller/model',c)
        assert qualified.state(runs[0])==qualified.state(runs[2])==qualified.state(runs[3])
        target_entries+=sum(len(m.search_args) for m in runs);sites.update(runs[0].search_sites);visited.update(runs[0].visits);colors+=sum(t==DRAW for t,_ in runs[0].calls)
        name,entry,n=CALLERS[c.caller];caller_words.update((name,(at-entry)//4) for at in runs[0].visits if entry<=at<entry+n*4)
        if (i+1)%256==0:print(json.dumps(dict(caller_cases_completed=i+1)),flush=True)
    expected_sites={int(v,16) for row in json.loads((p.O/'original-callers.json').read_bytes()) if row['function'] in {r[0] for r in CALLERS} for v in row['call_sites']};assert sites==expected_sites and len(sites)==7 and colors>0,(sites,expected_sites,colors)
    report=dict(function=p.FN,full_original_callers=[dict(function=n,words=w) for n,e,w in CALLERS],cases=len(cases),target_entries=target_entries,connected_caller_executions=4*len(cases),independent_reference_caller_executions=len(cases),actual_call_sites_exercised=sorted(hex(a) for a in sites),eleven_word_arguments_and_used_return_output_checked=True,all_memory_except16byte_callee_private_frame_equal=True,complete_literal_guarded_caller_states_equal=True,bounded_color_service_occurrences=colors,color_rendering_or_full_native_callers_not_claimed=True,other48_census_call_sites_and_three_large_callers_not_executed=True,original_caller_words_visited=len(caller_words),source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
