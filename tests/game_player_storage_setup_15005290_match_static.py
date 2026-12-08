"""Inductive transfer proof for the complete set of 21 differing words.

Ordinary ABI callees see formal arguments/public memory, preserve saved GP/SP,
and may return arbitrary words and mutate arbitrary public memory. Four valid
player slots are required by the actual pointer/flag tables. No fault-prefix,
MMIO, asynchronous observer, or original-C-source claim is made here.
"""
from tools.experiments.game_player_storage_setup_15005290_match import *
from copy import deepcopy
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, fields

ENTRY=0x15005290
MASK=0xFFFFFFFF
VOLATILE={1,2,3,*range(4,16),24,25,31}

def add(a,b):
    if isinstance(a,int) and isinstance(b,int):return (a+b)&MASK
    if a==0:return b
    if b==0:return a
    return ('add32',*sorted((a,b),key=repr))

def shift(a,n,arithmetic=False):
    if isinstance(a,int):
        return (((a^0x80000000)-0x80000000)>>n)&MASK if arithmetic else (a<<n)&MASK
    return ('sra32' if arithmetic else 'sll32',a,n)

def split(v):
    if isinstance(v,int):return tuple((v>>(24-8*i))&255 for i in range(4))
    if v[0]=='word':return v[1:]
    return tuple(('byte',v,i) for i in range(4))

def join(values):
    values=tuple(values)
    if all(isinstance(v,int) for v in values):return sum(v<<(24-8*i) for i,v in enumerate(values))
    if all(isinstance(v,tuple) and v[0]=='byte' and v[2]==i for i,v in enumerate(values)) and all(v[1]==values[0][1] for v in values):return values[0][1]
    return ('word',*values)

class Transfer:
    def __init__(self,words,syms):
        self.words=words;self.syms=syms
        self.r=[('incomingGP',i) for i in range(32)];self.r[0]=0
        self.r[29]=0x70000-112
        self.mem={};self.epoch=0;self.calls=[];self.conditions=[]
    def load(self,p,n):
        assert isinstance(p,int),('Unexpected symbolic address',p)
        return join([0]*(4-n)+[self.mem.get(p+i,('publicByte',self.epoch,p+i)) for i in range(n)])
    def store(self,p,v,n):
        assert isinstance(p,int),('Unexpected symbolic address',p)
        for i,b in enumerate(split(v)[4-n:]):self.mem[p+i]=b
    def call(self,i,target):
        assert target==self.syms['allocate_memory']
        args=tuple(self.r[4:8])
        self.calls.append((i,target,args,self.epoch,tuple(sorted(self.mem.items()))))
        self.epoch+=1;self.mem={}
        for r in VOLATILE:self.r[r]=('calleeVolatile',i,r)
        self.r[2]=('calleeReturn',i)
    def execute(self,i):
        w=self.words[i];op,rs,rt,rd,sa,fn,imm=fields(w)
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(self.r[rs],imm&MASK)
        elif op==0:
            a,b=self.r[rs],self.r[rt]
            if fn==33:self.r[rd]=add(a,b)
            elif fn==35:
                self.r[rd]=(a-b)&MASK if isinstance(a,int) and isinstance(b,int) else ('sub32',a,b)
            elif fn==37:
                assert a==0 or b==0 or isinstance(a,int) and isinstance(b,int)
                self.r[rd]=b if a==0 else a if b==0 else a|b
            elif fn in (0,3):self.r[rd]=shift(b,sa,fn==3)
            elif fn==43:
                self.r[rd]=int(a<b) if isinstance(a,int) and isinstance(b,int) else ('ult32',a,b)
            else:raise AssertionError(('Unsupported SPECIAL',i,hex(w)))
        elif op==35:self.r[rt]=self.load(add(self.r[rs],imm&MASK),4)
        elif op in (40,43):self.store(add(self.r[rs],imm&MASK),self.r[rt],1 if op==40 else 4)
        elif op==4:self.conditions.append(('eq',self.r[rs],self.r[rt],i+1+imm))
        else:raise AssertionError(('Unsupported local instruction',i,hex(w)))
        self.r[0]=0
    def run(self,start,end):
        i=start
        while i<=end:
            w=self.words[i]
            if w>>26==3:
                self.r[31]=ENTRY+4*(i+2)
                self.execute(i+1)
                self.call(i,((ENTRY+4*i+4)&0xF0000000)|((w&0x3FFFFFF)<<2))
                i+=2
            else:self.execute(i);i+=1
        return self
    def state(self):return self.r,self.mem,self.epoch,self.calls,self.conditions

def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o')
    assert not source.exists() and not obj.exists()
    source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32',
        '-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def binding_sets():
    result=[dict(SYMBOLS)]
    names=('D_800DC020','D_80089550','D_80082FA0','D_800DBFF0','D_800DC2B0',
           'D_800DC2A0','D_800BE2B0','D_800DBFF4','D_800BE620','D_800894B0','D_800DC010')
    calls=('allocate_memory','func_1502B5C8','func_150054C4','func_1512ABF8','func_1512D238')
    for base,target in ((0x80207FF0,0x1A12800C),(0x80208000,0x1B157FF0),(0x8033FFFC,0x1C120008)):
        s=dict(SYMBOLS)
        s.update({name:(base+0x100*i)&MASK for i,name in enumerate(names)})
        s.update({name:target+0x104*i for i,name in enumerate(calls)})
        result.append(s)
    return result

def prove(a,b,s):
    x,y=Transfer(a,s),Transfer(b,s)
    x.run(63,82);y.run(63,82)
    assert x.state()==y.state(),('Pointer-register/setup transfer mismatch',x.state(),y.state())
    x,y=Transfer(a,s),Transfer(b,s)
    x.run(91,91);y.run(91,91)
    assert x.state()==y.state(),'Commutative record address mismatch'
    for index in range(4):
        x,y=Transfer(a,s),Transfer(b,s)
        for m in (x,y):
            m.r[16]=index;m.r[17]=0x9A0*index
            m.r[18]=s['D_800BE2B0']+4*index
            m.r[19]=s['D_800DBFF4']+index
            m.r[30]=s['D_80082FA0']
        x.run(100,107);y.run(100,107)
        assert x.state()==y.state(),('Loop transfer mismatch',index,x.state(),y.state())
    return 6

def main():
    dest=O/'static-v10.json';assert not dest.exists()
    screen=json.loads((O/'screen-v9.json').read_bytes())
    assert screen['passed'] and screen['words']==141 and screen['frame']==112
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+
        (O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v10')
    truth,tr=payload(original,FN)
    raw,rr=payload(O/'screen-v9-aligned-size-output-owner.o',FN)
    assert struct.pack('>141I',*bound_blob(truth,tr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    regions=set(range(63,83))|{91}|set(range(100,108))
    bindings=binding_sets();pairs=0;diffsets=[]
    for s in bindings:
        a,b=tuple(bound_blob(raw,rr,s)),tuple(bound_blob(truth,tr,s))
        different={i for i,(x,y) in enumerate(zip(a,b)) if x!=y}
        assert len(different)==21 and different<=regions,different
        assert all(a[i]==b[i] for i in range(141) if i not in regions)
        pairs+=prove(a,b,s);diffsets.append(sorted(different))
        for words in (a,b):
            cfg=CFG(words,ENTRY)
            assert set(cfg.calls)=={18,41,53,61,69,90,98,108,110,125}
            assert cfg.words[106]==0x1020FFE8
    assert all(x==diffsets[0] for x in diffsets)
    a=tuple(bound_blob(raw,rr,SYMBOLS));b=tuple(bound_blob(truth,tr,SYMBOLS))
    controls=[]
    changes=(
        ('wrong-pointer-pair-store',71,(a[71]&0xffff0000)|8),
        ('noncommutative-record-address',91,(a[91]&~63)|35),
        ('nonzero-loop-start',77,(9<<26)|(16<<16)|1),
        ('wrong-loop-delay-stride',107,(a[107]&0xffff0000)|0x9A4),
    )
    for name,at,value in changes:
        bad=list(a);assert bad[at]!=value;bad[at]=value
        try:prove(tuple(bad),b,SYMBOLS)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    collision=dict(SYMBOLS);collision['D_800DBFF4']=collision['D_80082FA0']
    ca=tuple(bound_blob(raw,rr,collision));cb=tuple(bound_blob(truth,tr,collision))
    try:prove(ca,cb,collision)
    except AssertionError:controls.append('aliased-loop-flag-and-count-proves-nonalias-precondition')
    else:raise AssertionError('Missing alias precondition control')
    q=dict(passed=True,proof_kind='inductive equality of all differing transfers; all remaining words equal',
        selected='screen-v9-aligned-size-output',words=141,frame=112,direct_words=120,different_words=21,
        difference_indices=diffsets[0],binding_sets=len(bindings),symbolic_transfer_pairs=pairs,
        pointer_register_cycle_and_call_snapshots_close=True,all_GP32_equal_after_setup=True,
        arbitrary_allocation_returns_and_public_mutations=True,commutative_address_is_modulo32=True,
        valid_player_slot_indices=[0,1,2,3],loop_public_memory_branch_and_all_GP_equal=True,
        loop_count_word_arbitrary32_at_each_transfer=True,source_size_arithmetic_modulo32=True,
        identical_frame_saved_register_slots_private_size_output_and_mode_home=True,
        output_home_bytes_written=4,unused_union_member_never_accessed=True,
        all_other_ordinary_paths_compose_by_identical_words=True,
        controls=controls,effective_controls=len(controls),
        scope='ordinary C ABI and initialized writable backing for actual four-slot tables; no MMIO, asynchronous or raw-fault equivalence',
        caller_dynamic_provider_guest_native_object_image_production_gates_pending=True,
        source_installed=False,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q),flush=True)

if __name__=='__main__':
    main()
