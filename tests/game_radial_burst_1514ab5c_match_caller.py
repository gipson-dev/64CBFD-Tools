"""Execute the complete original 117-word parent into all three burst streams."""
from tools.tests.game_radial_burst_1514ab5c_match_model import *
PARENT=0x151A743C;ACTOR=0x30000;CLEANUP=0x1516972C
class ParentOracle(Oracle):
    def execute(self,w):
        if w>>26==17 and w>>21&31==16 and w&63==7:
            self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;return
        super().execute(w)
    def __init__(self,words,c,ground,enabled,variant,animation):
        m=fixture(c);m.update({ACTOR+i:(i*19+0xA5)&255 for i in range(0x190)})
        for at,v in((0x10,bits(5.)),(0x14,bits(.5)),(0x18,bits(.75)),(0x44,bits(1.)),(0x48,bits(2.)),(0x4C,bits(3.)),(0x50,bits(4.)),(0x54,bits(5.)),(0x58,bits(6.)),(0x60,0xFFFFFFFF),(0x170,bits(1. if ground else 3.)),(0x174,0x40000 if animation else 0)):put(m,ACTOR+at,v)
        put(m,ACTOR+0x64,100,2);m[ACTOR+0x178]=enabled;m[ACTOR+0x179]=variant;put(m,ACTOR+0x17A,c.minimum,2);put(m,ACTOR+0x17C,c.lifetime_range,2)
        parent=struct.unpack('>117I',(O/('original-parent-'+CALLER+'.bin')).read_bytes())
        Oracle.__init__(self,parent,c,entry=PARENT,connected=dict(zip(range(ENTRY,ENTRY+576,4),words)),memory=m,args=(ACTOR,c.values[0],0x98765432,c.values[2],c.values[1]))
        self.child=None
    def record_call(self,t):
        if t==CLEANUP:
            a=tuple(self.arguments(1));self.calls.append((t,a));self.events.append(('CALL',t,a));return
        if t==ENTRY:
            a=(self.f[12],self.f[14],self.r[6],self.r[7],*self.arguments(12)[4:])
            self.calls.append((t,a));self.events.append(('CALL',t,a))
            cc=replace(self.c,values=(a[0],a[1],a[2],a[3],a[5],a[6],a[7],a[8]),count=a[4],minimum=a[9],lifetime_range=a[10],variant=a[11],phase=self.c.phase-72,seed=u32(self.c.seed+0x9E3779B9),fcsr=self.fcsr)
            self.child=(dict(self.memory),cc,len(self.calls));return
        super().record_call(t)
    def hook(self,t):
        if t!=CLEANUP:return super().hook(t)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011

def main():
    dest=O/'caller-v15.json';assert not dest.exists();streams3=(*streams(),tuple(bound_blob(*payload(O/'selected-v11-generated.o',FN),SYMBOLS)));count=0;visits=set()
    for ground,enabled,variant,animation,mode,phase in itertools.product((0,1),(0,1),(0,255),(0,1),(0,1),(0,8)):
        c=Case(mode=mode,phase=phase);pair=[]
        for ws in streams3:
            m=ParentOracle(ws,c,ground,enabled,variant,animation).run();assert m.r[2]==1
            if ground and enabled:
                initial,cc,start=m.child;_,calls,packets,fcsr,trap=reference(initial,cc)
                assert not trap and m.calls[start:]==calls and m.packets==packets and m.fcsr==fcsr
                assert s16(cc.count)in(2,3,4)and cc.values[:3]==(c.values[0],c.values[1],c.values[2])
            else:assert m.child is None and not m.packets
            assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
            pair.append((m.memory,m.r,m.f,m.fcsr,m.hi,m.lo,m.calls,m.packets));visits.update(m.visits)
        assert pair[0]==pair[1]==pair[2];count+=1
    row=dict(passed=True,cases=count,runs=count*3,original_parent_words=117,frame=72,raw_original_fitted_target_streams_equal=True,real_parent_twelve_argument_marshalling=True,proper_float_Z_and_signed_halfword_count=True,complete_parent_and_child_final_state_equal=True,parent_words_executed=len({PARENT+4*i for i in range(117)}&visits),all_parent_gates_and_optional_cleanup=True,child_independent_packet_reference=True,whole_parent_owner_byte_fixed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
