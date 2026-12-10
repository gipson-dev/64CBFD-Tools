"""Execute the authentic thirty-five-word caller window, without claiming its parent."""
from tools.tests.game_directed_model_150b0094_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import ast,itertools,re
WINDOW=0x15026d64;END=0x15029ba4;ROW=0x70000;POINTS=0x74000

def derive_reference():
    source=Path(__file__).with_name('game_directed_model_150b0094_match_guest.py').read_text();node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='reference')
    text=ast.get_source_segment(source,node).replace('def reference(initial,c):','def window_reference(initial,c,first,second):')
    text=re.sub(r'\bFIRST\b','first',text);text=re.sub(r'\bSECOND\b','second',text)
    scope=dict(globals());exec(compile(text,'<same-root-contract-with-explicit-caller-vector-addresses>','exec'),scope);return scope['window_reference']
window_reference=derive_reference()
def window():
    data=(O/'inventory-v3/func_150265CC.bin').read_bytes();assert len(data)==3451*4;at=WINDOW-0x150265cc
    blob=data[at:at+35*4];assert len(blob)==140;words=struct.unpack('>35I',blob);assert words[31]>>26==3 and words[32]==0xe7a406b8 and words[33:]==(0x10000b6e,0x24020001)
    return words

class Caller(Machine):
    def __init__(self,root,c):
        self.c=c;self.descriptors=[];self.orientations=[];self.copied=[];self.payloads=[];self.normal_input=None;self.normal_answer=None;self.root_calls=[]
        m=fixture(c);home=STACK+c.phase;m.update({home+i:(i*17+c.sample*31+165)&255 for i in range(256,2304)})
        first=((0,0,0),(32767,-32768,19),(-300,17,0))[c.sample];delta=((3,4,0),(0,0,-2),(1,2,2))[c.sample]
        for i,v in enumerate(first):put(m,ROW+2*i,v&65535,2)
        group=c.sample&1;index=c.sample;point=POINTS+68*index;put(m,SYMBOLS['D_800C3958']+4*group,POINTS)
        wanted_end=tuple(bits(float(v+(delta[i]if c.normalized else 0)))for i,v in enumerate(first));extra=bits(0.75)
        put(m,point,wanted_end[0]);put(m,point+4,fp(wanted_end[1],extra,'sub'));put(m,point+8,wanted_end[2]);put(m,point+0x38,extra);m[home+0x773]=c.flags&255
        code=dict(zip(range(ENTRY,ENTRY+4*len(root),4),root));code[END]=0
        FactoryOracle.__init__(self,window(),m,c,entry=WINDOW,s=SYMBOLS,arguments=(0,0,0,0),connected=code)
        self.r[3]=ROW;self.r[8]=group;self.r[24]=index;self.before_f=self.f[:]
        self.initial=dict(self.memory);expected=dict(self.initial)
        for i,v in enumerate(first):put(expected,home+0x6bc+4*i,bits(float(v)))
        end=(read(m,point),fp(read(m,point+0x38),read(m,point+4),'add'),read(m,point+8))
        for i,v in enumerate(end):put(expected,home+0x6b0+4*i,v)
        self.want=window_reference(expected,c,home+0x6bc,home+0x6b0)
        self.want['calls']=[(ENTRY,(home+0x6bc,home+0x6b0,c.flags&255,1))]+self.want['calls']
        self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def record_call(self,target):
        if target==ENTRY:
            args=tuple(self.arguments(4));self.root_calls.append(args);self.calls.append((target,args));self.events.append(('CALL',target,args));return
        Machine.record_call(self,target)
    def verify_window(self):
        v=self.want
        assert self.calls==v['calls']and self.descriptors==v['descriptors']and self.orientations==v['orientations']and self.copied==v['copied']and self.payloads==v['payloads'],(self.c,'caller/root protocol')
        assert public(self.memory,self.c)==v['memory'],(self.c,'caller/public state')
        assert self.r[2]==1 and all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
    def finish(self):
        try:self.run()
        except WindowBoundary:return self.verify_window()
        raise AssertionError('Caller boundary not reached')

def main():
    dest=O/'caller-window-v17.json';assert not dest.exists();count=0;seen=set()
    for norm,alloc,callback,flags,sample,phase in itertools.product((0,1),(0,1),(0,1),(0,128,255),range(3),(0,8)):
        c=Case(normalized=norm,allocated=alloc,callback=callback,flags=flags,context=1,sample=sample,phase=phase)
        models=[Caller(w,c).finish()for w in streams()];assert state(models[0])==state(models[1])==state(models[2]),c
        count+=1;seen.update(models[0].visits)
    hits=sum(WINDOW+4*i in seen for i in range(35));assert hits==35
    result=dict(passed=True,cases=count,executions=count*3,actual_caller_window_words=35,caller_words_visited=hits,root_words_visited=sum(ENTRY+4*i in seen for i in range(139)),
        original_root_call_and_delay_slot_executed=True,three_signed16_first_coordinates_and_indexed68_byte_second_record_executed=True,
        all4_actual_root_lanes_byte_flag_context1_and_parent_return1_observed=True,
        original_raw_normalized_complete_boundary_states_and_access_traces_equal=True,
        five_services_bounded_here_full3451_word_caller_and_unmatched_factory_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
