"""Two original incoming windows, with their complete renderer calls and returns."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests import game_menu_resource_render_151edbdc_models as e
from tools.tests import game_menu_resource_render_151edbdc_fp as fp
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOWS=((0x151eb6e4,0x151eb720),(0x151eb740,0x151eb764));rom=(p.R/'conker/conker.us.bin').read_bytes();SCALES=(p.SYMBOLS['D_800ABAE0'],p.SYMBOLS['D_800ABAE4'])
class Connected(e.Machine):
    def __init__(self,words,c,route,integer):
        start,end=WINDOWS[route];window=struct.unpack_from('>%dI'%((end-start)//4),rom,start-0x15000000+0x2d4b0);memory=e.fixture(c);e.put(memory,e.STACK+c.phase+0x8c,0xa5a5a5a5);e.put(memory,SCALES[route],c.scale);helpers=dict(zip(range(e.ENTRY,e.ENTRY+880,4),words));helpers[end]=0;super().__init__(window,c,memory,entry=start,connected=helpers);self.r[16]=c.pointer;self.r[5]=e.OWNERS[0];self.r[4]=c.pointer;self.r[8]=integer;self.code=WindowCode(self.code,self);self.code.ends={end};self.incoming=[];self.initial=dict(self.memory);self.parent_fp=[]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and (fmt==20 and fn==32 or fmt==16 and fn==0):
            a,b=self.f[fs],0 if fn==32 else self.f[ft];value,self.fcsr=fp.calc(fn,a,b,self.fcsr);self.f[fd]=value;self.parent_fp.append((fn,a,b))
        else:super().execute(w)
    def record_call(self,t):
        if t==e.ENTRY:self.incoming.append((tuple(map(e.U,self.arguments(5))),self.fcsr))
        else:super().record_call(t)
    def run(self):
        try:super().run()
        except WindowBoundary:return self
        raise AssertionError('Original continuation not reached')
def main():
    count=0;coverage=[set(),set()];programs=e.streams()
    for route in range(2):
        for integer in(0,1,10,80,0x7fffffff,0x80000000,0xffffffff):
            for rm in range(4):
                for effects in(0,63):
                    c=e.Case(count=4,countdown=1,selected=1,failure=(integer&1),effects=effects,fx=fp.bits(.625),scale=fp.bits(1.25),phase=8*(integer&1),fcsr=rm,seed=count);ms=[Connected(w,c,route,integer).run()for w in programs]
                    csr=rm
                    if route==0:x,csr=fp.calc(32,integer,0,csr);x,csr=fp.calc(0,x,fp.bits(-10.),csr);y=0xc2a60000
                    else:x,y=fp.bits(70.),fp.bits(80.)
                    args=(c.pointer,e.OWNERS[0],x,y,c.scale);want=e.reference(replace(c,fcsr=csr),ms[0].initial,args)
                    for q in ms:
                        assert q.incoming==[(args,csr)];assert q.observable()==want;assert q.r[16]==want['result']and q.r[29]==e.STACK+c.phase and e.read(q.memory,e.STACK+c.phase+0x8c)==integer
                    a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.hi,a.lo,a.trace,a.calls,a.observations,a.incoming)==(b.memory,b.r,b.f,b.fcsr,b.condition,b.hi,b.lo,b.trace,b.calls,b.observations,b.incoming);coverage[route]|=a.visits&set(range(*WINDOWS[route],4));count+=1
    assert list(map(len,coverage))==[15,9]
    row=dict(cases=count,executions=count*3,original_incoming_window_words=[15,9],all_window_words_reached=True,five_o32_words_and_incoming_stack_float_transport=True,first_caller_integer_conversion_and_add_all_four_rounding_modes=True,returned_cursor_consumed_into_parent_s0_and_saved_t0_reloaded=True,original_and_normalized_physical_state_and_all_three_semantic_results_equal=True,whole_unrecovered_561_word_parent_execution_claimed=False,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
