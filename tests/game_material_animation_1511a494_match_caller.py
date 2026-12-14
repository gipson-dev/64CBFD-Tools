"""Check the four real JAL suffixes with their live registers and private argument homes."""
from tools.tests.game_material_animation_1511a494_match_guest import *
CALLERS=((0x1511A6FC,15,0x1511A720,24,128),(0x1511A738,34,0x1511A7A8,24,128),
         (0x1511A838,446,0x1511AEEC,296,32),(0x1511D7BC,138,0x1511D9C8,72,4))
class Returned(Exception):pass
class Window(dict):
    def __init__(self,code,end):
        super().__init__(code)
        self.code,self.end=code,end
    def __contains__(self,p):
        return p==self.end or p in self.code
    def __getitem__(self,p):
        if p==self.end:raise Returned
        return self.code[p]

def execute(w,c,caller,opening,fragment):
    start,words,jal,frame,offset=caller
    state_base=ACTOR if offset==128 else 0x70000
    p=state_base+offset
    m=fixture(c)
    put(m,p,c.packed);put(m,p+4,c.step)
    home=STACK+c.phase
    put(m,home+24,ACTOR)
    put(m,home+160,state_base)
    extra={ENTRY+4*i:x for i,x in enumerate(w)}
    extra.update(HELPER)
    a=Animation.__new__(Animation)
    a.h=home
    Instructions.__init__(a,fragment,m,c,entry=opening,arguments=(ACTOR,),connected=extra)
    a.r[19]=ACTOR;a.r[16]=ACTOR;a.r[8]=state_base
    a.code=Window(a.code,jal+8)
    before=a.r[:]
    original_call=a.record_call
    def collect(t):
        if t==ENTRY:
            assert a.r[31]==jal+8 and a.r[29]==home
            assert tuple(a.arguments(3))==(ACTOR,p,p+4)
            a.calls.append((t,tuple(a.arguments(3))))
        else:original_call(t)
    a.record_call=collect
    try:a.run()
    except Returned:pass
    else:raise AssertionError('Caller return was not observed')
    assert a.calls[0]==(ENTRY,(ACTOR,p,p+4))
    assert all(a.r[i]==before[i] for i in (*range(16,24),28,29,30)) and a.r[31]==jal+8
    assert (read(a.memory,p),read(a.memory,p+4))==expected(c)[:2]
    return state(a)

def main():
    dest=O/'caller-v43.json'
    assert not dest.exists()
    rom=(C/'conker.us.bin').read_bytes()
    jal=0x0c000000 | (ENTRY>>2&0x3ffffff)
    needle=struct.pack('>I',jal)
    assert [i for i in range(0,len(rom)-3,4) if rom[i:i+4]==needle]==[p-0x15000000+0x2d4b0 for _,_,p,_,_ in CALLERS]
    code=streams();cases=0
    for spec in CALLERS:
        start,n,pc,frame,offset=spec
        raw=(O/('original-func_%08X.bin'%start)).read_bytes()
        off=start-0x15000000+0x2d4b0
        assert len(raw)==4*n and raw==rom[off:off+4*n]
        full=struct.unpack('>%dI'%n,raw)
        i=(pc-start)//4
        assert full[0]==0x27bd0000|(-frame&65535) and full[i]==jal
        # Each suffix only restores its own saved registers and returns.
        assert all(x>>26 in(35,53) or x in(0,0x03e00008,0x27bd0000+frame) for x in full[i+2:])
        assert full[i+2]>>16==0x8fbf and 0x03e00008 in full[i+2:]
        k={0x1511A6FC:2,0x1511A738:2,0x1511A838:3,0x1511D7BC:2}[start]
        for phase,row,packed in itertools.product((0,8),(-1,0,4,8,17,23),(0,1,0x10001)):
            c=Vector(row,packed,0,phase)
            out=[execute(w,c,spec,pc-4*k,full[i-k:i+2]) for w in code]
            assert out[0]==out[1]==out[2]
            cases+=1
    result=dict(passed=True,original_windows=4,full_original_caller_bodies_pinned=True,executed_argument_setup_root_and_return_only=True,large_caller_still_stub=True,original_RA_and_output_addresses=True,cases=cases,runs=cases*3,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
