"""Original two call windows, fullword/unsigned16 count sources and ignored result."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_vertex_color_collector_15012c84_reference as g
from tools.experiments.game_vertex_color_collector_15012c84_programs import *
from tools.tests.test_game_point_transform_match import put
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
class CallBoundary(Exception):pass
class Oracle(g.Oracle):
    def record_call(self,t):
        super().record_call(t)
        if self.stop_at_call:raise CallBoundary
def one(words,c,which,raw_count=None,stop=False,null=False):
    m=g.fixture(c);metadata=[(0x70000,32),(0x71000,32),(0x72000,4),(0x73000,32),(0x74000,4),(0x75000,0x200)]
    for p,n in metadata:m.update({p+i:0 for i in range(n)})
    parent=(O/'func_150127B0-original.bin').read_bytes();start,end=(0x150128ec,0x1501291c)if which==0 else(0x150129b0,0x150129d4)
    body=struct.unpack_from('>%dI'%((end-start)//4),parent,start-0x150127b0);code=dict(zip(range(ENTRY,ENTRY+596,4),words));code[end]=0;code[0x15012928]=0
    count=c.count if raw_count is None else raw_count;put(m,0x70004,0 if null else c.input);put(m,0x71004,count)
    put(m,0x72000,0x73000);put(m,0x74000,0x75000);put(m,0x75000+0xa0+0x28,c.input);put(m,0x75000+0xa0+0x16,count,2)
    q=Oracle(body,c,memory=m,entry=start,connected=code);q.stop_at_call=stop
    if which==0:q.r[17]=0x70004;q.r[21]=0x71000;q.r[19]=4;q.r[23]=g.PTR;q.r[16]=g.PTR+4;q.r[18]=3;q.r[30]=g.COUNTER
    else:q.r[18]=0x72000;q.r[17]=2;q.r[2]=0x74000;q.r[16]=0xa0;q.r[30]=g.COUNTER
    q.code=WindowCode(q.code,q);q.code.ends=(end,0x15012928)
    caught=None
    try:q.run();raise AssertionError('missed original window boundary')
    except(WindowBoundary,CallBoundary)as e:caught=type(e).__name__
    if stop:
        expected_count=count if which==0 else count&65535;assert q.calls==[(ENTRY,(c.input,expected_count))]and caught=='CallBoundary';return q
    expected=dict(q.initial)
    if which==0:put(expected,g.PTR+4,0 if null else g.read(expected,g.PTR)+3*c.cursor)
    else:put(expected,0x73002,c.cursor,2)
    if null:assert not q.calls
    else:
        pub,_,failure=g.reference(expected,c);assert failure is None and g.public(q.memory)==pub,(c,which)
        assert q.calls==[(ENTRY,(c.input,c.count))]
    if null:assert g.public(q.memory)==g.public(expected)
    return q
def main():
    target_packet.prepare()
    ws=streams();count=0
    for which,n,cursor,phase in itertools.product((0,1),(0,1,2,3,4,5,8,9),(0,65534,65535),(0,8)):
        c=g.Case(count=n,cursor=cursor,phase=phase);a,b=[one(w,c,which)for w in ws];assert g.state(a)==g.state(b);count+=2
    for which,value in itertools.product((0,1),(0x12340005,0x80000001,0xffff0000,0xffffffff)):
        c=g.Case(count=0);a,b=[one(w,c,which,raw_count=value,stop=True)for w in ws];assert g.state(a)==g.state(b);count+=2
    for w in ws:one(w,g.Case(count=3),0,null=True);count+=1
    q=dict(executions=count,complete_original_parent_channel_census_words=309,executed_call_windows_words=[12,9],both_original_JALs_executed=True,fullword_and_unsigned16_count_sources_checked=True,width_probes_stop_at_call_not_full_huge_runs=True,full_parent_execution_claimed=False,source_installed=False,matching_credit=0)
    (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
