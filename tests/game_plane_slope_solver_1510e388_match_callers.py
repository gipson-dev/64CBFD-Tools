"""Connect the actual complete 43-word caller and all four original call windows."""
from tools.tests.game_plane_slope_solver_1510e388_match_model import *
from dataclasses import replace
from tools.tests.test_game_planar_direction_match import reference as prior_parent_reference,Boundary
from tools.tests.game_plane_slope_solver_1510e388_match_inventory import WINDOWS
PARENT=0x1510F820;SCALE=SYMBOLS['D_800A2D9C'];SAVED=(*range(16,24),28,29,30,31)
COUNTERS=(0,1,15,16,0xFFFFFFFF,0xFFFFFFF1,0xFFFFFFF0,0xFFFFFFEF,0x7FFFFFFF,0x80000000)
@dataclass(frozen=True)
class CallerCase(Case):
    parent_alias:int=0
def parent_arguments(c):
    a,b,unused,x,y=OUTPUT,OUTPUT+4,0xDEAD0001,OUTPUT+12,OUTPUT+16
    if c.parent_alias==1:b=a
    elif c.parent_alias==2:x,y=a,b
    elif c.parent_alias==3:x,y=b,a
    elif c.parent_alias==4:y=x
    elif c.parent_alias==5:x=SCALE
    elif c.parent_alias==6:y=SCALE
    elif c.parent_alias==7:a=SCALE
    return(*arguments(c)[:2],a,b,unused,x,y)
def parent_cases():
    for v,style,phase,alias,layout in itertools.product(tuple(geometry())[:96],range(4),(0,8),range(8),(0,1)):
        yield CallerCase(v,style=style,phase=phase,layout=layout,parent_alias=alias)
@lru_cache(None)
def scale_bytes():
    elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(elf).hexdigest()==pins['conker/build/conker.us.elf']
    at=elf_slot_offset(elf,SCALE,4);return elf[at:at+4]
def initial(c,args):
    m=fixture(c)
    for at in range(STACK-512,STACK+392):m.setdefault(at,(at*17+0xA5)&255)
    m.update({SCALE+i:v for i,v in enumerate(scale_bytes())})
    for i,v in enumerate(args[4:]):put(m,STACK+c.phase+16+4*i,v)
    return m
def public_wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)+bytes(m[SCALE+i]for i in range(4))
def root_wire(m,sp,args):
    return public_wire(m.memory)+b''.join(bytes(m.memory[p+i]for i in range(4))for p in args[2:])+bytes(m.memory[sp+i]for i in range(16))
class ConnectedCode:
    def __init__(self,code,owner):self.code,self.owner=code,owner
    def __contains__(self,pc):return pc in self.owner.ends or pc in self.code
    def __getitem__(self,pc):
        m=self.owner
        if pc==ENTRY:
            assert m.pending_root is None;args=tuple(m.r[4:8]);m.pending_root=(tuple(m.r[j]for j in SAVED),tuple(m.f[20:]),m.r[31],args,root_wire(m,m.r[29],args));m.root_entries.append(m.pending_root)
        elif m.pending_root is not None and pc==m.pending_root[2]:
            saved,fp,continuation,args,before_wire=m.pending_root;assert tuple(m.r[j]for j in SAVED)==saved and tuple(m.f[20:])==fp
            m.root_exits.append((args,m.r[2],continuation,root_wire(m,m.r[29],args)));m.pending_root=None
        if pc in m.ends:raise Boundary
        return self.code[pc]
class Connected(Machine):
    def __init__(self,words,memory,c,args,root,entry=PARENT,ends=()):
        super().__init__(words,memory,c,args,entry=entry,connected={ENTRY+4*i:w for i,w in enumerate(root)},ends=ends)
        self.pending_root=None;self.root_entries=[];self.root_exits=[];self.code=ConnectedCode(self.code,self)
@lru_cache(None)
def roots():
    fitted=tuple(bound_blob(*payload(O/'selected-v15-generated.o',FN),SYMBOLS));assert fitted==original_words()
    return(original_words(),raw_words(),fitted)
def full_parent():
    words=struct.unpack('>43I',(O/'original-parent-v20.bin').read_bytes());count=0;visits=[set(),set(),set()];rvisits=[set(),set(),set()];entries=[]
    for c in parent_cases():
        args=parent_arguments(c);memory=initial(c,args);v=vertices_for(memory,c);a,b=(0,0)if v is None else plane_components(v);expected=prior_parent_reference(memory,ParentCase(a,b,phase=c.phase),args);states=[]
        for i,root in enumerate(roots()):
            m=Connected(words,memory,c,args,root).run();assert public_wire(m.memory)==public_wire(expected),('complete_parent',i,c)
            assert len(m.calls)==len(m.root_entries)==len(m.root_exits)==1 and m.pending_root is None
            assert m.calls==[(ENTRY,(*args[:2],STACK+c.phase-4,STACK+c.phase-8))]
            assert m.root_entries[0][3]==(*args[:2],STACK+c.phase-4,STACK+c.phase-8)
            assert m.r[29]==STACK+c.phase and m.r[31]==0xDEAD0000
            visits[i]|=m.visits&set(range(PARENT,PARENT+172,4));rvisits[i]|=m.visits&set(range(ENTRY,ENTRY+684,4))
            state=(public_wire(m.memory),bytes(m.memory[STACK+c.phase+n]for n in range(8,28)),tuple(m.r[j]for j in SAVED),tuple(m.f[20:]),m.root_exits)
            states.append(state)
        assert states[0]==states[1]==states[2],('caller continuation',c);count+=1
    return dict(cases=count,executions=3*count,parent_words=43,parent_reachable=[len(v)for v in visits],parent_unreached=[i for i in range(43)if PARENT+4*i not in visits[0]],root_reachable=[len(v)for v in rvisits],all_root_entry_exit_wires_and_saved_GPR_FPR_SP_RA_equal=True,public_wire_bytes=260,prior_independent_parent_component_reference=True,output_and_live_scale_aliases=8,unused_output_unmapped=True)
def window_initial(c,index,counter):
    memory=initial(c,arguments(c));sp=STACK+c.phase;a,b=arguments(c)[:2]
    if index==0:put(memory,sp+0xD0,a);put(memory,sp+0xD4,b)
    elif index==1:put(memory,sp+0x114,a);put(memory,sp+0x118,b)
    elif index==2:put(memory,sp+0x70,a);put(memory,sp+0x6C,b)
    else:put(memory,sp+0xAC,a);put(memory,sp+0xC0,counter)
    return memory
def windows():
    count=0;entered=[0]*4;counter_values=set();root_visits=set();branch_outcomes=Counter()
    for index,(entry,end,ends,outputs)in enumerate(WINDOWS):
        words=struct.unpack('>%dI'%((end-entry)//4),(O/('original-window-v20-%08X.bin'%entry)).read_bytes())
        for number,(v,style,phase,layout)in enumerate(itertools.product(tuple(geometry())[:60],range(4),(0,8),(0,1,2))):
            c=Case(v,style=style,phase=phase,layout=layout);counter=COUNTERS[number%len(COUNTERS)];memory=window_initial(c,index,counter);states=[]
            a,b=arguments(c)[:2]
            if index==3:b=0;counter_values.add(counter)
            for i,root in enumerate(roots()):
                m=Connected(words,memory,c,arguments(c),root,entry,ends);m.f[0]=bits(.75);m.f[4]=bits(1.5);m.f[8]=bits(-2.5);m.f[12]=bits(1.25);m.f[16]=bits(-2.75);m.r[8]=0x87654321
                try:m.run()
                except Boundary:pass
                else:raise AssertionError('Actual caller window did not hit its bounded continuation')
                assert len(m.root_entries)==len(m.root_exits)==len(m.calls)==1 and m.pending_root is None
                expected_args=(a,b,STACK+c.phase+outputs[0],STACK+c.phase+outputs[1]);assert m.calls==[(ENTRY,expected_args)]and m.root_entries[0][3]==expected_args,(index,c,m.calls,expected_args)
                if index==0:assert m.f[14]==bits(-1.875)
                if index==1:assert m.r[8]==0x87654321
                if index==2:assert m.f[12]==bits(1.25)and m.f[16]==bits(-2.75)
                if index==3:
                    signed_counter=((counter^0x80000000)-0x80000000);quotient=abs(signed_counter)//16*(-1 if signed_counter<0 else 1);assert m.r[3]==((quotient or 1)&0xFFFFFFFF)
                root_visits|=m.visits&set(range(ENTRY,ENTRY+684,4));state=(public_wire(m.memory),bytes(m.memory[STACK+c.phase+n]for n in range(384)),tuple(m.r[j]for j in(*SAVED,2,3)if j!=31),m.r[31],tuple(m.f[20:]),m.root_exits);states.append(state)
            assert states[0]==states[1]==states[2],('window continuation',index,c)
            entered[index]+=1;branch_outcomes[states[0][-1][0][1]]+=1;count+=1
    assert len(counter_values)==len(COUNTERS)
    return dict(cases=count,executions=3*count,window_words=[13,10,10,18],cases_each=entered,all5_actual_direct_sites_connected=True,original_window_entry_and_branch_continuations_only=True,root_words_reached=len(root_visits),root_return_branch_outcomes=dict(branch_outcomes),all_root_saved_GPR_FPR_SP_RA_and_output_arguments_observed=True,live_T0_F12_F16_and_signed_counter_continuations_checked=True,signed_counter_words=sorted(counter_values),outer4_full_parents_not_claimed=True)
def main():
    dest=O/'callers-v25.json';assert not dest.exists()
    for n in('inventory-v20','guest-v14','owner-sdk-v18','objects-v15'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    parent=full_parent();(O/'complete-parent-v25.json').write_text(json.dumps(dict(passed=True,**parent),indent=2)+'\n')
    row=dict(passed=True,complete_parent=parent,four_original_windows=windows(),original_raw_padded_streams=True,all_public_bytes_compared_without_masks=True,root_entry_and_exit_wire_bytes=284,frozen_ELF_scale_and_root_payloads_cached_only=True,source_and_all_callers_unmodified=True,source_installed=False,matching_credit=0,hardware_deep_outer_parents_and_FCSR_not_claimed=True)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
