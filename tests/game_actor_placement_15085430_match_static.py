"""Whole-function symbolic public/private/call and ordered FP-primitive proof.

All heading bytes are enumerated because they determine the sole FP loop.
Coarse signed coordinates, moving angle, setup words, saved context and
nonselecting public bytes stay symbolic. Selectors use exhaustive branch
partitions. All other provider effects/volatile results are fresh symbols.
"""
from tools.experiments.game_actor_placement_15085430_match import *
import itertools
from dataclasses import dataclass
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.experiments.game_actor_placement_15085430_match import assemble
MASK=0xFFFFFFFF;ENTRY=0x15085430;HOME=0x2000000;LINKS=(0x90000,0xB0000);VIEW=0xD0000
VOL={1,2,3,*range(4,16),24,25,31};DATA=('D_800CC2D0','D_800D18A8','D_800D154C','D_800C3E78','D_800BE616')
ARITY={'func_15084D70':11,'func_1506AD30':3,'func_1507C3E0':4,'func_1505D6F0':2,'func_15005818':3,'func_15169040':2}
_helpers=(TOOLROOT/'tests/game_player_record_setup_150054c4_match_static.py').read_text();_tree=ast.parse(_helpers)
for _name in('affine','linear','add','scale','split','join','narrow','bit_or'):
    _node=next(n for n in _tree.body if isinstance(n,ast.FunctionDef)and n.name==_name)
    exec(compile(ast.get_source_segment(_helpers,_node),'<qualified-pure-symbolic-'+_name+'>','exec'),globals())
@dataclass(frozen=True)
class Case:
    heading:int=0;link:bool=True;identity_ff:bool=False;multi:bool=False;enabled:bool=False
    nonzero78:bool=False;state19:int=3;camera:bool=False;slot:int=3
def byte_kind(value):
    if isinstance(value,tuple)and value[0]=='u8':
        v=value[1]
        if isinstance(v,tuple)and v[:4]==('word',0,0,0):
            atom=v[4]
            if isinstance(atom,tuple)and atom[0]=='boundedByte':return atom[1]
    return None
def equal(a,b):
    if a==b:return True
    if isinstance(a,int)and isinstance(b,int):return False
    if not isinstance(b,int):a,b=b,a
    kind=byte_kind(a)
    if kind=='nonzero'and b==0:return False
    if kind=='notFF'and b==255:return False
    if kind=='not4or7'and b in(4,7):return False
    raise AssertionError(('Unresolved selector',a,b))
class Transfer:
    def __init__(self,words,s,c):
        self.words=tuple(words);self.s=s;self.c=c;self.actor=add(s['D_800CC2D0'],scale(('slotIndex',),812))
        self.r=[('GP',i)for i in range(32)];self.r[0]=0;self.r[4:7]=[self.actor,('setupMode32',),('flag32',)]
        self.r[29]=HOME;self.r[31]=0x19000000;self.before=self.r[:];self.f=[('FP',i)for i in range(32)]
        self.hi,self.lo=('HI',),('LO',);self.condition=False;self.mem={};self.epoch=0
        self.calls=[];self.fp_ops=[];self.visited=set();self.steps=0;self.targets={s[n]:(n,a)for n,a in ARITY.items()}
        self.domains=[(s['D_800CC2D0'],26*812),(LINKS[0],0x1AC),(LINKS[1],0x1AC),(VIEW,0x9A0)]
        self.domains +=[(s[n],4 if n in('D_800D154C',)else 1)for n in DATA if n!='D_800CC2D0']
        spans=sorted(self.domains+[(HOME-1024,1088)])
        assert all(p+n<=q for(p,n),(q,m)in zip(spans,spans[1:])),('Invalid overlapping domain',spans)
    def private(self,p):return isinstance(p,int)and HOME-1024<=p<HOME+64
    def valid(self,p):
        relative=add(p,scale(self.actor,-1))
        return self.private(p)or isinstance(relative,int)and 0<=relative<812 or isinstance(p,int)and any(q<=p<q+n for q,n in self.domains)
    def bounded(self,kind,p):return('boundedByte',kind,self.epoch,p)
    def default(self,p):
        if self.private(p):return('privateByte',p)
        assert self.valid(p),('Outside qualified backing',p)
        pointers=((add(self.actor,0x31C),LINKS[self.epoch&1]if self.c.link else 0),
          (add(self.actor,0x318),VIEW if self.c.camera else 0))
        for base,value in pointers:
            for i,byte in enumerate(split(value)):
                if p==add(base,i):return byte
        if p==add(self.actor,0x127):
            return self.bounded('any',p)if self.epoch==0 else 255 if self.c.identity_ff else self.bounded('notFF',p)
        if p==self.s['D_800D18A8']:
            return self.bounded('any',p)if self.epoch==0 else self.bounded('nonzero',p)if self.c.enabled else 0
        if p==self.s['D_800BE616']:return self.bounded('nonzero',p)if self.c.multi else 0
        for link in LINKS:
            if p==link+0x78:return self.bounded('nonzero',p)if self.c.nonzero78 else 0
            if p==link+0x19B:return self.c.state19 if self.c.state19 in(4,7)else self.bounded('not4or7',p)
        return('publicByte',self.epoch,p)
    def load(self,p,n,is_signed=False):
        value=join([0]*(4-n)+[self.mem.get(add(p,i),self.default(add(p,i)))for i in range(n)])
        return value if n==4 else narrow(value,n,is_signed)
    def store(self,p,value,n):
        assert all(self.valid(add(p,i))for i in range(n)),('Invalid store',p,n)
        for i,b in enumerate(split(value)[4-n:]):self.mem[add(p,i)]=b
    def public(self):return tuple(sorted(((p,v)for p,v in self.mem.items()if not self.private(p)),key=lambda row:repr(row[0])))
    def call(self,target):
        name,n=self.targets[target];args=tuple(self.r[4:4+min(n,4)])+tuple(self.load(self.r[29]+4*i,4)for i in range(4,n))
        packet=tuple(self.load(args[0]+i,1)for i in range(5))if name=='func_15169040'else None
        self.calls.append((name,args,self.epoch,self.public(),packet,tuple(self.fp_ops)))
        self.epoch+=1;self.mem={p:v for p,v in self.mem.items()if self.private(p)}
        if name=='func_15084D70':
            for j in range(3):self.store(args[3]+2*j,('coarse16',j,self.epoch),2);self.store(args[4]+4*j,('viewWord',j,self.epoch),4)
            self.store(args[5],self.c.heading,1);self.store(args[6],('movingAngleByte',self.epoch),1)
            self.store(args[7],('unusedWord',self.epoch),4);self.store(args[8],('stateWord',self.epoch),4)
        for i in range(max(n,4)*4):self.mem[self.r[29]+i]=('calleeHome',self.epoch,i)
        for r in VOL:self.r[r]=('calleeGP',self.epoch,r)
        for r in range(20):self.f[r]=('calleeFP',self.epoch,r)
        self.hi,self.lo=('calleeHI',self.epoch),('calleeLO',self.epoch);self.condition=('calleeCondition',self.epoch)
    def execute(self,i):
        self.visited.add(i);w=self.words[i];op,rs,rt,rd,sa,fn,imm=fields(w);a,b=self.r[rs],self.r[rt]
        if w==0:return
        if op==15:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(a,imm&MASK)
        elif op==12:self.r[rt]=a&(w&65535)if isinstance(a,int)else('and32',a,w&65535)
        elif op==13:self.r[rt]=bit_or(a,w&65535)
        elif op==0:
            if fn==0:self.r[rd]=scale(b,1<<sa)
            elif fn==3:self.r[rd]=(signed(b)>>sa)&MASK if isinstance(b,int)else('sra32',b,sa)
            elif fn==33:self.r[rd]=add(a,b)
            elif fn==35:self.r[rd]=add(a,scale(b,-1))
            elif fn==37:self.r[rd]=bit_or(a,b)
            elif fn==26:
                assert isinstance(b,int)and b
                if isinstance(a,int):
                    x,y=signed(a),signed(b);q=(abs(x)//abs(y))*(-1 if(x<0)!=(y<0)else 1)
                    self.lo=q&MASK;self.hi=(x-q*y)&MASK
                else:
                    constant,terms=affine(a)
                    # The only symbolic division is a valid array pointer
                    # difference. index is constrained to0..25, so its byte
                    # displacement is0..20300: no signed overflow or remainder.
                    assert constant==0 and terms=={('slotIndex',):812}and b==812
                    self.lo=('slotIndex',);self.hi=0
            elif fn==18:self.r[rd]=self.lo
            else:raise AssertionError(('SPECIAL',i,hex(w)))
        elif op in(33,35,36,37,49):
            n=1 if op==36 else 2 if op in(33,37)else 4;value=self.load(add(a,imm&MASK),n,op==33)
            if op==49:self.f[rt]=value
            else:self.r[rt]=value
        elif op in(40,41,43,57):self.store(add(a,imm&MASK),self.f[rt]if op==57 else b,1 if op==40 else 2 if op==41 else 4)
        elif op==17:
            if rs==4:self.f[rd]=b
            elif rs==0:self.r[rt]=self.f[rd]
            elif rs==20 and fn==32:
                node=('cvt.s.w@FCSR',self.f[rd]);self.fp_ops.append(node)
                self.f[sa]=bits(float(signed(self.f[rd])))if isinstance(self.f[rd],int)else node
            elif rs==16:
                left,right=self.f[rd],self.f[rt]
                if fn==60:
                    assert isinstance(left,int)and isinstance(right,int),('Nonconcrete heading comparison',i,left,right)
                    self.fp_ops.append(('c.lt.s@FCSR',left,right));self.condition=floating(left)<floating(right)
                elif fn in(1,2):
                    node=('sub.s@FCSR'if fn==1 else'mul.s@FCSR',left,right);self.fp_ops.append(node)
                    self.f[sa]=bits(floating(left)-floating(right)if fn==1 else floating(left)*floating(right))if isinstance(left,int)and isinstance(right,int)else node
                else:raise AssertionError(('FPU',i,hex(w)))
            else:raise AssertionError(('COP1',i,hex(w)))
        else:raise AssertionError(('Opcode',i,hex(w)))
        self.r[0]=0
    def run(self):
        i=0
        while True:
            self.steps+=1;assert self.steps<600
            w=self.words[i];op,rs,rt,rd,sa,fn,imm=fields(w);self.visited.add(i)
            if op==3:
                self.r[31]=ENTRY+4*(i+2);self.execute(i+1);self.call(((ENTRY+4*i+4)&0xF0000000)|((w&0x3FFFFFF)<<2));i+=2
            elif op in(4,5,20,21):
                take=equal(self.r[rs],self.r[rt]);take=not take if op in(5,21)else take
                if take or op not in(20,21):self.execute(i+1)
                i=i+1+imm if take else i+2
            elif op==17 and rs==8:
                assert isinstance(self.condition,bool)
                take=self.condition==bool(rt&1)
                if take or not rt&2:self.execute(i+1)
                i=i+1+imm if take else i+2
            elif op==0 and fn==8:
                assert rs==31 and self.r[31]==0x19000000;self.execute(i+1);break
            else:self.execute(i);i+=1
        return self
    def state(self):
        saved=tuple((i,v)for i,v in enumerate(self.r)if i not in VOL or i==31)
        private=tuple(sorted((p,v)for p,v in self.mem.items()if self.private(p)))
        return(self.epoch,self.calls,self.fp_ops,self.public(),private,saved,tuple(self.f[20:]))
def routes(heading):
    for camera in(False,True):
        yield Case(heading,False,True,camera=camera)
        yield Case(heading,True,True,camera=camera)
        for multi,enabled in((False,False),(True,False),(True,True)):
            for nz,state in((True,3),(False,4),(False,7),(False,3)):
                yield Case(heading,True,False,multi,enabled,nz,state,camera)
def bindings():
    yield dict(SYMBOLS)
    for group,low in enumerate((0x7FFC,0x8000,0xFFFC),1):
        s=dict(SYMBOLS);s.update({n:0x81000000+j*0x20000+low for j,n in enumerate(DATA)})
        s.update({n:0x16200000+j*0x20000+group*0x1000 for j,n in enumerate(ARITY)});yield s
def prove(raw,retail,s,c):
    x=Transfer(raw,s,c).run();y=Transfer(retail,s,c).run()
    assert x.state()==y.state(),('Symbolic transfer differs',c,
      next((i for i,(a,b)in enumerate(zip(x.calls,y.calls))if a!=b),None),x.fp_ops==y.fp_ops,
      x.public()==y.public(),x.state()[4]==y.state()[4],x.state()[5]==y.state()[5])
    return x,y
def main():
    dest=O/'transfer-v19.json';assert not dest.exists();assert json.loads((O/'screen-v16.json').read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v19')
    truth,tr=payload(original,FN);data,rr=payload(O/'selected-v16-owner.o',FN)
    assert len(data)==len(truth)==736 and struct.pack('>184I',*bound_blob(truth,tr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    pairs=0;coverage=[set(),set()];max_calls=0
    for group,s in enumerate(bindings()):
        raw=tuple(bound_blob(data,rr,s));retail=tuple(bound_blob(truth,tr,s));assert sum(a!=b for a,b in zip(raw,retail))==36
        for heading in range(256):
            for c in routes(heading):
                x,y=prove(raw,retail,s,c);pairs+=1;max_calls=max(max_calls,len(x.calls))
                coverage[0]|=x.visited;coverage[1]|=y.visited
            if(heading+1)%64==0:print(json.dumps(dict(binding=group,headings=heading+1,symbolic_pairs=pairs)),flush=True)
    assert pairs==28672 and max_calls==6 and len(coverage[0])==len(coverage[1])==183
    assert 113 not in coverage[1]and max(h*360//256 for h in range(256))==358
    s=SYMBOLS;raw=tuple(bound_blob(data,rr,s));retail=tuple(bound_blob(truth,tr,s));controls=[]
    c=Case(255,True,False,True,True,False,3,True)
    for name,index,value in(('wrong-flag-home',4,0xAFA60084),('unsigned-coarse-coordinate',44,0x97B80078),
      ('wrong-angle-offset',77,(raw[77]&0xFFFF0000)|0x2000),('wrong-view-vector-home',172,0x27A60068),('wrong-actor-stride',26,0x24010320)):
        assert raw[index]!=value;bad=list(raw);bad[index]=value
        try:prove(tuple(bad),retail,s,c)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective symbolic control',name))
    result=dict(passed=True,proof='whole-function symbolic GP/public-private bytes/calls and ordered FP primitives',
      symbolic_transfer_pairs=pairs,binding_sets=4,all_256_heading_bytes=True,exhaustive_branch_partition_routes=28,
      symbolic_coarse_signed16_coordinates_and_moving_ubyte=True,symbolic_actor_array_index_0_through_25=True,arbitrary_setup_flag_context_and_nonselecting_bytes=True,
      opaque_providers_allow_fresh_public_effects_and_volatile_GP_FP_outputs=True,all_call_arguments_and_pre_call_public_snapshots_equal=True,
      five_defined_event_bytes_and_root_private_homes_saved_registers_equal=True,all_ordered_FP_primitives_equal=True,
      heading_loop_arithmetic_exact_in_all_rounding_modes=True,moving_and_coarse_primitives_kept_on_shared_ambient_FCSR=True,
      root_words_visited=list(map(len,coverage)),retail_second_wrap_delay_word_unreachable=113,raw_words=184,retail_words=184,frame=128,
      direct_words=148,normalization_words=36,effective_controls=controls,raw_fault_timing_or_arbitrary_padding_semantics_not_claimed=True,
      guest_native_caller_objects_images_and_production_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
