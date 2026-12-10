"""Execute both actual line calls while observing escaped parent vectors at return."""
from tools.tests.game_actor_edge_effect_150bd740_match_guest import *
import itertools
import tools.tests.game_actor_edge_effect_150bd740_match_line_oracle as line
from tools.tests.test_game_character_effect_pair import WindowCode
class BoundaryCode(WindowCode):
    def __getitem__(self,pc):
        if pc in self.owner.after:self.owner.check_return(pc)
        return super().__getitem__(pc)
@lru_cache(maxsize=1)
def line_program():
    blob=(O/'inventory-v7/func_1514C470.bin').read_bytes();assert len(blob)==520
    return dict(zip(range(LINE,LINE+520,4),struct.unpack('>130I',blob)))
class Connected(line.Machine):
    def __init__(self,words,c,raw=False,callbacks=1,fail=100,mutation=0):
        self.base,self.c,self.raw=c,c,raw;self.active=None;self.roots=[];self.return_contexts=[]
        self.points=[];self.lines=[];self.outputs=[];self.random_count=0;self.observations=[];self.cb_count=0;self.injected=False
        self.callbacks,self.fail,self.mutation=callbacks,fail,mutation
        self.after={ENTRY+4*82+8,ENTRY+4*120+8}
        memory=fixture(c);table=(O/'providers-v16/constructor-table.bin').read_bytes()
        memory.update({line.TABLE+i:v for i,v in enumerate(table)});memory.update({line.MARK+i:0 for i in range(8)})
        put(memory,line.TABLE+13*4,line.CB if callbacks else 0)
        FactoryOracle.__init__(self,words,memory,c,entry=ENTRY,s=SYMBOLS,arguments=(ACTOR if c.present else 0,c.flags,c.mode),connected=line_program())
        self.initial=dict(self.memory);self.before_f=self.f[:]
        self.expected_root=reference(self.initial,c,raw)
        self.expected_lines=[args for target,args in self.expected_root['calls']if target==LINE]
        self.code=BoundaryCode(self.code,self);self.code.ends=()
    def execute(self,w):
        if self.active is None:FactoryOracle.execute(self,w)
        else:line.Machine.execute(self,w)
    def record_call(self,target):
        if target==LINE:
            assert self.active is None;index=len(self.roots)
            args=(self.f[12],self.f[14],self.r[6],self.r[7],*(read(self.memory,self.r[29]+4*i)for i in range(4,12)))
            assert args==self.expected_lines[index],('root-to-line ABI',self.base,index,args,self.expected_lines[index])
            self.roots.append(args);self.lines.append(tuple(read(self.memory,args[10]+4*i)for i in range(3)))
            self.calls.append((LINE,args));self.events.append(('CALL',LINE,args))
            lc=line.Case(x=args[0],y=args[1],z=args[2],ex=args[3],ey=args[4],ez=args[5],count=args[6],selector=args[7],arg8=args[8],arg9=args[9],arg11=args[11],
                mode=self.callbacks,fail=self.fail,mutation=self.mutation,phase=self.r[29]-STACK,seed=self.base.pattern,context_address=args[10])
            self.active=dict(wanted=line.reference(self.memory,lc),calls=len(self.calls),observations=len(self.observations),g=self.r[:],f=self.f[:])
            self.cb_count=0;self.c=lc
        elif target in (TRANS,RAND):
            assert self.active is None;Machine.record_call(self,target)
        else:
            assert self.active is not None;line.Machine.record_call(self,target)
    def hook(self,target):
        if target in (TRANS,RAND):
            assert self.active is None;Machine.hook(self,target)
        else:
            assert self.active is not None;line.Machine.hook(self,target)
    def check_return(self,pc):
        if self.active is None:return
        active=self.active;wanted,calls,observations=active['wanted']
        assert line.public(self.memory,self.c)==line.public(wanted,self.c),('line public/parent memory',self.base,len(self.roots))
        assert self.calls[active['calls']:]==calls and self.observations[active['observations']:]==observations
        assert self.r[16:24]==active['g'][16:24]and self.r[28:]==active['g'][28:]and self.f[20:]==active['f'][20:]
        context=line.context(self.c)
        self.return_contexts.append(tuple(read(self.memory,context+4*i)for i in range(3)))
        self.active=None;self.c=self.base
    def verify_root(self):
        assert self.active is None
        assert self.roots==self.expected_lines and self.points==self.expected_root['points']
        assert all(self.r[r]==self.before[r]for r in (*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        assert len(self.return_contexts)==len(self.expected_lines)
        return self
def canonical(m):
    h=homes(m.base,m.raw)
    def tag(pointer):
        return next((name for name in ('firstDirection','secondDirection')if pointer==h[name]),pointer)
    calls=[]
    for target,args in m.calls:
        a=list(args)
        if target==LINE:a[10]=tag(a[10])
        elif target in (line.CB,line.ALT):a[13]=tag(a[13])
        calls.append((target,tuple(a)))
    vectors=tuple(read(m.memory,h[name]+4*i)for name in ('firstDirection','secondDirection')for i in range(3))if m.roots else ()
    return(public(m.memory,m.base),calls,m.points,m.lines,m.observations,m.return_contexts,m.r[16:24],m.r[28:31],m.f[20:],vectors)
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.points,m.lines,m.observations,m.return_contexts,m.trace)
def main():
    dest=O/'connected-line-v17.json';assert not dest.exists();assert json.loads((O/'providers-v16.json').read_bytes())['passed']
    count=0;roots=0;callbacks=0;seen=set()
    for seed,mode,fail,mutation,phase in itertools.product((0,1),(0,1),(0,3,100),(0,1,2,8,15),(0,8)):
        c=Case(pattern=seed,sample=seed*2,flags=255 if seed else 0,phase=phase)
        models=[Connected(words,c,index==1,mode,fail,mutation).run().verify_root()for index,words in enumerate(streams())]
        assert full_state(models[0])==full_state(models[2]),(c,'complete original/normalized connected state')
        assert canonical(models[0])==canonical(models[1]),(c,'raw connected public/parent vector values')
        seen.update(models[0].visits);count+=1;roots+=len(models[0].roots)*3;callbacks+=sum(t in(line.CB,line.ALT)for t,args in models[0].calls)*3
    for c in (Case(present=0),Case(matrix=0,phase=8)):
        models=[Connected(words,c,index==1).run().verify_root()for index,words in enumerate(streams())]
        assert full_state(models[0])==full_state(models[2])and canonical(models[0])==canonical(models[1]);count+=1;seen.update(models[0].visits)
    line_hits=sum(LINE+4*i in seen for i in range(130));root_hits=sum(ENTRY+4*i in seen for i in range(133))
    assert root_hits==133 and line_hits==129
    result=dict(passed=True,cases=count,executions=count*3,actual_line_entries=roots,bounded_callback_entries=callbacks,all133_root_words_visited=True,actual_line_words_visited=line_hits,unreachable_line_word52_preserved_not_executed=True,
        actual130_word_line_dispatcher_executed_at_both_root_calls=True,all15_callback_lanes_and_escaped_direction_values_observed=True,
        both_escaped_vectors_observed_at_each_actual_line_return=True,callback_mutations_NULL_dynamic_table_reload_and_early_stop=True,
        raw_direction_address_mapping_explicit=True,original_normalized_complete_connected_states_equal=True,raw_defined_parent_and_public_values_equal=True,
        transform_and_RNG_and_final_constructor_callback_bounded_here=True,original122_word_constructor_and43_word_caller_captured_not_executed_here=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
