"""Execute four real registry dispatches with independent prefix contracts."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOWS=(('func_15167B44',0x15167B4C,0x15167B68,0x15167B74,24,0x24,0,False),('func_15167E0C',0x151680D4,0x151680F4,0x15168100,32,0x48,255,False),('func_15168BAC',0x15168BAC,0x15168BCC,None,24,0xE4,0,True),('func_15169988',0x15169990,0x151699AC,0x151699B8,24,0x40,0,False))
TABLE=0x8008CA20

class Reached(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)

class Caller(Oracle):
    def record_call(self,t):
        assert t==ENTRY and self.r[4]==self.case.address,('wrong callback or pointer',hex(t),hex(self.r[4]),self.window)
        assert self.r[29]==self.root_SP
        self.root_memory=dict(self.memory);self.root_registers=self.r[:];self.root_floats=self.f[:];self.calls.append((t,(self.r[4],)));self.events.append(('CALL',t,(self.r[4],)))

def execute(words,c,window,rom,skip=False,bad=False):
    kind,start,call,end,frame,selector,skipped,complete=window;home=STACK+c.phase
    initial=fixture(c);initial[c.address+selector]=skipped if skip else 5
    registry=(O/'original-registry-v11.bin').read_bytes()
    for i,v in enumerate(registry):initial[TABLE+i]=v
    prefix=dict(initial)
    if complete:put(prefix,home-4,0xDEAD0000)
    elif not skip:put(prefix,home,c.address)
    m=Caller(words,c,initial);m.entry=start;m.window=kind;m.r[4]=c.address;m.r[5:8]=[U(c.seed+0xD0123405),U(c.seed+0xD0123406),U(c.seed+0xD0123407)]
    if not complete:m.r[29]=home-frame
    m.root_SP=home-frame;m.before=m.r[:];before=m.r[:];before_f=m.f[:]
    stop=end if not complete else 0x15168BE4
    at=start-0x15000000+0x2D4B0;last=stop;body=struct.unpack_from('>%dI'%((last-start)//4),rom,at);assert body[(call-start)//4]==0x0320F809
    m.code.update(zip(range(start,last,4),body))
    if bad:m.code[call+4]=0x24840004
    if not complete:
        m.code[end]=0;m.code=Reached(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:
        assert not complete and m.code.reached==end
    else:assert complete,'bounded caller return window not reached'
    assert m.calls==([]if skip else[(ENTRY,(c.address,))])
    if not skip:assert m.root_memory==prefix,('independent caller prefix memory contract',kind)
    want=prefix if skip else reference(prefix,c);assert wire(m.memory,c)==wire(want,c),(kind,c,'record wire after root')
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    if not skip:assert m.r[4]==c.address
    assert all(m.memory[a]==v for a,v in prefix.items()if not c.address<=a<c.address+0xF0),(kind,'parent frame/table/ticks or fences changed')
    return m,len(body)

def main():
    dest=O/'callers-v19.json';assert not dest.exists()
    for n in('interface-v11','objects-v24','model-v17'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    interface=json.loads((O/'interface-v11.json').read_bytes());rom=(R/'conker/conker.us.bin').read_bytes()
    for name,pin in interface['all_four_complete_indirect_parents'].items():
        p=O/('original-parent-'+name+'.bin');at=int(pin['ROM'],0);assert sha(p)==pin['SHA256']and p.read_bytes()==rom[at:at+4*pin['words']]and pin['canonical_parent_code_matches_original']
    truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/'candidate-v35-owner.o',FN),SYMBOLS);fit=bound_blob(*payload(O/'selected-v24-generated.o',FN),SYMBOLS);assert tuple(fit)==truth
    rows=[Case(),Case(mode=1,y=bits(170.),opacity=0),Case(mode=1,y=bits(169.75)),Case(mode=1,y=bits(170.25)),Case(mode=2,y=bits(170.),opacity=255),Case(mode=3,y=bits(170.),opacity=255),Case(mode=-1,y=bits(170.),opacity=255),Case(mode=2147483647,y=bits(170.),opacity=255),Case(mode=1,target=0,y=bits(0.)),Case(mode=1,target=1000,y=bits(1000.)),Case(mode=1,gate=256,cursor=0,y=bits(140.)),Case(mode=0,ticks=-1,y=bits(137.))]
    rows += [Case(cursor=cursor,limit=limit,y=bits(143.))for cursor,limit in itertools.product((-32768,-1,0,0x7F00,0x7FFF),(0,1,128,255))]
    counts={};runs=0;controls=[]
    for window in WINDOWS:
        count=0;length=None
        for j,c in enumerate(rows):
            for phase in(0,8):
                c=replace(c,seed=j*2+(phase==8),phase=phase)
                for words in(truth,raw,fit):m,length=execute(words,c,window,rom);runs+=1
                count+=1
        for phase in(0,8):
            for words in(truth,raw,fit):execute(words,replace(Case(),phase=phase),window,rom,skip=True);runs+=1
            count+=1
        try:execute(raw,rows[0],window,rom,bad=True)
        except AssertionError:controls.append(window[0])
        else:raise AssertionError(('ineffective actual delay argument corruption',window[0]))
        counts[window[0]]=dict(cases=count,authentic_words=length,JALR=hex(window[2]),return_PC=hex(window[2]+8),parent_frame=window[4],selector_offset=hex(window[5]),selector_zero_or_minus_one_skip_executed=True,complete_parent_executed=window[7])
    row=dict(passed=True,actual_registry='D_8008CA20[5]',all_four_original_and_canonical_parent_images_pinned=True,caller_windows=counts,total_cases=sum(r['cases']for r in counts.values()),original_raw_fitted_runs=runs,effective_actual_delay_argument_controls=controls,all_record_bytes_canaries_ticks_table_parent_frames_and_saved_ABI_equal=True,original_prefix_stores_independently_modeled=True,one_complete14word_parent_and_three_bounded_windows=True,complete_other_parent_execution_not_claimed=True,void_pointer_callback_API_supported=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
