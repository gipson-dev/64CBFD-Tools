"""Independent concrete branch-likely discrimination using the existing oracle."""
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
from types import SimpleNamespace
import json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_angle_pair_15038468_programs import ENTRY, ANGLE, COEFFICIENT, streams
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
bits=lambda v:struct.unpack('>I',struct.pack('>f',v))[0]
floating=lambda v:struct.unpack('>f',struct.pack('>I',v))[0]
FIRST,SECOND=0x50000,0x50010
class Oracle(FactoryOracle):
    def __init__(self,words,mode,phase):
        c=SimpleNamespace(phase=phase)
        memory={STACK+phase+i:(i*17+165)&255 for i in range(-512,512)}
        for base in (FIRST,SECOND,COEFFICIENT):memory.update({base+i:0xa5 for i in range(16)})
        put(memory,FIRST,bits(181.));put(memory,SECOND,bits(17.));put(memory,COEFFICIENT,bits(1.))
        args=(FIRST,SECOND,bits(3.),bits(4.),bits(5.),mode)
        super().__init__(words,memory,c,entry=ENTRY,arguments=args)
        self.before_gpr=self.r[:];self.before_fpr=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,2,4,7,60):
            a=floating(self.f[fs]);b=floating(self.f[ft])
            if fn==60:self.condition=a<b
            elif fn==7:self.f[fd]=self.f[fs]^0x80000000
            else:
                value=a+b if fn==0 else a-b if fn==1 else a*b if fn==2 else math.sqrt(a)
                self.f[fd]=bits(value)
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,target):
        assert target==ANGLE
        self.calls.append((target,(self.f[12],self.f[14])))
    def hook(self,target):
        assert target==ANGLE
        value=bits(181. if len(self.calls)==1 else 17.)
        for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
        for j in (1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
        self.f[:20]=[0x3f000000+j for j in range(20)];self.f[0]=value
def main():
    target_packet.prepare()
    original,raw,normalized=streams();rows=[]
    for mode in (0,1,2,3,4,0xffffffff):
        for phase in (0,8):
            models=[Oracle(w,mode,phase).run()for w in (original,raw,normalized)]
            for m in models:
                assert(read(m.memory,FIRST),read(m.memory,SECOND))==(bits(-179.),bits(17.))
                assert all(m.r[i]==m.before_gpr[i]for i in (*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.before_fpr[20:]
            assert all(m.memory==models[0].memory and m.calls==models[0].calls for m in models)
            ordinary=list(original);assert ordinary[86]==0x45020006;ordinary[86]&=~(2<<16)
            bad=Oracle(ordinary,mode,phase).run()
            assert read(bad.memory,FIRST)==bits(-343.)
            rows.append(dict(mode=hex(mode),phase=phase,retail_first=-179,retail_second=17,ordinary_branch_control_first=-343))
    q=dict(cases=len(rows),streams=3,executions=len(rows)*4,correct_branch_likely_first=-179,incorrect_ordinary_branch_first=-343,all_positive_modes_and_invalid_modes_discriminated=True,existing_qualified_oracle_used=True,finite_nearest_numeric_probe_only=True,FCSR_or_hardware_exception_validation_claimed=False,details=rows,source_installed=target_packet.installed(),matching_credit=0)
    (O/'annulment-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='details'}),flush=True)
if __name__=='__main__':main()
