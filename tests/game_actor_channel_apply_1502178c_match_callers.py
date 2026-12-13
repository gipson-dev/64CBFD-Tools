"""Thirteen authentic caller windows; complete parents are pinned, not executed."""
from tools.tests.game_actor_channel_apply_1502178c_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
ROM=(R/'conker/conker.us.bin').read_bytes()
WINDOWS=(
 ('func_1501DE18',0x1501DEB8,5,0x1501DECC,'actor-group-all'),
 ('func_15020EC4',0x15021620,4,0x15021630,'lookup-group-index'),
 ('func_15022528',0x150225E8,5,0x150225FC,'lookup-group-index-2'),
 ('func_1502378C',0x15023808,5,0x1502381C,'actor-zero-all'),
 ('func_1504CB98',0x1504F6DC,2,0x1504F6E4,'prepared-zero-all'),
 ('func_1504CB98',0x1504FD30,7,0x1504FD4C,'actor-angle-store'),
 ('func_15052590',0x15052738,5,0x1505274C,'actor-zero-on-zero'),
 ('func_150528C8',0x15052ECC,5,0x15052EE0,'home-actor-zero-on-zero'),
 ('func_15058898',0x150588B4,5,0x150588C8,'actor-water-store'),
 ('func_150B12FC',0x150B145C,5,0x150B1470,'actor-zero-on-zero'),
 ('func_150B1484',0x150B17B4,5,0x150B17C8,'actor-zero-on-zero'),
 ('func_150B19E0',0x150B1B80,4,0x150B1B90,'actor-zero-all'),
 ('func_150E0BE0',0x150E0D60,5,0x150E0D74,'actor-zero-on-zero'),
)
ELF=(B/'conker/build/conker.us.elf').read_bytes();WATER_WORD=struct.unpack_from('>I',ELF,elf_slot_offset(ELF,0x80099488,4))[0]
def uses_defs(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return set(),set()
    if op==0:
        if fn in(0,2,3):return {rt},{rd}
        if fn in(4,6,7,32,33,34,35,36,37,38,39,42,43):return {rs,rt},{rd}
        if fn in(8,9):return {rs},{rd}if fn==9 else set()
        if fn in(16,18):return set(),{rd}
        if fn in(17,19):return {rs},set()
        if fn in(24,25,26,27):return {rs,rt},set()
        if fn==13:return set(),set()
    if op in(8,9,10,11,12,13,14):return {rs},{rt}
    if op==15:return set(),{rt}
    if op in(32,33,34,35,36,37,38):return {rs},{rt}
    if op in(40,41,42,43,46):return {rs,rt},set()
    if op in(49,53,57,61):return {rs},set()
    if op==17:
        if rs in(0,2):return set(),{rt}
        if rs in(4,6):return {rt},set()
        return set(),set()
    if op in(1,6,7,22,23):return {rs},set()
    if op in(4,5,20,21):return {rs,rt},set()
    if op in(2,3):return set(),{31}if op==3 else set()
    raise AssertionError(('unclassified post-call opcode',hex(w)))
def return_use(code,start):
    todo=[start];seen=set();terminals=[]
    while todo:
        pc=todo.pop()
        if pc in seen:continue
        seen.add(pc);assert pc in code,('left full parent',hex(pc));w=code[pc];used,defs=uses_defs(w);assert 2 not in used,('child result explicitly read',hex(pc),hex(w))
        if 2 in defs:terminals.append(('defined',hex(pc)));continue
        op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
        branch=op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8
        jump=op in(2,3)or op==0 and fn in(8,9)
        if branch or jump:
            delay=code[pc+4];u,d=uses_defs(delay);assert 2 not in u,('result read in parent delay',hex(pc+4))
            if 2 in d:
                terminals.append(('delay-defined',hex(pc+4)))
                likely=op in(20,21,22,23)or op==1 and bool(rt&2)or op==17 and rs==8 and bool(rt&2)
                if branch and likely:todo.append(pc+8)
                continue
            if op==3 or op==0 and fn==9:terminals.append(('next-call-clobber',hex(pc)));continue
            if op==0 and fn==8:terminals.append(('return-with-unspecified-V0',hex(pc)));continue
            if op==2:todo.append(((pc+4)&0xF0000000)|((w&0x3FFFFFF)<<2));continue
            offset=((w&65535)^32768)-32768;target=pc+4+4*offset
            if op==4 and rs==rt:todo.append(target)
            else:todo.extend((target,pc+8))
        else:todo.append(pc+4)
    return dict(visited=len(seen),no_explicit_read_before_redefinition_call_or_return=True,terminals=terminals)
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(3)));self.root_calls.append(a);self.calls.append((t,a));assert a==(expected_actor(self.case),U(self.case.group),U(self.case.index)),('actual caller arguments',a,self.case)
        else:super().record_call(t)
    def hook(self,t):
        root=self.calls.pop(0)
        try:super().hook(t)
        finally:self.calls.insert(0,root)
def execute(words,c,window):
    parent,start,n,end,kind=window
    selected=kind.startswith('lookup-group-index')
    c=replace(c,group=c.group if kind in('actor-group-all','lookup-group-index','lookup-group-index-2')else 0,index=c.pattern%2 if selected else -1,expected=1)
    initial=fixture(c);home=STACK+c.phase;put(initial,home+0xC8,c.group);put(initial,home+0x48,expected_actor(c))
    after_prefix=dict(initial)
    if kind=='actor-angle-store':put(after_prefix,actor(c)+0x40,mul(F(-32768 if c.pattern&1 else 17),F(.25)))
    if kind=='actor-water-store':put(after_prefix,actor(c)+0x118,WATER_WORD)
    expected,calls,obs=reference(after_prefix,c);m=Caller(words,initial,c);m.entry=start;m.root_calls=[]
    body=struct.unpack_from('>%dI'%n,ROM,start-0x15000000+0x2D4B0);assert body.count(0x0D4085E3)==1
    m.code.update(zip(range(start,start+4*n,4),body));m.code[end]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,)
    m.r[16]=actor(c);m.r[19]=c.group;m.r[20]=c.group;m.r[22]=U(c.index);m.r[2]=expected_actor(c)if selected else 0 if 'on-zero'in kind else 1
    if kind=='lookup-group-index-2':m.r[16]=U(c.index)
    if kind=='prepared-zero-all':m.r[4:7]=[expected_actor(c),0,0x13579BDF]
    if kind=='actor-angle-store':m.f[10]=U(-32768 if c.pattern&1 else 17);m.f[4]=F(.25)
    if kind=='actor-water-store':m.f[4]=WATER_WORD
    m.before_window=m.r[:];m.before_window_f=m.f[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing authentic caller boundary')
    assert public(m.memory)==public(expected),(parent,hex(start),c,'public')
    assert m.calls==[(ENTRY,(expected_actor(c),U(c.group),U(c.index))),*calls]and len(m.root_calls)==1,(parent,c,'calls')
    assert m.observations==obs,(parent,c,'complete actor call snapshots')
    assert all(m.r[i]==m.before_window[i]for i in(*range(16,24),28,29,30))and m.f[20:]==m.before_window_f[20:]and m.fcsr==c.fcsr,(parent,c,'saved window ABI')
    return m
def main():
    dest=O/'callers-v36.json';assert not dest.exists();truth,raw=roots();fitted=tuple(bound_blob(*payload(O/'selected-v33-generated.o',FN),SYMBOLS));assert truth==fitted
    prep=json.loads((O/'preparation-v3.json').read_bytes());parents={};windows=[]
    for parent,start,n,end,kind in WINDOWS:
        data=(O/('original-parent-'+parent+'.bin')).read_bytes();pin=prep['complete_parent_images'][parent];offset=int(pin['ROM'],0);assert len(data)==4*pin['words']and data==ROM[offset:offset+len(data)]and hashlib.sha256(data).hexdigest()==pin['SHA256']
        code=dict(zip(range(0x15000000+offset-0x2D4B0,0x15000000+offset-0x2D4B0+len(data),4),struct.unpack('>%dI'%pin['words'],data)))
        site=next(pc for pc in range(start,end,4)if code[pc]==0x0D4085E3);assert site+8==end
        use=return_use(code,end);parents[parent]=pin['words'];windows.append(dict(parent=parent,start=hex(start),words=n,end=hex(end),kind=kind,return_liveness=use))
    assert len(parents)==12 and len(windows)==13
    cases=[Case(count=0),Case(enabled=0),Case(lookup=0),Case(lookup=2),Case(gates=1),Case(kind=3),*[Case(seed=1,count=3,pattern=p,mutation=u,group=g,phase=8 if p&1 else 0)for p,u,g in itertools.product((0,1,3,6),(0,1,3,5,6),(0,1))if(p+u+g)%5==0]]
    checked=0
    for window in WINDOWS:
        for c in cases:
            a,b,f=[execute(w,c,window)for w in(truth,raw,fitted)]
            assert public(a.memory)==public(b.memory)==public(f.memory)
            assert(a.memory,a.r,a.f,a.trace,a.calls,a.hi,a.lo,a.fcsr)==(f.memory,f.r,f.f,f.trace,f.calls,f.hi,f.lo,f.fcsr);checked+=1
    row=dict(passed=True,cases=checked,runs=3*checked,authentic_windows=windows,complete_parent_count=12,all13_direct_calls_qualified=True,all_complete_parent_text_ROM_images_verified=True,three_full_word_O32_arguments_and_actual_delay_operations_equal=True,no_explicit_return_read_before_redefinition_next_call_or_parent_return=True,parent_unspecified_V0_returns_not_qualified=True,prepared_window_A0_A1_are_seeded_entry_preconditions=True,water_store_F4_seed_from_frozen_ELF=dict(VA='0x80099488',word=f'{WATER_WORD:08X}'),real_root_connected_opaque_providers_explicit=True,all_public_bytes_actor_call_snapshots_and_saved_window_ABI_equal=True,original_fitted_complete_states_equal=True,full_parent_execution_not_claimed=True,supplemental_assembly_input_retained=prep['supplemental_original_ASM_inputs'],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='authentic_windows'}),flush=True)
if __name__=='__main__':main()
