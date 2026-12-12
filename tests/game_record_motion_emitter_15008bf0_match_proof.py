"""Ordinary-object proof of callback arguments, the full descriptor and private-frame normalization.

The emitter and immutable coefficient objects are valid, disjoint from the
callee-private frame. FP conversions are qualified on finite in-range values.
Independent public reads may commute; public writes and calls remain ordered.
Callback output pointers, every descriptor byte and saved ABI state are exact.
Services may change public memory and clobber volatile registers between calls.
Private stack padding is unobservable here; binary fault/private-alias evidence
will compare the normalized literal stream separately. No FCSR, MMIO or
asynchronous-memory claim is made.
"""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,s32,mask,signed
from collections import Counter

class Emitter(Symbolic):
    def __init__(self,words):
        super().__init__(words,());self.before_f=self.f[:];self.reads=[];self.visits=set()
    def get(self,p,n,record=True):
        value=super().get(p,n,False)
        if record and not (isinstance(p,tuple) and p[0]=='S'):self.reads.append((self.epoch,p,n,value))
        return value
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt]
        if op==37:self.r[rt]=mask(self.get(add(a,((w&65535)^32768)-32768),2),16)
        elif op==13:self.r[rt]=a|(w&65535) if isinstance(a,int) else ('OR32',a,w&65535)
        elif op==0 and fn==3:
            if isinstance(b,int):self.r[rd]=s32(b)>>sh
            elif sh==16 and b[0]=='SLL' and b[1]==16:self.r[rd]=signed(mask(b[2],16),16)
            else:self.r[rd]=('SRA',sh,b)
        elif op==57:self.put(add(a,((w&65535)^32768)-32768),self.f[rt],4)
        elif op==17 and rs==20 and fn==32:self.f[sh]=('CVT_S_W',self.f[rd])
        elif op==17 and rs==16 and fn in (0,1,2,6):
            x,y=self.f[rd],self.f[rt]
            self.f[sh]=x if fn==6 else ('FP32',fn,*sorted((x,y),key=repr)) if fn==2 else ('FP32',fn,x,y)
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target):
        assert target in (0x15143874,0x15189900),hex(target)
        count=4 if target==0x15143874 else 2;args=tuple(self.r[4:4+count]);packet=()
        if target==0x15143874:
            assert args[2:]==(('S',-88),('S',-84)),args
        else:
            assert args[0]==('S',-80),args
            packet=tuple(self.get(add(args[0],i),1,False) for i in range(80))
        self.events.append(('CALL',target,args,packet));self.calls+=1
        if target==0x15143874:
            self.put(args[2],('OFFSET_X',),4,False);self.put(args[3],('OFFSET_Z',),4,False)
        self.epoch+=1;self.public={}
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i) for i in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def run(self):
        i=0
        while i<len(self.words):
            w=self.words[i];op=w>>26;self.visits.add(i)
            if op==3:
                self.visits.add(i+1);self.instruction(self.words[i+1]);self.r[31]=('LINK',self.calls+1)
                self.call(((w&0x3FFFFFF)<<2)|0x10000000);i+=2
            elif op==0 and w&63==8:
                target=self.r[w>>21&31];self.visits.add(i+1);self.instruction(self.words[i+1])
                assert target==self.initial[31] and self.calls==2
                assert all(self.r[j]==self.initial[j] for j in (*range(16,24),28,29,30))
                assert self.f[20:]==self.before_f[20:]
                return (self.r[2],tuple(self.events),Counter(self.reads))
            else:self.instruction(w);i+=1
        raise AssertionError('No complete return')

def streams():
    raw,refs=payload(O/'candidate-v26-owner.o',FN);raw=tuple(bound_blob(raw,refs,SYMBOLS))
    truth=struct.unpack('>117I',(O/'original-target.bin').read_bytes())
    assert len(raw)==116
    return raw,truth

def compare(raw,truth):
    a,b=Emitter(raw),Emitter(truth);left,right=a.run(),b.run()
    assert left==right,('Ordinary callback proof mismatch',left,right)
    assert left[0]==1 and len(a.visits)==len(raw) and len(b.visits)==len(truth)
    return a,b

def main():
    dest=O/'proof-v29.json';assert not dest.exists();raw,truth=streams();a,b=compare(raw,truth)
    row=dict(passed=True,function=FN,paths=1,raw_words=len(raw),retail_body_words=len(truth),slot_words=120,raw_frame=128,retail_frame=120,all_raw_and_retail_body_words_reached=True,complete_80_byte_descriptor=True,exact_offset_output_addresses_relative_entry_SP=[-88,-84],exact_descriptor_address_relative_entry_SP=-80,ordered_public_writes_and_calls=True,read_observations=len(a.reads),all_saved_GPR_FPR_SP_RA_preserved=True,arbitrary_volatile_service_clobbers_and_public_mutation=True,scope=__doc__,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
