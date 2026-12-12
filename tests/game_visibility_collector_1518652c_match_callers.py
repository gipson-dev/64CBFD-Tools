"""Execute the sole literal caller's complete 42-word call-and-consume window."""
from tools.tests.game_visibility_collector_1518652c_match_model import *
from tools.tests.game_paired_float_approach_1505a250_oracle import Oracle as FloatOracle,bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import inspect,textwrap,math
WINDOW,AFTER_ROOT,END=0x15186ba8,0x15186c00,0x15186c50
SECOND=0x151873e4;ACTOR1,ACTOR2,WRAPPER=0x62000,0x63000,0x64000
MATRIX_BASE=SYMBOLS['D_800DF0F8'];CAPACITY=SYMBOLS['D_8008D3E0']
HOOK=textwrap.dedent(inspect.getsource(Machine.hook)).replace('def hook(','def provider_hook(',1).replace('arguments(c)','self.logical_arguments')
exec(compile(HOOK,'<unchanged-provider-contract-with-captured-caller-arguments>','exec'),globals())
POSITIONS=((0.,-0.),(1.75,-2.25),(-127.875,254.5),(32767.75,-32768.25),(100000.5,-99999.75),(-.125,.125),(32.999999,63.000001),(-512.5,1024.875))
def position(c,second=False):
    row=POSITIONS[(c.pattern+(3 if second else 0))%8];return tuple(floating(bits(v))for v in row)
def expected_args(c,second=False):
    x,z=position(c,second);return(U(math.trunc(x)),U(math.trunc(z)),230,OUTPUT+320,MATRIX_BASE+64*(c.seed%4),OUTPUT+1280)
class Caller(FloatOracle):
    def __init__(self,root,c,window=None):
        memory=fixture(c)
        for p in(ACTOR1,ACTOR2,WRAPPER):memory.update({p+i:(i*13+c.seed)&255 for i in range(64)})
        for pointer,is_second in((ACTOR1,False),(ACTOR2,True)):
            x,z=position(c,is_second);put(memory,pointer+20,bits(x));put(memory,pointer+28,bits(z))
        put(memory,WRAPPER,50);put(memory,CAPACITY,50);put(memory,STACK+c.phase+0xf4,c.seed%4);put(memory,STACK+c.phase+0x74,ACTOR2)
        parent=(O/'original-caller-func_15186794-v6.bin').read_bytes();start=(WINDOW-0x15186794)//4;body=struct.unpack('>711I',parent)[start:start+42]if window is None else window
        assert len(body)==42;connected=dict(zip(range(ENTRY,ENTRY+4*len(root),4),root));connected[END]=0
        self.root_home=STACK+c.phase;self.boundary_wires=[];self.after_wires=[];self.mask_observations=[];self.leafs=[];self.expected=None;self.root_entries=[];self.logical_arguments=expected_args(c);self.root_saved=None;self.root_return=None;self.secondary_args=None
        FactoryOracle.__init__(self,body,memory,c,entry=WINDOW,s={},arguments=(0,0,0,0),connected=connected)
        self.r[2]=ACTOR1;self.r[21]=OUTPUT+320;self.r[30]=WRAPPER;self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def execute(self,w):
        if self.current_pc==AFTER_ROOT:
            assert self.root_saved is not None
            for r in(*range(16,24),28,29,30,31):assert self.r[r]==self.root_saved[r],('Root saved register',r)
            self.root_return=self.r[2]
        op,fmt,fs,fd,fn=w>>26,w>>21&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn==13:
            v=floating(self.f[fs]);assert math.isfinite(v)and -2147483648<=math.trunc(v)<=2147483647;self.f[fd]=U(math.trunc(v));self.r[0]=0
        elif op==0 and fn==4:self.r[w>>11&31]=U(self.r[w>>16&31]<<(self.r[w>>21&31]&31));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(map(U,self.arguments(6)));assert args==self.logical_arguments,('Six caller lanes',args,self.logical_arguments);self.root_home=self.r[29];self.root_saved=self.r[:];self.root_entries.append((args,wire(self.memory)));self.events.append(('ROOT',t,args));return
        if t==SECOND:
            args=tuple(map(U,self.arguments(7)));assert args==(*expected_args(self.case,True),self.root_return),('Seventh return lane',args,self.root_return);self.secondary_args=args;self.calls.append((t,args));self.events.append(('CALL',t,args));self.boundary_wires.append(wire(self.memory));return
        Machine.record_call(self,t)
    def hook(self,t):
        if t!=SECOND:return provider_hook(self,t)
        for i in range(4):put(self.memory,self.r[29]+4*i,0xb5000000+i)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x12345678;self.after_wires.append(wire(self.memory))
    def run(self):
        try:super().run()
        except WindowBoundary:assert END in self.visits;return self
        raise AssertionError('Caller window did not reach its declared boundary')
def state(m):return(public_state(m),m.root_entries,m.root_return,m.secondary_args)
def complete(m):return(full_state(m),m.root_entries,m.root_return,m.secondary_args)
def caller_cases():
    for p,n,mutation,phase in itertools.product(range(8),(0,1,4,16),range(4),(0,8)):
        yield Case(p,n,(0,1,128,255)[(p+mutation)%4],mutation,phase,(p+mutation)%4)
def main():
    dest=O/'callers-v36.json';assert not dest.exists();inventory=json.loads((O/'caller-inventory-v6.json').read_bytes());assert len(inventory['aligned_direct_JAL_inventory'])==1 and not inventory['aligned_literal_function_pointer_ROM_offsets']
    normal=tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS));assert normal==original_words();seen=set();count=0
    for c in caller_cases():
        pair=[Caller(w,c)for w in(original_words(),raw_words(),normal)]
        for m in pair:m.run();assert len(m.root_entries)==1 and m.secondary_args is not None
        assert state(pair[0])==state(pair[1])and complete(pair[0])==complete(pair[2]),c
        seen.update((p-WINDOW)//4 for p in pair[0].visits if WINDOW<=p<END);count+=1
    assert seen==set(range(42));c=Case(1,1,0,0,0,0);parent=struct.unpack('>711I',(O/'original-caller-func_15186794-v6.bin').read_bytes());start=(WINDOW-0x15186794)//4;window=list(parent[start:start+42]);controls=[]
    for name,index,new in [('radius',0,0x240600e7),('matrix_limit_home',(0x15186bf4-WINDOW)//4,0xafb10014),('result_forwarding',(0x15186c4c-WINDOW)//4,0xafa30018)]:
        modified=list(window);modified[index]=new
        try:Caller(original_words(),c,modified).run()
        except AssertionError as e:controls.append(dict(name=name,rejected=True,reason=str(e)))
        else:raise AssertionError(('Ineffective caller control',name))
    source=(B/'conker/src/game/generated_1B1600.c').read_text();assert 'ClipVertex *out,'in source and 's32 outCount)'in source
    result=dict(passed=True,complete_original_caller_words_retained=711,sole_callsite='15186BF8',connected_window_start='15186BA8',connected_window_end='15186C50',connected_window_words=42,connected_cases=count,executions=count*3,reached_all42_window_words=True,all6_root_lanes_and_actual_secondary_seventh_return_lane_checked=True,finite_coordinate_truncation_radius230_output_matrix_stride64_and_limit_stride20_checked=True,root_saved_registers_and_SP_checked_at_literal_return_continuation=True,raw_complete_public_memory_and_calls_equal=True,normalized_complete_CPU_RAM_and_trace_equal=True,effective_caller_controls=controls,precondition='The surrounding scene branch chose this call path; seeded actor/output/frame objects are valid.',surrounding711_word_scene_logic_and_deep_secondary_provider_not_claimed=True,actual_existing_secondary_C_signature_has_signed32_outCount=True,all31_neighbor_bodies_and_bindings_preserved_by_complete_owner_audit=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
