"""Universal cutpoint proof for the two changed blocks, including inverted likely branches.

The common 52-word physics prefix and remaining exterior words are literal.
FP primitive results and ordered flag effects are uninterpreted. The domain
is ordinary completed O32 execution with private-frame separation, typed
provider boundaries, valid mapped data, and no precise fault/trap-prefix claim.
"""
from tools.experiments.game_ground_rebound_effect_151389a8_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
VOL={1,2,3,*range(4,16),24,25,31}
def plus(a,b):return (a+b)&0xffffffff if isinstance(a,int) and isinstance(b,int) else ('add-word',a,b)
class State:
    def __init__(self,syms,base,block):
        self.r=[('GP',i) for i in range(32)];self.r[0]=0;self.r[16]=base;self.r[29]=0x20000000
        self.f=[('FP',i) for i in range(32)];self.mem={};self.effects=[];self.hi=('old-HI',);self.lo=('old-LO',);self.cond=None;self.syms=syms
        if block=='mode':
            self.r[1]=0x40000000;self.f[16]=0x40000000;self.f[18]=('word',base+0x30);self.f[12]=('ground-height',)
        else:
            self.r[1]=(syms['D_800A486C']+0x8000)&0xffff0000;self.r[3]=101;self.r[2]=('second-integer-RNG',)
            self.r[6]=('urem',('first-integer-RNG',),101);self.hi=self.r[6]
    def step(self,w,mode2=False,mode0=False):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=plus(self.r[rs],imm)
        elif op==12:self.r[rt]=self.r[rs]&(w&65535) if isinstance(self.r[rs],int) else ('and-word',self.r[rs],w&65535)
        elif op in(35,36,43,49,57):
            p=plus(self.r[rs],imm);assert isinstance(p,int)
            if op in(35,49):value=self.mem.get(p,('word',p))
            elif op==36:value=('byte',p)
            if op in(35,36):self.r[rt]=value
            elif op==49:self.f[rt]=value
            elif op==43:self.mem[p]=self.r[rt]
            else:self.mem[p]=self.f[rt]
        elif op==0:
            if fn==16:self.r[rd]=self.hi
            elif fn==27:
                assert isinstance(self.r[rt],int) and self.r[rt]!=0
                self.hi=('urem',self.r[rs],self.r[rt]);self.lo=('udiv',self.r[rs],self.r[rt])
            elif fn in(33,37):
                assert self.r[rs]==0 or self.r[rt]==0
                self.r[rd]=self.r[rt] if self.r[rs]==0 else self.r[rs]
            else:raise AssertionError(('SPECIAL',hex(w)))
        elif op==17:
            if rs==4:self.f[rd]=self.r[rt]
            elif rs==0:self.r[rt]=self.f[rd]
            else:
                assert rs==16
                if fn==50:
                    a,b=self.f[rd],self.f[rt];self.effects.append(('eq.s',a,b))
                    if a==0x40000000 and b==('word',self.r[16]+0x30):self.cond=mode2
                    elif a==0 and b==('word',self.r[16]+0x30):self.cond=mode0
                    else:raise AssertionError(('Unexpected predicate',a,b))
                elif fn in(0,2):
                    value=('add.s' if fn==0 else 'mul.s',self.f[rd],self.f[rt]);self.f[sa]=value;self.effects.append(value)
                else:raise AssertionError(('FP primitive',hex(w)))
        else:raise AssertionError(('Opcode',hex(w)))
        self.r[0]=0
def mode_block(words,syms,base,m2,m0):
    s=State(syms,base,'mode');pc=52;visits=[]
    for _ in range(40):
        if pc in(71,129):return s,pc,visits
        assert 52<=pc<71,pc;visits.append(pc);w=words[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op==17 and rs==8:
            assert s.cond is not None;take=s.cond==bool(rt&1);likely=bool(rt&2)
        elif op==4:assert s.r[rs]==s.r[rt];take=True;likely=False
        else:s.step(w,m2,m0);pc+=1;continue
        if take or not likely:visits.append(pc+1);s.step(words[pc+1],m2,m0)
        offset=((w&65535)^32768)-32768;pc=pc+1+offset if take else pc+2
    raise AssertionError('Block did not reach a cutpoint')
def arithmetic_block(words,syms,base):
    s=State(syms,base,'arithmetic')
    for w in words[82:114]:s.step(w)
    return s
def prove(raw,original,syms,base):
    a=tuple(bound_blob(*raw,syms));b=tuple(bound_blob(*original,syms));assert len(a)==len(b)==134
    assert a[:52]==b[:52] and a[71:82]==b[71:82] and a[114:]==b[114:]
    mode_paths=[]
    for m2 in(False,True):
        for m0 in(False,True):
            x,p,vx=mode_block(a,syms,base,m2,m0);y,q,vy=mode_block(b,syms,base,m2,m0)
            assert p==q and x.r==y.r and x.mem==y.mem and x.effects==y.effects
            assert x.f[20:]==y.f[20:]
            if p==129:assert x.r[2]==1 and not x.mem
            else:
                assert x.mem[0x20000000+0x44]==int(not m0)
                assert set(x.mem)=={0x20000000+k for k in(0x44,0x54,0x58,0x5c)}
            assert 70 not in vx and 70 not in vy
            mode_paths.append(dict(mode2=m2,mode0=m0,next_word=p))
    x,y=arithmetic_block(a,syms,base),arithmetic_block(b,syms,base)
    assert x.r==y.r and x.mem==y.mem and x.hi==y.hi and x.lo==y.lo and x.effects==y.effects
    assert x.f[20:]==y.f[20:] and len(x.effects)==5
    contracts={t:(set(),set(range(20))) for t in(0x150ADA20,0x150ADA68,0x151D9B8C)}
    for words in(a,b):
        cfg=CFG(words,0x151389A8);live,_=fp_liveness(cfg,contracts)
        assert not live[('c',71)] and not live[('i',82)] and not live[('i',114)],(live[('c',71)],live[('i',82)],live[('i',114)])
    return mode_paths
def main():
    dest=O/'transfer-v23.json';assert not dest.exists() and json.loads((O/'bindings-v21.json').read_bytes())['passed']
    raw=payload(O/'candidate-v12-owner.o',FN);truth=payload(O/'original-v22.o',FN);paths=[]
    for group in range(5):
        syms=dict(SYMBOLS);base=0x30000
        if group:
            low=(0x7ffc,0x8000,0xfffc,0x8000)[group-1]
            for j,n in enumerate(('D_800A486C','D_800A4870')):syms[n]=0x81000000+j*0x20000+low
        if group==4:base=syms['D_800A486C']-0x18;syms['D_800A4870']=base+0x1c
        paths.append(prove(raw,truth,syms,base))
    a=tuple(bound_blob(*raw,SYMBOLS));b=tuple(bound_blob(*truth,SYMBOLS));controls=[]
    for i,mask in((52,1<<11),(59,3),(66,1<<16),(67,24<<16),(82,1<<16),(85,1<<6),(95,1<<16),(106,1<<16),(113,1<<11)):
        changed=list(a);changed[i]^=mask
        try:prove((struct.pack('>134I',*changed),{}),(struct.pack('>134I',*b),{}),SYMBOLS,0x30000)
        except (AssertionError,TypeError):controls.append(i)
        else:raise AssertionError(('Ineffective control',i))
    result=dict(passed=True,proof='uninterpreted FP results and identical ordered flag-effect primitives at liveness-qualified cutpoints',
        direct_common_physics_prefix_words=52,changed_blocks=[[52,70],[82,113]],mode_path_pairs=20,arithmetic_binding_layouts=5,
        arbitrary_predicate_truths_including_NaN_routes=True,complete_private_point_and_kind_equal=True,all_live_GP_FP_and_outgoing_stack_words_equal=True,
        five_arithmetic_primitives_identical_order=True,dead_volatile_FP_roles_explicit=True,root_unreachable_kind_word_70_retained=True,
        signed_HI_LO_carries_and_public_global_record_alias=True,effective_controls=len(controls),controls=controls,
        domain='ordinary completed O32 execution, private frame disjoint from public data, typed provider contracts',
        raw_precise_fault_or_FP_trap_prefix_equivalence_claimed=False,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
