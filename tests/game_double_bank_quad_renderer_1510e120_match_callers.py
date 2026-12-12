"""Connect the complete unchanged render parent and actual47-word range helper."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode
PARENT,RANGE,AFTER=0x151674F8,0x15168F84,0x1510E634
DESC=SYMBOLS['D_8008B4A8'];HEADS=SYMBOLS['D_800DCE50'];DEPTH=SYMBOLS['D_800DD190'];ITER=SYMBOLS['D_800DD198'];SECOND=RECORD+0x400

@dataclass(frozen=True)
class ParentCase(Case):
    row:int=0
    nodes:int=2
    draw_mode:int=1
    budget:int=1000
    selector:int=1

def parent_cases():
    for i,(row,nodes,mode,budget,kind,mutation,view)in enumerate(itertools.product((0,1),(0,1,2),(0,1,2),(3,1000),(0,1),(0,15,16,31),(0,0xFFFF))):
        yield ParentCase(active=int(i%4!=0),kind=kind,mode=2*(i&1),bank=i&1,opacity=(0,1,127,255)[i%4],view=view,pattern=i%8,mutation=mutation,phase=8*(i&1),seed=i%4,row=row,nodes=nodes,draw_mode=mode,budget=budget)
    for selector,phase in itertools.product((0,2,3,4,5,6,-1),(0,8)):yield ParentCase(selector=selector,phase=phase)

def merge_regions(regions):
    result=[]
    for p,n in sorted(regions):
        if result and p<=result[-1][0]+result[-1][1]:
            q,k=result[-1];result[-1]=(q,max(q+k,p+n)-q)
        else:result.append((p,n))
    return tuple(result)

PARENT_REGIONS=merge_regions([(p,2048 if p==OUTPUT else n)for p,n in REGIONS]+[(SECOND,314),(DESC,101*52),(HEADS,2*104*4),(DEPTH,1),(ITER,24),(SYMBOLS['D_800DD1B0'],0x80),(SYMBOLS['D_800BE9C8'],8),(SYMBOLS['D_800BEBA4'],4),(SYMBOLS['D_8003C8E0'],4),(SYMBOLS['D_800D2DAB'],1),(SYMBOLS['D_80089470'],64)])
def parent_wire(m):return b''.join(data(m,p,n)for p,n in PARENT_REGIONS)

@lru_cache(None)
def descriptor_bytes():
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,DESC,101*52);return elf[at:at+101*52]
@lru_cache(None)
def parent_words():return struct.unpack('>348I',(O/'original-parent-v25.bin').read_bytes())
@lru_cache(None)
def range_words():
    d,refs=payload(B/'conker/build/src/game_1944C0.c.o','func_15168F84');words=tuple(bound_blob(d,refs,SYMBOLS));assert len(words)==47
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,RANGE,188);assert elf[at:at+188]==struct.pack('>47I',*words)
    assert struct.pack('>47I',*words)==(R/'conker/conker.us.bin').read_bytes()[0x196434:0x1964F0]
    return words

@lru_cache(None)
def after_words():
    d,refs=payload(B/'conker/build/src/game/generated_13AE20.c.o','func_1510E634');words=tuple(bound_blob(d,refs,SYMBOLS))
    rom=(R/'conker/conker.us.bin').read_bytes();start=0x2D4B0+AFTER-0x15000000
    assert struct.pack('>%dI'%len(words),*words)==rom[start:start+len(d)]
    return words

def parent_fixture(c):
    m=fixture(c)
    for p,n in PARENT_REGIONS:
        for i in range(n):m.setdefault(p+i,(i*13+c.seed*11+7)&255)
    for i,v in enumerate(descriptor_bytes()):m[DESC+i]=v
    descriptor=DESC+75*52;assert read(m,descriptor+8)==ENTRY
    m[descriptor+0x30]=c.draw_mode
    for i in range(208):put(m,HEADS+4*i,0)
    m[DEPTH]=0
    for i in range(6):put(m,ITER+4*i,0xCC000000+i)
    for i in range(2):put(m,SYMBOLS['D_800BE9C8']+4*i,OUTPUT)
    put(m,SYMBOLS['D_800BEBA4'],c.budget);put(m,SYMBOLS['D_8003C8E0'],0);m[SYMBOLS['D_800D2DAB']]=0
    initial=data(m,RECORD,314)
    for i,v in enumerate(initial):m[SECOND+i]=v
    m[SECOND+0x120]=1-c.kind;put(m,SECOND+0x110,OWNER+0x200)
    for off,value in zip((0x114,0x118,0x11C),COORDS[(c.pattern+1)%4]):put(m,SECOND+off,bits(value))
    put(m,RECORD+8,SECOND if c.nodes==2 else 0);put(m,SECOND+8,0)
    put(m,HEADS+c.row*0x1A0+75*4,RECORD if c.nodes else 0)
    return m

class ParentCode(TrackedCode):
    def __getitem__(self,pc):
        m=self.owner
        if m.root_saved is not None and pc==m.root_saved[-1]:
            assert tuple(m.r[j]for j in(*range(16,24),28,29,30))==m.root_saved[0]
            assert m.r[31]==pc and tuple(m.f[20:])==m.root_saved[1]
            m.root_exits.append(m.snapshot());m.root_saved=None
        return super().__getitem__(pc)

class ParentMachine(Machine):
    def __init__(self,c,leaf,memory=None,parent=None):
        connected={ENTRY+4*i:w for i,w in enumerate(leaf)};connected.update({RANGE+4*i:w for i,w in enumerate(range_words())});connected.update({AFTER+4*i:w for i,w in enumerate(after_words())})
        super().__init__(parent_words()if parent is None else parent,c,parent_fixture(c)if memory is None else memory,entry=PARENT,connected=connected,arguments=(OUTPUT,U(c.selector),U(c.view),c.row))
        self.code=ParentCode(self.code,self);self.root_saved=None;self.root_entries=[];self.root_exits=[];self.called_roots=[];self.parent_events=[]
    def snapshot(self):return parent_wire(self.memory)
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(3)));assert a[1]in(RECORD,SECOND)and a[2]==U(H(self.case.view)),('Wrong registered draw ABI',a)
            assert self.r[31]in(0x15167800,0x151678B8)
            self.active_record=a[1];self.called_roots.append(a);self.root_entries.append(self.snapshot())
            self.root_saved=(tuple(self.r[j]for j in(*range(16,24),28,29,30)),tuple(self.f[20:]),self.r[31]);return
        if t==RANGE:
            a=tuple(map(U,self.arguments(3)));assert a[0]==U(self.case.selector)and a[1]!=a[2]and not((a[1]|a[2])&3)
            assert all(STACK-144<=p<STACK+16 for p in a[1:]);self.parent_events.append((t,(a[0],'first','last')));return
        if t==AFTER:
            a=tuple(map(U,self.arguments(3)));assert a[1]==75 and a[2]==U(H(self.case.view)),('Wrong actual after-hook ABI',a)
            self.parent_events.append((t,a));return
        super().record_call(t)
    def hook(self,t):
        super().hook(t)
        if t==SYMBOLS['func_150A7D00']and self.case.mutation&16:
            put(self.memory,self.active_record+8,0);self.after_wires[-1]=self.snapshot()

def parent_state(m):return(m.snapshot(),m.calls,m.boundary_wires,m.after_wires,m.called_roots,m.root_entries,m.root_exits,m.parent_events,m.r[2])

def main():
    dest=O/'callers-v30.json';assert not dest.exists();seen=set();rootseen=[set(),set(),set()];count=0;invocations=0;sites=set()
    for c in parent_cases():
        initial=parent_fixture(c);models=[ParentMachine(c,w,initial).run()for w in(original_words(),raw_words(),normal_words())];want=parent_state(models[0])
        for i,m in enumerate(models):
            assert preserved(m)and parent_state(m)==want,(i,c)
            assert m.memory[DEPTH]==0 and len(m.root_entries)==len(m.root_exits)==len(m.called_roots)
            rootseen[i]|={(p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+616}
        seen|={(p-PARENT)//4 for p in models[0].visits if PARENT<=p<PARENT+1392}
        if c.selector==1:
            assert len(models[0].called_roots)==c.nodes,(c,models[0].called_roots)
        else:assert not models[0].called_roots
        sites|={p for p in models[0].visits if p in(0x151677F8,0x151678B0)}
        count+=1;invocations+=len(models[0].called_roots)
    assert sites=={0x151677F8,0x151678B0}
    c=ParentCase(active=1,kind=0,nodes=2,draw_mode=1,mutation=16,budget=1000);truth=ParentMachine(c,original_words()).run();rejected=[]
    for label,index,word in [('wrong-first-draw-node-lane',(0x151677F4-PARENT)//4,0x02602825),('wrong-second-draw-node-lane',(0x151678AC-PARENT)//4,0x02602825),('lost-saved-next-node',(0x151677FC-PARENT)//4,0xAE200000)]:
        bad=list(parent_words());bad[index]=word;case=c if 'second'not in label else ParentCase(active=1,kind=0,nodes=2,draw_mode=0,mutation=16,budget=1000)
        try:m=ParentMachine(case,original_words(),parent=tuple(bad)).run();assert parent_state(m)==parent_state(ParentMachine(case,original_words()).run())
        except(AssertionError,KeyError):rejected.append(label)
        else:raise AssertionError(('Ineffective connected caller control',label))
    row=dict(passed=True,cases=count,executions=3*count,complete_parent_words=348,complete_original_range_helper_words=47,complete_original_actual_after_hook_words=len(after_words()),root_invocations_per_stream=invocations,both_real_draw_JALR_sites_checked=True,root_entry_and_exit_wires_and_saved_GPR_FPR_SP_RA_lifetime_checked=True,all_original_raw_padded_root_streams_with_literal_unchanged_parent=True,exact_public_bytes=sum(n for p,n in PARENT_REGIONS),parent_reached_words=len(seen),parent_unreached_words=sorted(set(range(348))-seen),root_reached_words=[len(s)for s in rootseen],root_unreached_words=[sorted(set(range(154))-s)for s in rootseen],valid_rows_views_empty_single_multi_node_budget_and_destroyed_links_checked=True,actual_class75_mode1_and_explicit_mode0_mode2_descriptor_fixtures=True,range_output_addresses_abstracted_after_aligned_distinct_frame_checks=True,effective_caller_controls=rejected,deep_matrix_resource_alpha_hardware_and_outer_callers_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
