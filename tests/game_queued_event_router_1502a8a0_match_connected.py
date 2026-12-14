"""Complete original lookup leaves and sole queue caller, with live queue rebasing."""
from tools.tests.game_queued_event_router_1502a8a0_match_model import *
DIRECT_ACTORS=0x800CC2D0;LOOKUP_COUNT=0x800DBEF0;LOOKUP_BASE=0x800DBEF4
QUEUE=0x800C3D50;QMAIN=0x80090000;QALT=0x80091000;PARENT=0x15024130

def helper_code():
    code={}
    for name,entry in(('func_15083E90',PRIMARY),('func_151149AC',SECONDARY)):
        blob=(O/('original-helper-'+name+'.bin')).read_bytes();code.update(zip(range(entry,entry+len(blob),4),struct.unpack('>%dI'%(len(blob)//4),blob)))
    return code
def memory(c,index=0,count=7,caller=False):
    m=fixture(c)
    for base,n in((DIRECT_ACTORS-16,26*0x32C+32),(LOOKUP_COUNT-8,32),(LINK-16,7*0xA0+32)):
        m.update({base+i:0xA5 for i in range(n)})
    for i in range(26):
        p=DIRECT_ACTORS+i*0x32C;put(m,p,int(i%3==1));m[p+0x3B]=c.reference if i%3==0 else(c.reference+1)&255
    if 0<=index<26:
        p=DIRECT_ACTORS+index*0x32C;put(m,p,0x80000000 if index&1 else 1);m[p+0x3B]=c.reference
        if index+1<26:put(m,p+0x32C,1);m[p+0x32C+0x3B]=c.reference
    put(m,LOOKUP_COUNT,count);put(m,LOOKUP_BASE,LINK)
    for i in range(7):m[LINK+i*0xA0+0x72]=(c.reference+1)&255
    if 0<=index<7:m[LINK+index*0xA0+0x72]=c.reference
    if caller:
        for base in(QMAIN-16,QALT-16,QUEUE-8):m.update({base+i:0xA5 for i in range(80)})
        put(m,QUEUE,QMAIN)
        for alt,base in enumerate((QMAIN,QALT)):
            for i in range(3):
                p=base+12*i;put(m,p,u32(c.value+alt));put(m,p+4,u32(c.priority-alt));m[p+8]=c.channel+alt;put(m,p+10,c.parameter,2)
    return m
def lookup(m,t,identity):
    identity&=255
    if not identity:return 0
    if t==PRIMARY:
        return next((DIRECT_ACTORS+i*0x32C for i in range(26)if read(m,DIRECT_ACTORS+i*0x32C)!=0 and m[DIRECT_ACTORS+i*0x32C+0x3B]==identity),0)
    n=read(m,LOOKUP_COUNT);n=(n^0x80000000)-0x80000000
    return next((read(m,LOOKUP_BASE)+i*0xA0 for i in range(max(0,n))if m[read(m,LOOKUP_BASE)+i*0xA0+0x72]==identity),0)
def provider_effect(m,c,t,a,n):
    effect(m,c,t,a,n)
    if t==FIRST and c.mutation&8:
        put(m,QUEUE,QALT if read(m,QUEUE)==QMAIN else QMAIN)
def root_reference(initial,c,ordinal=0):
    m=dict(initial);calls=[];snapshots=[];g=c.group;cached=m[FLAGS+g];meta=read(m,DESCRIPTORS+4*g)+8*c.channel;kind=read(m,meta,2);objects=[0,0];packet=0
    def call(t,a):
        calls.append((t,tuple(map(u32,a))));snapshots.append((m[FLAGS+g],m[MODE],read(m,RECORDS+4*g),read(m,meta,2),m[meta+2]))
        if t in(PRIMARY,SECONDARY):return lookup(m,t,a[0])
        provider_effect(m,c,t,a,ordinal+len(calls));return result(c,t)
    if kind in(2,3):
        i=kind-2;objects[i]=call((PRIMARY,SECONDARY)[i],(m[meta+2],))
        if not objects[i]:return m,calls,snapshots
        if i==0:packet=objects[0]+20
    if not packet:packet=u32(read(m,RECORDS+4*g)+68*c.channel)
    special=m[MODE]==2;sequence=(FIRST,FINAL)if special else(FIRST,MIDDLE,FINAL);shared=(*args(c),*objects,packet,cached)
    for t in sequence:
        if call(t,shared+(int(special),)if t==FINAL else shared):break
    return m,calls,snapshots
def caller_reference(initial,c,count):
    m=dict(initial);calls=[];snapshots=[]
    for i in range(max(count,0)):
        p=read(m,QUEUE)+12*i;child=replace(c,value=read(m,p),channel=m[p+8],parameter=read(m,p+10,2),priority=read(m,p+4))
        calls.append((ENTRY,args(child)));snapshots.append(None);m,cc,ss=root_reference(m,child,len(calls));calls+=cc;snapshots+=ss
    return m,calls,snapshots

class Connected(FactoryOracle):
    def __init__(self,words,c,initial,caller_count=None):
        self.c=self.active=c;self.snapshots=[];code=helper_code();entry=ENTRY;arguments=args(c)
        if caller_count is not None:
            entry=PARENT;arguments=(u32(caller_count),u32(c.group));code.update(zip(range(ENTRY,ENTRY+588,4),words));words=struct.unpack('>33I',(O/'original-parent-func_15024130.bin').read_bytes())
        super().__init__(words,initial,c,entry=entry,arguments=arguments,connected=code);self.before_f=self.f[:]
    def record_call(self,t):
        counts={ENTRY:5,PRIMARY:1,SECONDARY:1,FIRST:9,MIDDLE:9,FINAL:10};assert t in counts,hex(t);a=tuple(self.arguments(counts[t]));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:
            self.active=replace(self.c,value=a[0],channel=a[1],parameter=a[2],priority=a[3],group=a[4]);self.snapshots.append(None)
        else:
            c=self.active;meta=descriptor(c);self.snapshots.append((self.memory[FLAGS+c.group],self.memory[MODE],read(self.memory,RECORDS+4*c.group),read(self.memory,meta,2),self.memory[meta+2]))
    def hook(self,t):
        assert t in(FIRST,MIDDLE,FINAL);provider_effect(self.memory,self.active,t,self.calls[-1][1],len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=result(self.active,t)
def verify(words,c,index,count,caller_count=None):
    initial=memory(c,index,count,caller_count is not None);expected,calls,snapshots=root_reference(initial,c)if caller_count is None else caller_reference(initial,c,caller_count)
    m=Connected(words,c,initial,caller_count).run();assert public(m.memory)==public(expected),(c,index,count,caller_count,'public')
    assert m.calls==calls,(c,index,count,caller_count,'calls',m.calls,calls);assert m.snapshots==snapshots,(c,'observations')
    assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];return m
def main():
    dest=O/'connected-v12b.json';assert not dest.exists();ws=programs();roots=0;parents=0;visits=set()
    for kind,index,identity,mode,phase in itertools.product((2,3),(-1,0,1,2,3,4,6,24,25),(0,1,128,255),(0,2),(0,8)):
        c=Case(kind=kind,reference=identity,mode=mode,phase=phase,group=identity&1,mutation=6,outcomes=(0,(index&1),0))
        machines=[verify(w,c,index,7)for w in ws];assert state(machines[0])==state(machines[1])==state(machines[2]);visits.update(machines[0].visits);roots+=1
    for index,count,identity,mode,phase in itertools.product((-1,0,1,6),(-1,0,1,7),(0,7,255),(0,2),(0,8)):
        c=Case(kind=3,reference=identity,mode=mode,phase=phase,group=identity&1,mutation=4)
        machines=[verify(w,c,index,count)for w in ws];assert state(machines[0])==state(machines[1])==state(machines[2]);visits.update(machines[0].visits);roots+=1
    for count,kind,mode,mutation,phase in itertools.product((-1,0,1,2,3),(0,2,3),(0,2),(0,4,2,10),(0,8)):
        c=Case(kind=kind,mode=mode,mutation=mutation,phase=phase,parameter=0x1234FFFF,group=phase//8)
        machines=[verify(w,c,1,7,count)for w in ws];assert state(machines[0])==state(machines[1])==state(machines[2]);visits.update(machines[0].visits);parents+=1
    elf=(B/'conker/build/conker.us.elf').read_bytes();current={}
    for name,entry in(('func_15083E90',PRIMARY),('func_151149AC',SECONDARY)):
        blob=(O/('original-helper-'+name+'.bin')).read_bytes();at=elf_slot_offset(elf,entry,len(blob));current[name]=elf[at:at+len(blob)]==blob
    row=dict(passed=True,root_cases=roots,root_runs=roots*3,parent_cases=parents,parent_runs=parents*3,complete_original_parent_words=33,parent_frame=56,both_complete_original_lookup_helpers_connected=True,primary_direct_array_26_records_stride812=True,secondary_signed_count_stride160=True,lookup_helper_words=[72,28],canonical_current_lookup_complete_bodies_exact=current,all_provider_args_public_bytes_and_snapshots_equal=True,live_queue_global_between_records_verified=True,caller_parameter_zero_extended_halfword_and_channel_byte=True,caller_ignores_void_result=True,callee_saved_GPR_FPR_and_SP_restored=True,inactive_primary_identity_matches_skipped=True,active_primary_identity_mismatches_skipped=True,nonpositive_secondary_count_cases=True,lookup_words_reached={name:sum(entry<=p<entry+n*4 for p in visits)for name,entry,n in(('primary',PRIMARY,72),('secondary',SECONDARY,28))},source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
