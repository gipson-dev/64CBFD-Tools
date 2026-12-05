"""Original dispatcher, actual second updater/position provider/sqrt, then third callback."""
from pathlib import Path
from dataclasses import replace
import itertools,json,struct,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests import game_trail_history_update_151b7998_models as g
from tools.tests import game_trail_history_update_151b7998_fp as fp
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT,SECOND,POSITION,DISTANCE,FREE=0x15147740,0x151b77f4,0x151b7678,0x15143e64,0x1516972c
TABLE,SECOND_TABLE,TIMER,POSITION_TABLE=0x8008a284,0x8008a23c,0x800be9e4,0x8008fb90
AUX,LINK,ACTOR,ATTACHED,MARK=0x70000,0x71000,0x72000,0x73000,0xa0000
ROM=(p.R/'conker/conker.us.bin').read_bytes();ELF=(p.B/'conker/build/conker.us.elf').read_bytes()
def original(entry,n):
    at=entry-0x15000000+0x2d4b0;blob=ROM[at:at+4*n];offset=elf_slot_offset(ELF,entry,len(blob));assert ELF[offset:offset+len(blob)]==blob;return struct.unpack('>'+str(n)+'I',blob)
BODY=original(PARENT,100);HELPERS={SECOND:original(SECOND,105),POSITION:original(POSITION,21),DISTANCE:original(DISTANCE,12)}
CALL_INDEX=max(i for i,w in enumerate(BODY)if w==0x0320f809);JALR=PARENT+4*CALL_INDEX;RETURN=JALR+8;CONSUMER=RETURN+4
assert(JALR,RETURN,CONSUMER)==(0x15147898,0x151478a0,0x151478a4)and BODY[CALL_INDEX+2:CALL_INDEX+4]==(0x8fa40020,0x14400002)
def table(at,n):
    offset=elf_slot_offset(ELF,at,n);return ELF[offset:offset+n]
TABLE_BYTES=table(TABLE,32);SECOND_BYTES=table(SECOND_TABLE,72);POSITION_BYTES=table(POSITION_TABLE,8)
assert struct.unpack_from('>I',TABLE_BYTES,8)[0]==g.ENTRY and struct.unpack_from('>I',SECOND_BYTES,56)[0]==SECOND
provider_slot=next(i for i,v in enumerate(struct.unpack('>2I',POSITION_BYTES))if v==POSITION)
S16=lambda n:((n&65535)^32768)-32768
def fixture(c,second,action,flags,life,delta,actor_mode,attached):
    m=g.fixture(c)
    for a,data in((TABLE,TABLE_BYTES),(SECOND_TABLE,SECOND_BYTES),(POSITION_TABLE,POSITION_BYTES)):m.update({a+i:b for i,b in enumerate(data)})
    for a,n in((AUX,16),(LINK,8),(ACTOR,64),(ATTACHED,96),(MARK,4),(TIMER,4)):m.update({a+i:(i*23+c.seed*7+69)&255 for i in range(n)})
    g.put(m,MARK,0);g.put(m,TIMER,delta);g.put(m,g.OWNER+30,flags,2);g.put(m,g.OWNER+28,life,2);m[g.OWNER+47]=0;m[g.OWNER+48]=second;m[g.OWNER+36]=action&255;g.put(m,g.OWNER+152,AUX);g.put(m,AUX,ATTACHED if attached else 0);g.put(m,AUX+4,LINK);m[AUX+8]=provider_slot;g.put(m,LINK,ACTOR);m[LINK+4]=37;g.put(m,ACTOR,0 if actor_mode==1 else 1);m[ACTOR+59]=36 if actor_mode==2 else 37
    for j in range(3):g.put(m,g.OWNER+16+4*j,g.bits(float(j)));g.put(m,ACTOR+20+4*j,g.bits(float(5-j)))
    return m
def reference(initial,c,second,action,flags,life,delta,actor_mode,attached,poison=False):
    m=dict(initial);csr=g.initial_csr(c);calls=[];expired=False;child=None
    def calc(fn,a,b=0):
        nonlocal csr
        v,csr=fp.calc(fn,a,b,csr);return v
    if flags&1:g.put(m,g.OWNER+28,life-delta,2);expired=S16(life-delta)<0
    if second and not expired:
        calls.append((SECOND,(g.OWNER,)))
        if delta>0:
            calls.append((POSITION,(g.OWNER,g.OWNER+16)))
            if actor_mode:expired=True
            else:
                previous=[g.read(m,g.OWNER+16+4*j)for j in range(3)];position=[g.read(m,ACTOR+20+4*j)for j in range(3)]
                for j,v in enumerate(position):g.put(m,g.OWNER+16+4*j,v)
                if attached:
                    for j,v in enumerate(position):g.put(m,ATTACHED+64+4*j,v)
                difference=[calc(1,position[j],previous[j])for j in range(3)];calls.append((DISTANCE,(g.home(c)-64,)))
                xx=calc(2,difference[0],difference[0]);yy=calc(2,difference[1],difference[1]);xy=calc(0,xx,yy);zz=calc(2,difference[2],difference[2]);distance=calc(4,calc(0,xy,zz))
                record=g.RECORDS+20*g.S8(m[g.OWNER+46])
                for j,v in enumerate(position):g.put(m,record+4*j,v)
                g.put(m,record+12,distance);m[record+16]=255;m[g.OWNER+46]=(g.S8(m[g.OWNER+46])+1)&255
                if g.S8(m[g.OWNER+46])==m[g.OWNER+37]:m[g.OWNER+46]=0
                m[g.OWNER+44]=(g.S8(m[g.OWNER+44])+1)&255
                if g.S8(m[g.OWNER+46])==g.S8(m[g.OWNER+45]):
                    m[g.OWNER+45]=(g.S8(m[g.OWNER+45])+1)&255
                    if g.S8(m[g.OWNER+45])==m[g.OWNER+37]:m[g.OWNER+45]=0
                    m[g.OWNER+44]=(g.S8(m[g.OWNER+44])-1)&255
    if flags&16:
        if action< -1 or action>=8:expired=True
        elif action!=-1 and not expired:
            assert action==2;calls.append((g.ENTRY,(g.OWNER,)));child=dict(m);cc=replace(c,phase=c.phase-32,entry_csr=csr);m,csr,_,_=g.reference(m,cc)
            if poison:expired=True
    if expired:calls.append((FREE,(g.OWNER,)));g.put(m,MARK,g.read(m,MARK)+1);csr=16|((c.rm+1)&3)
    return m,csr,calls,child
class Connected(g.Machine):
    def __init__(self,words,c,second,action,flags,life,delta,actor_mode,attached,poison=False):
        code={at+4*i:w for at,ws in HELPERS.items()for i,w in enumerate(ws)};code.update({g.ENTRY+4*i:w for i,w in enumerate(words)})
        initial=fixture(c,second,action,flags,life,delta,actor_mode,attached);self.expected=reference(initial,c,second,action,flags,life,delta,actor_mode,attached,poison);self.parent_case=c;self.pending=False;self.child_count=0;self.poison=poison
        super().__init__(BODY,c,memory=initial,entry=PARENT,args=(g.OWNER,),connected=code)
    def execute(self,w):
        if self.pending and self.current_pc==RETURN:
            self.child_count+=1;cc=self.c;expected,csr,_,_=g.reference(self.child_initial,cc);assert self.r[2]==1 and g.public(self.memory,cc)==g.public(expected,cc)and self.fcsr==csr
            self.pending=False;self.c=self.parent_case
            if self.poison:self.r[2]=0
        super().execute(w)
    def record_call(self,t):
        counts={SECOND:1,POSITION:2,DISTANCE:1,g.ENTRY:1,FREE:1};assert t in counts,hex(t);args=tuple(self.r[4:4+counts[t]]);self.calls.append((t,args));self.events.append(('CALL',t,args))
        if t==g.ENTRY:
            assert not self.pending;self.c=replace(self.parent_case,phase=self.r[29]-g.STACK,entry_csr=self.fcsr);self.child_initial=dict(self.memory);self.pending=True
            assert g.public(self.child_initial,self.c)==g.public(self.expected[3],self.c)
    def hook(self,t):
        assert t==FREE,t;g.put(self.memory,MARK,g.read(self.memory,MARK)+1)
        for j in range(4):self.put(self.r[29]+4*j,0xb6000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa6000000+j
        self.f[:20]=[0xa6000000+j for j in range(20)];self.hi,self.lo=0xa6000010,0xa6000011;self.fcsr=16|((self.c.rm+1)&3);self.condition=False
    def verify(self):
        expected,csr,calls,child=self.expected;assert not self.pending and self.child_count==int(child is not None),(self.parent_case,self.pending,self.child_count,child is not None,self.calls,calls)
        assert self.calls==calls,(self.calls,calls);assert g.public(self.memory,self.parent_case)==g.public(expected,self.parent_case),'parent memory';assert self.fcsr==csr,('parent CSR',hex(self.fcsr),hex(csr))
        assert self.r[29]==g.home(self.parent_case)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:];return self
def main():
    programs=g.streams();cases=children=0;seen=set();helpers={t:set()for t in HELPERS}
    for i,(second,action,flags,life,delta,actor_mode)in enumerate(itertools.product((0,14),(-128,-1,2,8),(0,16,20,21),(-1,0,4),(-1,0,1),range(3))):
        cap=(4,20)[i&1];c=g.Case(capacity=cap,head=(i//3)%cap,tail=(i//7)%cap,count=(i//5)%cap,pattern=i%7,rm=i%4,seed=i%16,phase=(i&1)*8);states=[Connected(w,c,second,action,flags,life,delta,actor_mode,bool(i&2)).run().verify()for w in programs]
        a,b,n=states;assert g.public(a.memory,c)==g.public(b.memory,c)and a.calls==b.calls and a.fcsr==b.fcsr
        assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.trace,a.calls)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.trace,n.calls)
        seen|=a.visits&set(range(PARENT,PARENT+400,4))
        for t,ws in HELPERS.items():helpers[t]|=a.visits&set(range(t,t+4*len(ws),4))
        cases+=1;children+=a.child_count
    control=Connected(programs[0],g.Case(),14,2,20,4,0,0,False,poison=True).run().verify();assert control.child_count==1 and control.calls[-1]==(FREE,(g.OWNER,))
    row=dict(cases=cases,executions=cases*3,connected_children_per_stream=children,full_original_parent_words=100,parent_words_reached=len(seen),whole_parent_path_coverage_claim=False,actual_third_table_slot2_JALR_and_return_consumer=True,JALR=hex(JALR),return_PC=hex(RETURN),result_consumer=hex(CONSUMER),prior_handoff_call_addresses_corrected=True,actual_constructor_second_selector14_and_capacity20=True,original_second_updater_position_provider_and_sqrt_connected=True,original_helper_words={hex(t):len(ws)for t,ws in HELPERS.items()},helper_words_reached={hex(t):len(v)for t,v in helpers.items()},independent_parent_and_second_and_third_state_and_FCSR_reference=True,first_callback_selector_zero_only=True,second_selector_zero_or14_only=True,third_action_minus1_or2_and_invalid_bounds=True,forced_zero_third_result_expires_owner=True,expiration_helper_typed_opaque=True,normalized_literal_parent_and_children_equal=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
