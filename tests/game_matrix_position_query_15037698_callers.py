"""Six actual incoming windows and their result branches, with the original helper."""
from dataclasses import replace
from pathlib import Path
import itertools,json,struct,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests.game_matrix_position_query_15037698_models import old,fp,bits,put,read,TABLE,MATRIX,RESULT
from tools.tests.game_matrix_position_query_15037698_programs import streams
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
TARGET=0x15037698;HELPER=0x15038468;BASE=0x800cc2d0;ACTOR=0x30000;NODE=0x40000
U=lambda x:x&0xffffffff
class Connected(old.Oracle):
    def record_call(self,target):
        if target==TARGET:
            actual=tuple(map(U,self.arguments(10)));self.calls.append((target,actual));self.events.append(('CALL',target,actual))
        else:super().record_call(target)
    def execute(self,w):
        if w>>26==17 and w>>21&31==20 and w&63==32:
            fs,fd=w>>11&31,w>>6&31;value,flags=fp.operation(self.f[fs],0,32,self.fcsr&3);self.f[fd]=value;self.fcsr=fp.update_fcsr(self.fcsr,flags);self.fp_events.append((32,self.f[fs]));self.r[0]=0
        else:super().execute(w)
WINDOWS=[(0x15037bc4,0x15037c0c,0x15037bfc,(0x15037c0c,0x15038080)),(0x15037da0,0x15037df0,0x15037dd8,(0x15037df0,0x15037df4)),(0x15037f84,0x15037fe0,0x15037fc8,(0x15037fe0,0x15037fe4)),(0x15038338,0x150383cc,0x150383a4,(0x150383cc,)),(0x1507342c,0x150734b4,0x150734a4,(0x150734b4,0x150734dc)),(0x15080114,0x150801a4,0x15080188,(0x150801a4,0x150801bc))]
def code(rom,start,end):return dict(zip(range(start,end,4),struct.unpack_from('>%dI'%((end-start)//4),rom,start-0x15000000+0x2d4b0)))
def main():
    rom=(R/'conker/conker.us.bin').read_bytes();programs=streams();leaf=code(rom,HELPER,HELPER+440);receipts=[];count=0
    for window,(start,end,call,ends)in enumerate(WINDOWS):
        body=code(rom,start,end);assert body[call]==0x0d40dda6;seen=set();observed=set();calls=0
        modes=(0,1,2,3,4,0xffffffff)if window<4 else(0,)
        for ordinal,(mode,rm,gate,angle)in enumerate(itertools.product(modes,range(4),range(3),(-17.,0.,17.,181.))):
            c=old.Case(mode=mode,fcsr=rm,phase=8*(ordinal&1),seed=ordinal%7,coefficient=bits(1.),returns=(bits(angle),bits(1.)),effects=(0,1,3,4)[ordinal%4]);h=old.STACK+c.phase;caller_h=h-152 if window==4 else h;index=ordinal%3
            memory=old.fixture(c);memory.update({h+i:0 for i in range(512,1024)})
            for j in range(24):
                for at in range(16):put(memory,MATRIX+64*j+4*at,bits(1. if at in(0,5,10,15)else 0.))
                for at,value in enumerate((1.,-2.,3.)):put(memory,MATRIX+64*j+48+4*at,bits(value))
            memory.update({RESULT+j:0xa5 for j in range(32)})
            for base,size in((ACTOR,1024),(NODE,64),(BASE+index*812,812)):
                memory.update({base+j:0 for j in range(size)})
            put(memory,TABLE+812*index,0 if gate==1 else MATRIX)
            # Real saved argument lanes and local values used in the first three windows.
            for at,value in[(0x168,mode),(0x160,bits(18.)),(0xF0,bits(3.)),(0xF4,bits(4.)),(0xF8,bits(5.)),(0x150,RESULT),(0x15C,index),(0x154,0),(0x158,1),(0x11C,bits(1000.)),(0xA8,mode),(0x9C,int(gate==2)),(0x90,bits(18.)),(0x84,0),(0x88,1)]:put(memory,caller_h+at,value)
            put(memory,NODE,0x12345678);put(memory,NODE+8,0);put(memory,ACTOR+0x1A8,5,2);put(memory,ACTOR+0x1AA,4,2)
            put(memory,0x800d1580,0);put(memory,0x800d154c,BASE+index*812);put(memory,BASE+index*812+0x318,ACTOR)
            for at,value in((0x2f8,3.),(0x2fc,4.),(0x300,5.)):put(memory,ACTOR+at,bits(value))
            machines=[]
            for target in programs:
                connected={**leaf,**dict(zip(range(TARGET,TARGET+488,4),target))};m=Connected(list(body.values()),c,memory,(0,0,0,0),entry=start,connected=connected)
                m.r[16]=NODE;m.r[17]=NODE;m.r[18]=RESULT;m.r[20]=RESULT;m.r[22]=mode;m.r[19]=812
                m.f[0]=bits(1.);m.f[2]=bits(1.);m.f[8]=bits(1000.);m.f[10]=bits(1.);m.f[12]=bits(0.);m.f[14]=bits(18.);m.f[16]=bits(3.);m.f[18]=bits(4.);m.f[20]=bits(5.);m.f[22]=bits(1.);m.f[24]=bits(0.);m.f[28]=bits(18.)
                if window==3:m.r[16]=ACTOR;m.r[17]=index;m.r[18]=RESULT;m.r[24]=3
                if window==5:m.r[17]=BASE+index*812;m.r[18]=BASE;m.r[20]=RESULT;m.f[22]=bits(1000.);m.f[24]=bits(18.);m.f[8]=bits(4.)
                m.code=WindowCode(m.code,m);m.code.ends=ends
                try:m.run();raise AssertionError('Caller did not reach its bounded continuation')
                except WindowBoundary:pass
                machines.append(m)
            a,b,z=machines
            assert a.memory==b.memory==z.memory,(window,ordinal,'complete caller memory')
            assert a.calls==b.calls==z.calls and a.call_observations==b.call_observations==z.call_observations,(window,ordinal,'call ABI')
            assert a.r[2]==b.r[2]==z.r[2]and a.fcsr==b.fcsr==z.fcsr and a.current_pc==b.current_pc==z.current_pc
            assert old.state(a,True)==old.state(z,True),(window,ordinal,'literal normalized state')
            actual=next(args for to,args in a.calls if to==TARGET);assert len(actual)==10 and actual[0]==index and actual[9]==mode
            assert actual[1:3]==((23,23)if window==4 else(0,0)if window==5 else(0,1))
            assert actual[3:6]==tuple(map(bits,(3.,4.,5.)))and actual[7]==bits(30. if window==4 else 18.),(window,ordinal,tuple(hex(x)for x in actual))
            assert actual[8]==int(gate==2 and window==3)
            seen|=a.visits&set(body);observed.add((a.current_pc,a.r[2]));count+=1;calls+=1
        receipts.append(dict(start=hex(start),end_exclusive=hex(end),actual_call=hex(call),continuations=[hex(x)for x in ends],cases=calls,executed_window_words=len(seen),window_words=len(body),unreached=[hex(x)for x in sorted(set(body)-seen)],outcomes=[(hex(pc),v)for pc,v in sorted(observed)]))
    row=dict(six_original_incoming_JAL_routes_checked=True,cases=count,executions=count*3,windows=receipts,original_110_word_angle_helper_connected=True,actual_ten_word_target_and_six_word_helper_interfaces=True,complete_memory_and_calls_results_and_modeled_FCSR_equal=True,normalized_literal_register_state_equal=True,full_parent_execution_claimed=False,raw_scratch_register_or_fault_or_hardware_claimed=False,source_installed=False,matching_credit=0)
    (O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
