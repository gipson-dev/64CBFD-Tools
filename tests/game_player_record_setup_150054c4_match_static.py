"""Whole-function symbolic GP/FP transfer with explicit ABI and memory partitions.

FP arithmetic is kept as ordered exact instruction primitives on shared ambient
FCSR state. No numeric rounding emulator is used for this transfer proof.
"""
from tools.experiments.game_player_record_setup_150054c4_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
MASK=0xFFFFFFFF;ENTRY=0x150054C4;RECORD=0x30000;HOME=0x70000
VOL={1,2,3,*range(4,16),24,25,31}
NAMES=('D_800BE624','D_800CC2D0','D_800B0DF0','D_800959E0','D_800959E4',
       'D_800959E8','D_800959EC','D_800BE2B0','D_80089520','D_800C3671','D_80089524','D_80089534')
CALLARGS={'bzero':2,'func_151239CC':2,'func_15124B18':1,'func_15124AB4':1,
 'func_15125394':1,'func_1512D66C':1,'func_151298C0':2,'func_1512D6F0':1,
 'func_15125924':1,'func_15085430':3,'func_15005A60':2}
def affine(value):
    if isinstance(value,int):return value&MASK,{}
    if isinstance(value,tuple)and value[0]=='affine32':return value[1],dict(value[2])
    return 0,{value:1}
def linear(constant,terms):
    terms={k:v&MASK for k,v in terms.items()if v&MASK};constant&=MASK
    if not terms:return constant
    if constant==0 and len(terms)==1:
        key,value=next(iter(terms.items()))
        if value==1:return key
    return ('affine32',constant,tuple(sorted(terms.items(),key=lambda row:repr(row[0]))))
def add(a,b):
    x,p=affine(a);y,q=affine(b)
    for key,value in q.items():p[key]=p.get(key,0)+value
    return linear(x+y,p)
def scale(a,n):
    c,t=affine(a);return linear(c*n,{k:v*n for k,v in t.items()})
def split(value):
    if isinstance(value,int):return tuple((value>>(24-8*i))&255 for i in range(4))
    if value[0]=='word':return value[1:]
    return tuple(('byte',value,i)for i in range(4))
def join(values):
    values=tuple(values)
    if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
    if all(isinstance(v,tuple)and len(v)==3 and v[0]=='byte'and v[2]==i for i,v in enumerate(values))and all(v[1]==values[0][1]for v in values):return values[0][1]
    return ('word',*values)
def narrow(value,n,signed=False):
    if isinstance(value,int):
        value&=(1<<(n*8))-1
        if signed and value&(1<<(n*8-1)):value|=MASK^((1<<(n*8))-1)
        return value
    return ('s%d'%(n*8)if signed else'u%d'%(n*8),value)
def bit_or(a,b):
    if a==0:return b
    if b==0:return a
    if isinstance(a,int)and isinstance(b,int):return a|b
    return ('or32',*sorted((a,b),key=repr))
def positive(v):
    if isinstance(v,int):return not v&0x80000000
    return v[0]in('u8','u16','slot')

class Transfer:
    def __init__(self,words,syms,constants):
        self.words=words;self.s=syms;self.constants=constants
        self.r=[('GP',i)for i in range(32)];self.r[0]=0
        self.r[4]=RECORD;self.r[5]=('index32',);self.r[6]=('key32',);self.r[7]=('mode32',)
        self.r[29]=HOME;self.r[31]=0x19000000
        self.f=[('FP',i)for i in range(32)]
        self.hi,self.lo=('HI',),('LO',);self.mem={};self.epoch=0
        self.calls=[];self.fp_ops=[];self.visited=set();self.steps=0
        self.targets={syms[name]:(name,n)for name,n in CALLARGS.items()}
    def private(self,p):
        return isinstance(p,int)and HOME-40<=p<HOME+64
    def default(self,p):
        if self.private(p):return ('privateByte',p)
        for offset,value in self.constants.items():
            if p==offset:return value
        if p==RECORD+0x23D:return ('byte',('slot',self.epoch),3)
        for base,pointer in ((self.s['D_800B0DF0'],('ptr-level',self.epoch)),
                             (RECORD+0x3D0,('ptr-view',self.epoch)),
                             (RECORD+0x3D4,('ptr-actor',self.epoch))):
            for i in range(4):
                if p==base+i:return split(pointer)[i]
        return ('publicByte',self.epoch,p)
    def load(self,p,n,signed=False):
        value=join([0]*(4-n)+[self.mem.get(add(p,i),self.default(add(p,i)))for i in range(n)])
        return value if n==4 else narrow(value,n,signed)
    def store(self,p,value,n):
        for i,b in enumerate(split(value)[4-n:]):self.mem[add(p,i)]=b
    def snapshot(self):return tuple(sorted(self.mem.items(),key=lambda row:repr(row[0])))
    def call(self,target):
        name,n=self.targets[target]
        self.calls.append((target,tuple(self.r[4:4+n]),self.epoch,self.snapshot(),tuple(self.fp_ops)))
        self.epoch+=1
        if name=='bzero':
            assert self.r[4]==RECORD and self.r[5]==0x9A0
            for i in range(0x9A0):self.mem[RECORD+i]=0
        else:self.mem={p:v for p,v in self.mem.items()if self.private(p)}
        # A callee may use the four allocated outgoing homes; saved root homes
        # and the two incoming argument homes remain private and preserved.
        for i in range(16):self.mem[HOME-40+i]=('calleeHome',self.epoch,i)
        for r in VOL:self.r[r]=('calleeGP',self.epoch,r)
        for r in range(20):self.f[r]=('calleeFP',self.epoch,r)
        self.hi,self.lo=('calleeHI',self.epoch),('calleeLO',self.epoch)
    def execute(self,i):
        self.visited.add(i);w=self.words[i]
        op,rs,rt,rd,sa,fn,imm=fields(w)
        a,b=self.r[rs],self.r[rt]
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(a,imm&MASK)
        elif op==10:
            assert isinstance(a,int);self.r[rt]=int(((a^0x80000000)-0x80000000)<imm)
        elif op==12:
            assert isinstance(a,int);self.r[rt]=a&(w&65535)
        elif op==13:self.r[rt]=bit_or(a,w&65535)
        elif op==0:
            if fn==0:self.r[rd]=scale(b,1<<sa)
            elif fn==3:
                assert isinstance(b,int);self.r[rd]=(((b^0x80000000)-0x80000000)>>sa)&MASK
            elif fn==33:self.r[rd]=add(a,b)
            elif fn==35:self.r[rd]=add(a,scale(b,-1))
            elif fn==37:self.r[rd]=bit_or(a,b)
            elif fn==25:
                if isinstance(a,int):self.lo=scale(b,a)
                else:assert isinstance(b,int);self.lo=scale(a,b)
                self.hi=('mulhi32',*sorted((a,b),key=repr))
            elif fn==18:self.r[rd]=self.lo
            else:raise AssertionError(('SPECIAL',i,hex(w)))
        elif op in(32,33,35,36,37,49):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4
            value=self.load(add(a,imm&MASK),n,op in(32,33))
            if op==49:self.f[rt]=value
            else:self.r[rt]=value
        elif op in(40,41,43,57):
            self.store(add(a,imm&MASK),self.f[rt]if op==57 else b,1 if op==40 else 2 if op==41 else 4)
        elif op==17:
            if rs==4:self.f[rd]=b
            elif rs==0:self.r[rt]=self.f[rd]
            else:
                assert rs in(16,20),(i,hex(w))
                if rs==20 and fn==32:value=('cvt.s.w@FCSR',self.f[rd])
                else:
                    assert rs==16 and fn in(0,2,3),(i,hex(w))
                    value=(('add.s@FCSR','mul.s@FCSR','div.s@FCSR')[{0:0,2:1,3:2}[fn]],self.f[rd],self.f[rt])
                self.fp_ops.append((self.epoch,value));self.f[sa]=value
        else:raise AssertionError(('Opcode',i,hex(w)))
        self.r[0]=0
    def run(self):
        i=0
        while True:
            self.steps+=1;assert self.steps<2000
            w=self.words[i];op,rs,rt,rd,sa,fn,imm=fields(w)
            self.visited.add(i)
            if op==3:
                self.r[31]=ENTRY+4*(i+2);self.execute(i+1)
                self.call(((ENTRY+4*i+4)&0xF0000000)|((w&0x3FFFFFF)<<2));i+=2
            elif op in(4,5):
                a,b=self.r[rs],self.r[rt]
                assert a==b or isinstance(a,int)and isinstance(b,int),(i,a,b)
                yes=(a==b)if op==4 else(a!=b)
                self.execute(i+1);i=i+1+imm if yes else i+2
            elif op==1:
                assert rt==1 and positive(self.r[rs]),(i,self.r[rs])
                self.execute(i+1);i=i+1+imm
            elif op==0 and fn==8:
                assert rs==31;self.execute(i+1);break
            else:self.execute(i);i+=1
        return self
    def state(self):
        saved=tuple((i,v)for i,v in enumerate(self.r)if i not in VOL or i==31)
        return self.epoch,self.calls,self.fp_ops,self.snapshot(),saved,tuple(self.f[20:])

def bindings():
    yield dict(SYMBOLS)
    for base,target in ((0x80207FF0,0x1A12800C),(0x80208000,0x1B157FF0),(0x8033FFFC,0x1C120008)):
        s=dict(SYMBOLS)
        s.update({name:(base+0x10000*i)&MASK for i,name in enumerate(NAMES)})
        s.update({name:target+0x104*i for i,name in enumerate(CALLARGS)})
        yield s
def constant_bytes(s):
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    image=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for name in('D_800959E0','D_800959E4','D_800959E8','D_800959EC'):
        source=SYMBOLS[name];at=elf_slot_offset(image,source,4)
        out.update({s[name]+i:v for i,v in enumerate(image[at:at+4])})
    return out
def prove(a,b,s):
    constants=constant_bytes(s)
    x=Transfer(a,s,constants).run();y=Transfer(b,s,constants).run()
    assert x.state()==y.state(),('Whole ABI/FP/public transfer differs',
        next((i for i,(p,q)in enumerate(zip(x.calls,y.calls))if p!=q),None),
        x.fp_ops==y.fp_ops,x.snapshot()==y.snapshot(),x.state()[4]==y.state()[4])
    return x,y
def main():
    dest=O/'transfer-v14.json';assert not dest.exists()
    assert json.loads((O/'interfaces-v7.json').read_bytes())['passed']
    assert json.loads((O/'screen-v10.json').read_bytes())['passed']
    raw,rr=payload(O/'candidate-v10-owner.o',FN);truth,tr=payload(O/'original-v12.o',FN)
    pairs=[];different=None
    for s in bindings():
        a,b=tuple(bound_blob(raw,rr,s)),tuple(bound_blob(truth,tr,s))
        assert len(a)==214 and len(b)==213 and a[67]==0 and not rr.get(268)
        aligned=a[:67]+a[68:]
        ds=[i for i,(x,y)in enumerate(zip(aligned,b))if x!=y]
        assert len(ds)==65
        if different is None:different=ds
        else:assert ds==different
        x,y=prove(a,b,s)
        assert len(x.calls)==len(y.calls)==31
        pairs.append(dict(raw_reachable_words=len(x.visited),retail_reachable_words=len(y.visited),
            literal_calls=31,FP_instruction_primitives=len(x.fp_ops),steps=[x.steps,y.steps]))
    a=tuple(bound_blob(raw,rr,SYMBOLS));b=tuple(bound_blob(truth,tr,SYMBOLS))
    controls=[]
    changes=(
        ('wrong-loop-sentinel',16,(a[16]&0xFFFF0000)|998),
        ('wrong-object-stride',42,(a[42]&0xFFFF0000)|0x330),
        ('wrong-coordinate-component',99,(a[99]&0xFFFF0000)|0x2A8),
        ('unsigned-resource-key',134,(a[134]&0x03FFFFFF)|(37<<26)),
        ('wrong-mode-home',158,(a[158]&0xFFFF0000)|0x30),
    )
    for name,i,value in changes:
        assert a[i]!=value
        changed=list(a);changed[i]=value
        try:prove(tuple(changed),b,SYMBOLS)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name,i,hex(a[i]),hex(value)))
    alias=dict(SYMBOLS);alias['D_800BE624']=RECORD+0x2C
    ca=tuple(bound_blob(raw,rr,alias));cb=tuple(bound_blob(truth,tr,alias))
    try:prove(ca,cb,alias)
    except AssertionError:controls.append('record-and-global-count-collision-rejects-invalid-alias')
    else:raise AssertionError('Missing disjoint record/global precondition')
    result=dict(passed=True,proof='whole-function symbolic GP/public-byte and ordered exact FP-primitive equality',
        raw_words=214,retail_words=213,frame=40,direct_retained_words=148,replacements=65,
        pipeline_NOP_omission=67,insertions=0,binding_sets=4,transfer_pairs=pairs,
        difference_indices=different,all_31_call_arguments_and_pre_call_public_states_equal=True,
        all_root_saved_GP_FP_SP_RA_and_private_homes_equal=True,all_ordered_FP_primitives_equal=True,
        unsigned16_conversion_correction_path_unreachable=True,
        opaque_GP_providers_allow_arbitrary_ABI_returns_and_public_mutations=True,
        raw_and_retail_physical_return_addresses_within_provider_frames_not_compared=True,
        valid_disjoint_record_level_actor_and_global_backing_required=True,
        actual_four_slot_domain_and_fixed_readonly_constants=True,
        controls=controls,effective_controls=len(controls),hardware_MMIO_stacktrace_timing_and_raw_fault_identity_not_claimed=True,
        guest_native_objects_images_and_production_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
