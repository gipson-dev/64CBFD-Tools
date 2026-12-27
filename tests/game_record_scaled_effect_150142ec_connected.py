"""Original 45-word caller, 56-word shape helper, 49-word factory and memcpy."""
from tools.experiments import game_record_scaled_effect_150142ec_packet as target_packet
import itertools,json,struct
from dataclasses import replace
from tools.tests import game_record_scaled_effect_150142ec_reference as g
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098
ACCUM=0x800dcdc4;SUM=0x800dcd90;ALLOC=0x15167a68;ZERO=0x100226f0
COEFFICIENTS=(0x800a5698,0x800a569c)
ROM=(g.R/'conker/conker.us.bin').read_bytes()
COEF_BITS={p:struct.unpack_from('>I',ROM,0x2275e0+p-0x80082b20)[0]for p in COEFFICIENTS}
def s16(v):return((v&65535)^32768)-32768
def shape(m,p):
    kind=g.get(m,p+0x15,1)&3;r=s16(g.get(m,p+6,2));h=s16(g.get(m,p+8,2));d=s16(g.get(m,p+10,2))
    if kind==2:return g.bits(float(g.signed(r*h*d)))
    if kind==0:
        v=g.bits(float(r*r));v=g.bits(g.floating(v)*g.floating(g.get(m,COEFFICIENTS[0])))
        return g.bits(g.floating(v)*float(h))
    if kind==1:
        v=g.bits(float(r)*g.floating(g.get(m,COEFFICIENTS[1])));v=g.bits(g.floating(v)*float(r));return g.bits(g.floating(v)*float(r))
    return g.bits(1.0)
class Connected(g.Oracle):
    def __init__(self,words,c,dimensions=(23,-17,11),null=False,count=1):
        super().__init__(words,c);self.entry=CALLER
        for name,entry in(('func_15013000',CALLER),('func_1514462C',g.SHAPE),('func_15149130',g.FACTORY),('memcpy',g.COPY)):
            data=(g.O/(name+'-original.bin')).read_bytes();ws=struct.unpack('>%dI'%(len(data)//4),data);self.code.update(zip(range(entry,entry+len(data),4),ws))
        for p,n in((COUNT-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE+19*4,4)):
            self.memory.update({p+i:(i*23+0xa5)&255 for i in range(n)})
        for p,v in((COUNT,count),(BASE,c.record),(ACCUM,0x12345678),(SUM,0x40000000),(TABLE+19*4,0 if null else g.ENTRY),*COEF_BITS.items()):g.put(self.memory,p,v)
        for off,v in zip((6,8,10),dimensions):g.put(self.memory,c.record+off,v,2)
        self.initial=dict(self.memory)
    def record_call(self,t):
        counts={g.ENTRY:1,g.SHAPE:1,g.FACTORY:9,ALLOC:6,ZERO:2,g.COPY:3};assert t in counts,hex(t)
        a=tuple(map(g.u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==g.COPY:self.observed.append(bytes(self.memory[a[1]+i]for i in range(a[2])))
    def hook(self,t):
        if t==ALLOC:result=self.c.output if self.c.outcome else 0
        else:
            assert t==ZERO;start,n=self.calls[-1][1];assert n==16
            for i in range(n):g.store(self.memory,start+i,0,1)
            result=0x87654321
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=g.u32(result)
def expected(c,m,active=True):
    initial=dict(m.initial);g.put(initial,ACCUM,0);g.put(initial,SUM,0)
    if not active:return g.public(initial),[],[]
    factor=shape(initial,c.record);cc=replace(c,phase=c.phase-40,factor=factor)
    model=g.Semantics(cc,initial);model.run();calls=[]
    for t,args in model.calls:
        calls.append((t,args))
        if t==g.FACTORY:
            calls.append((ALLOC,(35,0,64,1,255,1)))
            if c.outcome:calls.append((ZERO,(c.output+20,16)))
    return g.public(model.m),[(g.ENTRY,(c.record,))]+calls,model.observed
def main():
    target_packet.prepare()
    replay(g.streams(), target_packet.installed())

def replay(words, installed):
    count=0;visits={name:set()for name in('caller','target','shape','factory','copy')};lengths={'caller':45,'target':115,'shape':56,'factory':49,'copy':11};entries={'caller':CALLER,'target':g.ENTRY,'shape':g.SHAPE,'factory':g.FACTORY,'copy':g.COPY}
    for kind,dims,mode,mask,selection,outcome,phase in itertools.product(range(4),((23,-17,11),(-32768,32767,-32768)),(0,2),(0,4),(0,19),(0,1),(0,8)):
        c=g.Case(shape=kind,mode=mode,mask=mask,selection=selection,outcome=outcome,phase=phase);machines=[]
        for w in words:
            m=Connected(w,c,dims);wanted,calls,observed=expected(c,m);assert g.finish(m)is None
            assert(g.public(m.memory),m.calls,m.observed)==(wanted,calls,observed),(c,dims,'effects/calls',m.calls,calls)
            for name,entry in entries.items():visits[name].update(p for p in m.visits if entry<=p<entry+4*lengths[name])
            machines.append(m)
        assert g.state(machines[0])==g.state(machines[2]);count+=1
    empty=0
    for null,n in((True,1),(False,0)):
        for w in words:
            c=g.Case();m=Connected(w,c,null=null,count=n);wanted,calls,observed=expected(c,m,False);assert g.finish(m)is None
            assert(g.public(m.memory),m.calls,m.observed)==(wanted,calls,observed)
            for name,entry in entries.items():visits[name].update(p for p in m.visits if entry<=p<entry+4*lengths[name])
            empty+=1
    assert len(visits['caller'])==45 and len(visits['target'])==101 and len(visits['shape'])==55
    q=dict(cases=count,executions=count*3,empty_or_null_callback_executions=empty,original_words_present=lengths,original_words_reached={name:len(v)for name,v in visits.items()},full_provider_path_coverage_claimed=False,actual_original_caller_float_helper_factory_and_memcpy_executed=True,only_allocator_and_zero_hooks_explicit=True,independent_shape_float_and_payload_model_equal=True,original_guarded_complete_machine_and_trace_equal=True,source_installed=installed,matching_credit=0)
    (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
