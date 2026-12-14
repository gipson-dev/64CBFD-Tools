"""Original initializer, allocator client, two real display-list scans and frame-layer caller."""
from tools.tests.game_vertex_scroll_1510c8a8_match_guest import *
INIT,SETUP,SCAN,ALLOC,LOAD=0x1500ff9c,0x1510c4ac,0x1510bf60,0x10003c40,0x1510d0ec
LOOKUP=0x800917b8
DL=(0x110000,0x120000)
def code(name):
    raw=(O/('original-'+name+'.bin')).read_bytes()
    return struct.unpack('>%dI'%(len(raw)//4),raw)
def mapping(name,va):return {va+4*i:w for i,w in enumerate(code(name))}
HELPERS={**mapping('setup',SETUP),**mapping('scan',SCAN)}
class Construct(FactoryOracle):
    def __init__(self,c,mask,num):
        m=fixture(c);m[COUNT]=0;put(m,RECORD,0)
        put(m,LOOKUP,7);put(m,0x800b0e58+28,0x80400000)
        for k,(dl,v,start) in enumerate(zip(DL,(V0,V1),(c.start0,c.start1))):
            put(m,0x800b0e00+4*k,dl)
            # FD selects an image, E7 intervenes before 01 loads the vertices, 05 uses a triangle, DF ends the list.
            items=[(0xfd000000,0x80400000),(0xe7000000,0),(0x01000000|(num<<12)|(num<<1),v+16*start),
                   (0x05000200|((num-1)<<1),0),(0xdf000000,0)] if mask&(1<<k) else [(0xdf000000,0)]
            for j,(a,b)in enumerate(items):put(m,dl+8*j,a);put(m,dl+8*j+4,b)
        self.returns=[A]+[x for k,x in enumerate((B0,B1)) if mask&(1<<k)]
        self.lens=[20]+[4*num]*(len(self.returns)-1)
        super().__init__(code('initializer'),m,c,entry=INIT,s=SYMBOLS,arguments=(1,),connected=HELPERS)
        self.code=TrackedCode(self.code,self)
    def record_call(self,t):
        assert t in (SETUP,SCAN,ALLOC,LOAD),hex(t)
        self.calls.append((t,tuple(map(u32,self.arguments(4)))))
    def hook(self,t):
        a,b,d,e=self.calls[-1][1]
        if t==ALLOC:
            assert (a,b,d,e)==(self.lens.pop(0),1,0,0),(a,b,d,e)
            result=self.returns.pop(0)
        else:
            assert t==LOAD and (a,d,e)==(7,3,0)
            self.put(b,0x400,4);result=0x80400000
        for i in range(4):self.put(self.r[29]+4*i,0x64000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0x5a000000+i
        self.r[2]=result
def witness(mask,num,seed):
    c=Case(caller=1,seed=seed,phase=(seed%2)*8,first=num if mask&1 else -1,second=num if mask&2 else -1,base=0)
    init=Construct(c,mask,num).run()
    m=init.memory
    assert init.calls[0]==(SETUP,(7,0,173,117))and not init.returns
    assert [v[0]for t,v in init.calls if t==SCAN]==list(DL)
    assert read(m,RECORD)==A and m[COUNT]==1 and read(m,A+14,2)==0 and read(m,A+16,2)==173 and read(m,A+18,2)==117
    for k,(saved,v,start)in enumerate(zip((B0,B1),(V0,V1),(c.start0,c.start1))):
        if mask&(1<<k):
            assert read(m,A+4*k)==saved and m[A+8+k]==num and m[A+10+k]==start
            for i in range(num):assert read(m,saved+4*i)==read(m,v+16*(start+i)+8)
        else:assert read(m,A+4*k)==0
    results=[]
    for w in streams():
        r=Scroll(w,c)
        # The constructors run separately. Keep the independently seeded frame stack.
        r.memory.update({p:b for p,b in m.items() if not STACK-768<=p<STACK+256})
        r.initial=dict(r.memory);calls,want=reference(r.initial,c)
        r.run();assert calls==r.calls,(mask,num,calls,r.calls)
        assert all(r.memory[p]==v for p,v in want.items() if not STACK-768<=p<STACK+256)
        results.append(state(r))
    assert results[0]==results[1]==results[2]
    p=V1+16*c.start1+8
    if mask==2:
        assert not any(t in(SIN,COS)for t,_ in r.calls)
        for i,off in enumerate((-22,-24)):
            delta=read(r.memory,p+2*i,2)-read(r.initial,p+2*i,2)
            assert half(delta)==half(read(r.initial,home(c)+off,2))
        return half(read(r.initial,home(c)-22,2)),half(read(r.initial,home(c)-24,2))
def main():
    dest=O/'setup-v18.json';assert not dest.exists()
    runs=0;values=set();special=0
    for mask,num,seed in itertools.product(range(4),(3,4,5,7),(0,1,2,3)):
        result=witness(mask,num,seed);runs+=1
        if result is not None:values.add(result);special+=1
    assert len(values)==4
    row=dict(passed=True,original_initializer_constructor_and_scan=True,allocation_and_loader_bounded=True,display_lists='synthetic',cases=runs,frame_runs=3*runs,secondary_only=special,distinct_guest_offset_pairs=sorted(values),real_asset_occurrence_unknown=True,new_matching_credit=0,source_installed=False)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
