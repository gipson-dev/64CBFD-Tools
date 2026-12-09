"""Execute both complete original providers; bound only their deeper services."""
from tools.tests.game_spatial_target_1507ffd8_match_guest import *
import tools.tests.game_spatial_target_1507ffd8_match_guest as g
POSITION_QUERY=0x150a1da0;ANGLES=0x15038468
COUNT=0x800d3094;RECORD_PTR=0x800d3098;RECORDS=0x81200000;MATRIX=0x81300000
EXTRA=tuple(p+i for p,n in((COUNT-4,16),(RECORDS-16,0x158),(MATRIX-16,96)) for i in range(n))
old_addresses=g.addresses
def connected_addresses(c):return tuple(sorted(set(old_addresses(c))|set(EXTRA)))
g.addresses=connected_addresses
addresses=connected_addresses

def matrix_present(c):return c.seed%5!=0
def chosen_angle(c,n):
    if c.accept and c.accept==n:return (bits(-45.0),0,bits(45.0))[c.seed%3]
    return (bits(90.0),bits(-90.0),0x7fc12345,bits(180.0))[c.seed%4]
def actual_result(c,t,n):
    if t==AREA:return RECORDS+(3 if c.gate==1 else 4)*0x34 if (c.gate==1 and n==1)or(c.gate==2 and n==2) else 0
    assert t==ANGLE
    return int(matrix_present(c) and -90.0<floating(chosen_angle(c,n))<90.0)
def actual_effect(m,c,t,n,args):
    assert not c.mutation
    if t==ANGLE and matrix_present(c):
        for off in(0xc,0x1c,0x2c):put(m,MATRIX+off,0)
        put(m,MATRIX+0x3c,0x3f800000)
g.result=actual_result
g.effect=actual_effect

class Connected(Machine):
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
            self.r[0]=0
            return
        super().execute(w)
    def __init__(self,words,c,raw=False):
        code={}
        for name,entry,n in(('func_150A3194',AREA,72),('func_15037698',ANGLE,122)):
            blob=(O/(name+'-original-v3.bin')).read_bytes();assert len(blob)==n*4
            code.update(zip(range(entry,entry+n*4,4),struct.unpack('>'+str(n)+'I',blob)))
        super().__init__(words,c,raw=raw,connected=code)
        put(self.memory,COUNT,6);put(self.memory,RECORD_PTR,RECORDS)
        for i in range(6):
            for j in range(0x34):self.memory[RECORDS+i*0x34+j]=(i*17+j*19+c.seed)&255
            self.memory[RECORDS+i*0x34+0x14]=int(i==0)
            self.memory[RECORDS+i*0x34+0x15]=((3 if i==1 else 4)<<2)
            self.memory[RECORDS+i*0x34+0x17]=(99 if i==2 else 11 if i==4 else 5)
        put(self.memory,actor(c)+0x1d4,MATRIX if matrix_present(c) else 0)
        for i,v in enumerate((1,0,0,7,0,1,0,8,0,0,1,9,10,20,30,4)):put(self.memory,MATRIX+4*i,bits(float(v)))
        self.initial=dict(self.memory);self.services=[];self.area_args=();self.angle_args=()
    def record_call(self,t):
        if t in(AREA,ANGLE):
            super().record_call(t);self.counts[t]=self.counts.get(t,0)+1
            if t==AREA:self.area_args=self.calls[-1][1]
            else:self.angle_args=self.calls[-1][1]
            return
        if t==POSITION_QUERY:
            a=self.arguments(3);assert a[2]==0 and RECORDS<=a[1]<RECORDS+6*0x34
            x,y,z=(bits(float(S(v))) for v in self.area_args[2:5])
            expected={0x14:x,0x18:y,0x1c:z,0x2c:x,0x30:y,0x34:z,0x180:y}
            assert {off:read(self.memory,a[0]+off) for off in expected}==expected
            self.services.append((t,(0xfeed0048,a[1],0),tuple(expected.values())))
        else:
            assert t==ANGLES,hex(t);a=self.arguments(6)
            sp=self.r[29];assert a[:2]==(sp+0x38,sp+0x34) and a[5]==0
            delta=[sub(v,read(self.memory,MATRIX+0x30+4*i)) for i,v in enumerate(self.angle_args[3:6])]
            projected=[]
            for row in range(3):
                f=[read(self.memory,MATRIX+row*16+4*i) for i in range(3)]
                projected.append(add(mul(f[2],delta[2]),add(mul(delta[0],f[0]),mul(delta[1],f[1]))))
            assert tuple(a[2:5])==tuple(projected),(a,projected)
            self.services.append((t,(0xfeed0038,0xfeed0034,*a[2:])))
        self.events.append(('SERVICE',self.services[-1]))
    def hook(self,t):
        if t==POSITION_QUERY:
            a=self.arguments(3);subtype=self.memory[a[1]+0x17]
            accepted=(self.c.gate==1 and subtype==5)or(self.c.gate==2 and subtype==11)
            value=0 if accepted else 1
        else:
            assert t==ANGLES;a=self.arguments(6)
            put(self.memory,a[0],chosen_angle(self.c,self.counts[ANGLE]));put(self.memory,a[1],0)
            value=0xdeadbeef
        self.clobber(value)

def fullstate(m):return state(m),m.services
def main():
    dest=O/'connected-v22.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];cases=0
    for seed in range(16):
        for gate in(0,1,2):
            for accept in(0,1,2):
                c=Case(seed,gate,accept,seed%4,0,(seed&1)*8,0)
                first=Connected(programs[0],c);expected=reference(first.initial,c);models=[]
                for j,w in enumerate(programs):
                    m=first if j==0 else Connected(w,c,raw=j==1)
                    m.run();m.verify(expected);seen[j]|=m.visits;models.append(m)
                assert fullstate(models[0])==fullstate(models[2]);cases+=1
    coverage={hex(entry):dict(body_words=n,visited=sum(entry+4*i in seen[0] for i in range(n)),unvisited=[i for i in range(n) if entry+4*i not in seen[0]]) for entry,n in((ENTRY,135),(AREA,72),(ANGLE,122))}
    assert coverage[hex(ENTRY)]['unvisited']==[94,98,99,100,114],coverage
    assert coverage[hex(AREA)]['unvisited']==[55]
    assert coverage[hex(ANGLE)]['unvisited']==list(range(10,18))
    report=dict(passed=True,cases=cases,executions=cases*3,original_provider_words=194,coverage=coverage,coverage_from_original_program_only=True,
        both_complete_original_provider_bodies_executed=True,area_record_filters_query_coordinates_and_full_pointer_returns_checked=True,
        matrix_null_case_basis_source_alias_matrix_writes_and_strict_angle_bounds_checked=True,
        original_matrix_provider_writes_exactly_three_output_floats=True,original_normalized_complete_state_equal=True,
        deeper_position_query_and_angle_services_are_explicit_bounded_contracts=True,
        root_zero_bypass_excludes_provider_bypass_branch=True,raw_private_pointer_and_fault_limits_unchanged=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
