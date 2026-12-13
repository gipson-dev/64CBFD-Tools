"""Real indirect dispatcher window and constructor/registration ABI evidence.

Complete original parents are pinned. Windows qualify argument transport,
output interpretation and the remove/continue branch, not complete audio flow.
"""
from tools.tests.game_sequence_sound_callback_150238d8_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import inspect,re
START=0x10011848;REMOVED=0x1001188C;KEPT=0x100118A0
class ReachedCode(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)
src=inspect.getsource(reference).replace('def reference(initial,c):','def caller_reference(initial,c,actual_args):').replace('arguments(c)','actual_args');exec(compile(src,'<same-independent-reference-with-authentic-output-addresses>','exec'),globals())
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(7)));assert a==self.actual_args,(a,self.actual_args);self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
def execute(words,c,rom):
    initial=fixture(c);initial.update({STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(512,528)});home=STACK+c.phase;args=(RECORD,home+0xB0,home+0xB4,home+0xBC,home+0xA8,home+0xA0,home+0xA6)
    put(initial,RECORD+20,ENTRY);put(initial,RECORD+16,c.flags|0x10);put(initial,home+0xC8,0);put(initial,home+0xA6,0x1020,2)
    for off in(0xA0,0xA8,0xB0,0xB4,0xBC):put(initial,home+off,0x13570000+off)
    want,calls,result,writes=caller_reference(initial,c,args);m=Caller(words,c,initial);m.actual_args=args;m.entry=START;m.r[16]=RECORD;m.r[17]=c.flags|0x10;m.r[30]=RECORD
    before=m.r[:];before_f=m.f[:];window=struct.unpack_from('>17I',rom,START-0x10000000);assert window[13]==0x0040F809 and window[14]==0x03D92021 and window[15]==0x10400006
    m.code.update(zip(range(START,REMOVED,4),window));m.code[REMOVED]=m.code[KEPT]=0;m.code=ReachedCode(m.code,m);m.code.ends=(REMOVED,KEPT)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No authentic dispatcher boundary')
    assert public(m.memory)==public(want)and m.calls==[(ENTRY,args),*calls]
    assert m.r[2]==result and m.code.reached==(REMOVED if result else KEPT)
    assert read(m.memory,args[2])==read(want,args[2])and read(m.memory,args[6],2)==read(want,args[6],2)
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    assert m.r[31]==0x10011884
    allowed=set(range(home,home+28))|set(range(args[2],args[2]+4))|set(range(args[6],args[6]+2))
    assert all(m.memory[p]==initial[p]for p in range(home,home+512)if p not in allowed)
    return m
def pin_parents(rom):
    rows={}
    for name,asm in(('func_15029BB8',B/'conker/asm/50D80.s'),('func_1000FA64',B/'conker/asm/nonmatchings/init_EB00/func_1000FA64.s'),('func_10011624',B/'conker/asm/nonmatchings/init_EB00/func_10011624.s')):
        text=asm.read_text();match=re.search(r'glabel '+name+r'\n[\s\S]*?endlabel '+name,text);assert match,name
        words=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',match[0]);data=b''.join(struct.pack('>I',int(w,16))for _,_,w in words);offset=int(words[0][0],16);assert data==rom[offset:offset+len(data)]
        p=O/('original-parent-'+name+'.bin')
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
        rows[name]=dict(ROM=hex(offset),words=len(words),SHA256=sha(p))
    return rows
def constructor_window(rom,c):
    start=0x1000FB38;end=0x1000FBA0;callee=0x10019AB0 # alCents2Ratio
    class Constructor(Oracle):
        def record_call(self,t):
            assert t==callee,hex(t);a=tuple(map(U,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a))
        def hook(self,t):assert t==callee
    m=Constructor((),c);m.entry=start;m.r[16]=RECORD;h=STACK+c.phase
    # These are the constructor's real homed 12-word arguments (frame 0x28).
    args=(0x1020,U(-32768),32767,U(-7),65535,0x7D00,0x7918,ENTRY,STATE,0,0,U(-1200))
    for i,v in enumerate(args):put(m.memory,h+0x28+4*i,v)
    m.code.update(zip(range(start,end,4),struct.unpack_from('>26I',rom,start-0x10000000)));m.code[end]=0;m.code=ReachedCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No constructor window boundary')
    expected={0:(0x1020,2),2:(0x8000,2),4:(32767,2),6:(0xFFF9,2),8:(0x7D00,2),10:(0x7918,2),12:(65535,4),20:(ENTRY,4),24:(STATE,4),28:(0,4),34:(0,1),35:(0,1),36:(0,2)}
    for off,(value,n)in expected.items():assert read(m.memory,RECORD+off,n)==value,(off,value,read(m.memory,RECORD+off,n))
    assert m.calls==[(callee,(U(-1200),))];return args
def registration_window(rom,c):
    start=0x15029EF4;end=0x15029F20;callee=0x1000FA64
    class Registration(Oracle):
        def record_call(self,t):
            assert t==callee;self.calls.append((t,tuple(map(U,self.arguments(12)))))
        def hook(self,t):self.r[2]=0xABCD
    m=Registration((),c);m.entry=start
    for reg,value in((4,0x1020),(5,U(-32768)),(6,32767),(7,U(-7)),(3,STATE),(11,ENTRY),(12,0),(13,U(-1200)),(15,65535),(24,0x7D00),(14,0x80000000)):m.r[reg]=value
    m.code.update(zip(range(start,end,4),struct.unpack_from('>11I',rom,start-0x15000000+0x2D4B0)));m.code[end]=0;m.code=ReachedCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No registration boundary')
    assert len(m.calls)==1 and m.calls[0][1]==constructor_window(rom,c);return True
def main():
    dest=O/'callers-v17.json';assert not dest.exists()and json.loads((O/'objects-v14.json').read_bytes())['passed'];rom=(R/'conker/conker.us.bin').read_bytes();parents=pin_parents(rom)
    truth=struct.unpack('>182I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v14-generated.o',FN),SYMBOLS));assert fitted==truth
    rows=[Case(stop=1,current=10,end=10),Case(flags=128),Case(generation=4),Case(table=0),Case(remaining=0),Case(remaining=65535,fadein=30),Case(remaining=5,fadeout=30),Case(remaining=100,fadein=30),Case(remaining=1,step=-2147483648),Case(fading=1,rate=0),Case(fading=1,rate=128),Case(step=0,remaining=0,fadeout=30)]
    checked=0
    for j,c in enumerate(rows):
        for g,p in itertools.product((0,1),(0,8)):
            c=replace(c,seed=j,group=g,phase=p,channel=(0,128,255)[j%3],pattern=j%4);a,b,f=[execute(words,c,rom)for words in(truth,raw,fitted)];assert(a.memory,a.r,a.f,a.hi,a.lo,a.trace,a.calls,a.current_pc)==(f.memory,f.r,f.f,f.hi,f.lo,f.trace,f.calls,f.current_pc);checked+=1
    for phase in(0,8):registration_window(rom,Case(phase=phase))
    row=dict(passed=True,cases=checked,runs=3*checked,complete_original_parents=parents,actual_dispatcher_window_words=17,actual_JALR_delay_and_seven_output_arguments_checked=True,actual_remove_continue_return_branch_checked=True,all_public_bytes_volume_soundId_parent_frame_and_saved_ABI_equal=True,original_fitted_complete_literal_states_equal=True,registration_window_words=11,constructor_field_store_window_words=26,registration_and_constructor_windows_per_phase=2,callback_word8_and_state_word9_transport_checked=True,complete_parents_frozen_not_fully_executed=True,full_audio_lifecycle_hardware_or_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
