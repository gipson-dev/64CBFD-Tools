"""Execute the two changed context regions with arbitrary symbolic values."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *

def address(base,offset=0):
    if isinstance(base,int):return(base+offset)&0xffffffff
    if isinstance(base,tuple)and len(base)==3 and base[0]=='A':return('A',base[1],base[2]+offset)
    return('A',base,offset)

class Region:
    def __init__(self,retail=False):
        self.retail=retail;self.r=[('R',i)for i in range(32)];self.r[0]=0;self.r[16]=address('record');self.r[29]=address('stack',-240 if retail else-232)
        self.f=[('Fbits',i)for i in range(32)];self.bytes={};self.words={};self.world=[];self.calls=[];self.hi=('HI',);self.lo=('LO',)
    def key(self,at):
        if isinstance(at,tuple)and at[:2]==('A','stack'):
            value=at[2];config,payload=(-92,-184)if self.retail else(-88,-176)
            if config<=value<config+88:return('config88',value-config)
            if payload<=value<payload+88:return('payload88',value-payload)
            if self.retail and -188<=value<-184:return('context-home',value+188)
            raise AssertionError(('Unmapped private address',at,self.retail))
        return('world',at)
    def load(self,at,n):
        key=self.key(at)
        if(key,n)in self.words:return self.words[key,n]
        assert key[0]=='world',('Uninitialized symbolic private read',key,n)
        return('Load',at,n)
    def store(self,at,value,n):
        key=self.key(at);self.words[key,n]=value
        if key[0]=='world':self.world.append((at,value,n));return
        for i in range(n):self.bytes[key[0],key[1]+i]=((value>>((n-i-1)*8))&255)if isinstance(value,int)else('byte',value,n-i-1)
    def run(self,words):
        for w in words:
            op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;imm=((w&65535)^32768)-32768
            if not w:continue
            if op==9:self.r[rt]=address(self.r[rs],imm)
            elif op in(35,36):self.r[rt]=self.load(address(self.r[rs],imm),4 if op==35 else 1)
            elif op in(40,41,43,57):self.store(address(self.r[rs],imm),self.f[rt]if op==57 else self.r[rt],{40:1,41:2,43:4,57:4}[op])
            elif op==17:
                assert rs==4;self.f[rd]=self.r[rt]
            elif op==3:self.calls.append((0x10000000|((w&0x3ffffff)<<2),()))
            elif op==0 and fn==27:
                assert self.r[rt]==151
                self.lo=('U32quotient',self.r[rs],151);self.hi=('U32remainder',self.r[rs],151)
            elif op==0 and fn==16:self.r[rd]=self.hi
            else:raise AssertionError(('Unmodeled instruction',hex(w)))
            self.r[0]=0
        return self

def main():
    dest=O/'symbolic-v9.json';assert not dest.exists();assert json.loads((O/'plan-v8.json').read_bytes())['passed']
    raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS));retail=struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    a=Region().run(raw[95:108]);b=Region(True).run(retail[95:110])
    assert a.calls==b.calls==[(0x150ADA68,())]
    assert all(a.r[i]==b.r[i]for i in range(32)if i not in(3,29,31))and a.f==b.f
    assert a.world==b.world==[]
    assert a.bytes=={k:v for k,v in b.bytes.items()if k[0]!='context-home'}
    context=address('record',40);assert b.words[(('context-home',0),4)]==context and b.r[3]==context
    # With a conforming callee and disjoint live objects the private context
    # home cannot be changed: no called service receives its address. The
    # factory copies config88; memcpy reads payload88 starting four bytes later.
    c,d=Region(),Region(True)
    for m in(c,d):m.r[1]=151;m.r[2]=('arbitrary-U32-RNG',)
    d.store(address('stack',-188),context,4)
    c.run(raw[133:137]);d.run(retail[135:140])
    assert c.world==d.world and len(c.world)==1 and c.world[0][0]==address('record',44)and c.world[0][2]==2
    assert all(c.r[i]==d.r[i]for i in range(32)if i not in(8,29))and c.f==d.f and(c.hi,c.lo)==(d.hi,d.lo)
    result=dict(passed=True,actual_middle_raw_words=13,actual_middle_retail_words=15,actual_final_raw_words=4,actual_final_retail_words=5,
                arbitrary_GP_FP_bits_and_record_owner_loads=True,middle_GP_equal_except_context_scratch_V1_and_mapped_SP=True,
                complete_FP_bits_equal=True,config_and_payload_written_bytes_equal_under_explicit_private_map=True,
                private_context_home_value_equals_record_plus40=True,zero_argument_float_RNG_call_protocol_equal=True,
                final_unsigned_division_HI_LO_and_record_timer_store_equal=True,final_only_extra_volatile_T0_context_scratch=True,
                disjoint_live_record_private_objects_and_conforming_provider_domain=True,
                extra_private_context_home_not_passed_to_children=True,all_remaining_word_changes_classified_in_plan_v8=True,
                full_guest_native_caller_guard_and_linked_qualification_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
