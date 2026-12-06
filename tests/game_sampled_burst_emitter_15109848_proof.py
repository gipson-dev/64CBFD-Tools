"""Bit-preserving symbolic execution of the actual two straight-line instruction blocks."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
from collections import defaultdict,deque
from tools.tests.game_sampled_burst_emitter_15109848_normalize import mask
U=lambda x:x&0xffffffff
S16=lambda x:((x&65535)^32768)-32768

def add(v,n):
    n=U(n)
    if isinstance(v,int):return U(v+n)
    if v[0]=='SP':return('SP',U(v[1]+n))
    if v[0]=='ADD':return add(v[1],v[2]+n)
    return v if not n else('ADD',v,n)

def bit_or(a,b):
    vals=[];constant=0
    for x in(a,b):
        for y in x[1]if isinstance(x,tuple)and x[0]=='OR'else(x,):
            if isinstance(y,int):constant|=y
            else:vals.append(y)
    vals=sorted(set(vals),key=repr)
    if constant==0xffffffff:return constant
    if constant:vals.append(U(constant))
    if not vals:return 0
    return vals[0]if len(vals)==1 else('OR',tuple(vals))

def byte(v,index):
    assert 0<=index<4
    if isinstance(v,int):return(v>>(8*(3-index)))&255
    if v[0]=='PACK':return v[index+1]
    if v[0]=='ZERO8':return v[1]if index==3 else 0
    return('BYTE',v,index)

class State:
    def __init__(self):
        self.r=[('GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=('SP',0)
        self.f=[('FPR',i)for i in range(32)];self.mem={i:('FRAME-BYTE',i)for i in range(0x128)}
        self.before=dict(self.mem);self.reads=[];self.calls=[];self.signatures=[];self.writes=[]
    def read(self,address,n):
        if address[0]=='SP'if isinstance(address,tuple)else False:
            at=address[1];assert 0<=at and at+n<=0x128
            values=[self.mem[at+i]for i in range(n)]
            return('PACK',*values)if n==4 else('ZERO8',values[0])
        value=('PUBLIC32',address)if n==4 else('ZERO8',('PUBLIC8',address))
        self.reads.append((address,n,value));return value
    def write(self,address,n,value):
        assert isinstance(address,tuple)and address[0]=='SP','Unexpected public write'
        at=address[1];assert 0<=at and at+n<=272
        for i in range(n):self.mem[at+i]=byte(value,4-n+i)
        self.writes.append((at,n,value))
    def execute(self,words,refs,index):
        w=words[index];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        rel=refs.get(4*index,[]);sig=None
        if not w:sig=('NOP',)
        elif op==0:
            assert fn==37 and not rel
            v=bit_or(self.r[rs],self.r[rt]);self.r[rd]=v;sig=('OR',v)
        elif op==15:
            if rel:
                assert len(rel)==1 and rel[0][0]=='R_MIPS_HI16'and not(w&65535)
                v=('HI16',rel[0][1])
            else:v=(w&65535)<<16
            self.r[rt]=v;sig=('LUI',v)
        elif op in(9,13):
            assert not rel
            v=add(self.r[rs],S16(w))if op==9 else bit_or(self.r[rs],w&65535)
            self.r[rt]=v;sig=('ADDIU'if op==9 else'ORI',w&65535,v)
        elif op in(35,36,49):
            if rel:
                assert len(rel)==1 and rel[0][0]=='R_MIPS_LO16'and not(w&65535)
                assert self.r[rs]==('HI16',rel[0][1]);address=('SYMBOL',rel[0][1])
            else:address=add(self.r[rs],S16(w))
            n=1 if op==36 else 4;v=self.read(address,n)
            if op==49:self.f[rt]=v
            else:self.r[rt]=v
            sig=('LOAD',op,w&65535,address,v)
        elif op in(40,41,43,57):
            assert not rel
            address=add(self.r[rs],S16(w));n={40:1,41:2,43:4,57:4}[op]
            v=self.f[rt]if op==57 else self.r[rt];self.write(address,n,v)
            sig=('STORE',op,w&65535,address,tuple(byte(v,4-n+i)for i in range(n)))
        elif op==17:
            assert rs==4 and not rel
            self.f[rd]=self.r[rt];sig=('MTC1',self.f[rd])
        elif op==3:
            assert len(rel)==1 and rel[0][0]=='R_MIPS_26'
            self.r[31]=('RETURN-PC',index+2);self.calls.append(rel[0][1]);sig=('JAL',rel[0][1],index)
        else:raise AssertionError(('Unsupported symbolic instruction',index,hex(w)))
        self.r[0]=0;self.signatures.append((index,sig))

def block(words,refs,start,end):
    s=State()
    for i in range(start,end+1):s.execute(words,refs,i)
    return s

def equivalent(a,b,arity,retained=False):
    assert a.reads==b.reads,'Ordered public reads differ'
    assert a.mem==b.mem,'Private descriptor/frame contents differ'
    assert a.f==b.f,'FPR bits differ'
    assert a.calls==b.calls and len(a.calls)==1,'Helper target differs'
    preserved=(0,*range(16,24),28,29,30,31)
    assert all(a.r[i]==b.r[i]for i in preserved),'Saved or structural GPR differs'
    assert a.r[4:4+min(4,arity)]==b.r[4:4+min(4,arity)],'Helper argument registers differ'
    for i in range(4,arity):
        at=4*i;assert[a.mem[at+j]for j in range(4)]==[b.mem[at+j]for j in range(4)],'Stack helper argument differs'
    assert all(a.mem[i]==a.before[i]and b.mem[i]==b.before[i]for i in range(272,0x128)),'Incoming homes changed'
    if retained:
        assert all(a.mem[i]==a.before[i]and b.mem[i]==b.before[i]for i in range(0xa0,0x110)),'Retained first descriptor changed'

def certify(blob,refs,truth,trefs):
    raw=struct.unpack('>246I',blob);retail=struct.unpack('>246I',truth)
    assert refs==trefs and len(refs)==21
    sources=list(range(246));reports=[]
    for start,end,arity,retained in((108,130,5,False),(131,241,3,True)):
        a=block(raw,refs,start,end);b=block(retail,trefs,start,end);equivalent(a,b,arity,retained)
        candidates=defaultdict(deque)
        for i,sig in a.signatures:candidates[sig].append(i)
        for j,sig in b.signatures:
            assert candidates[sig],('No input instruction provenance',j,sig)
            i=candidates[sig].popleft();sources[j]=i
            assert not((raw[i]^retail[j])&~mask(raw[i])),('Changed non-register instruction field',i,j)
            assert refs.get(4*i,[])==trefs.get(4*j,[]),('Changed relocation provenance',i,j)
        assert all(not q for q in candidates.values())
        scratch=[i for i in range(32)if a.r[i]!=b.r[i]]
        assert set(scratch)<=set((1,2,3,*range(4,16),24,25))
        reports.append(dict(start=start,end_including_call_delay=end,helper=b.calls[0],arity=arity,
            ordered_arbitrary_public_reads=len(a.reads),private_frame_and_incoming_bytes=0x128,
            differing_caller_scratch_GPRs=scratch,all_FPR_bits_equal=True,FP_status_unchanged=True,
            incoming_homes_fixed=True,retained_particle_fixed=retained))
    assert len(set(sources))==246 and set(sources)==set(range(246))
    for i,(a,b)in enumerate(zip(raw,retail)):
        if not(108<=i<=241):assert a==b and sources[i]==i
    controls=[]
    mutant=list(raw);mutant[123]^=1
    try:equivalent(block(mutant,refs,108,130),block(retail,trefs,108,130),5)
    except AssertionError:controls.append('wrong-particle-byte-destination')
    else:raise AssertionError('Ineffective descriptor control')
    mutant=list(raw);changed=copy_refs={k:list(v)for k,v in refs.items()}
    mutant[148:152]=list(raw[150:152])+list(raw[148:150])
    for out,src in zip(range(148,152),(150,151,148,149)):
        if 4*src in refs:changed[4*out]=list(refs[4*src])
        else:changed.pop(4*out,None)
    try:equivalent(block(mutant,changed,131,241),block(retail,trefs,131,241),3,True)
    except AssertionError:controls.append('reversed-independent-global-read-pairs')
    else:raise AssertionError('Ineffective ordered-read control')
    mutant=list(raw);mutant[241]=(mutant[241]&0xffff0000)|1
    try:equivalent(block(mutant,refs,131,241),block(retail,trefs,131,241),3,True)
    except AssertionError:controls.append('wrong-final-slot-argument')
    else:raise AssertionError('Ineffective argument control')
    mutant=list(raw);i=next(j for j in range(131,240)if raw[j]>>26==43 and raw[j]>>21&31==29 and raw[j]&65535==0x84)
    mutant[i]=(mutant[i]&0xffff0000)|0xa0
    try:equivalent(block(mutant,refs,131,241),block(retail,trefs,131,241),3,True)
    except AssertionError:controls.append('clobbered-retained-particle')
    else:raise AssertionError('Ineffective lifetime control')
    provenance=[dict(output=j,source=i,raw=f'{raw[i]:08X}',normalized=f'{retail[j]:08X}',
        derivation='symbolic register-role and independent-schedule equivalence'if i!=j or raw[i]!=retail[j]else'unchanged')for j,i in enumerate(sources)]
    proof=dict(function=FN,raw_and_retail_words=246,frame=272,closed_blocks=reports,
        same_index_words=152,normalized_words=94,all_246_source_words_unique_provenance=True,
        inserted_words=0,omitted_words=0,no_changed_immediates_opcodes_or_bindings=True,
        integer_OR_canonicalization_is_bit_exact=True,no_FP_arithmetic_rewrite_or_commutativity_axiom=True,
        all_public_reads_ordered_equal_and_all_private_bytes_equal=True,all_saved_state_and_helper_arguments_equal=True,
        domain='Valid disjoint private frame, live caller union vectors, effect object and global resources; providers may mutate public resources and retain the first descriptor through the final helper.',
        caller_scratch_values_outside_ABI_and_raw_fault_order_not_claimed=True,
        raw_and_original_programs_already_independently_guest_checked=True,effective_controls=controls,
        full_native_caller_fault_rebase_link_and_production_pending=True,source_installed=False,matching_credit=0)
    return proof,provenance
