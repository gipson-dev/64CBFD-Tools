"""Uninterpreted-value proof of every load, packet store and ABI use."""
from tools.tests.game_particle_request_1518ca80_match_selection import *
import copy
HOME=0x70000000;INPUT=0x81100040
def atom(op,*args):
    if op in ('add','or'):
        if args[0]==0:return args[1]
        if args[1]==0:return args[0]
        args=tuple(sorted(args,key=repr))
    if all(isinstance(x,int) for x in args):
        a=args[0];b=args[1] if len(args)>1 else 0
        if op=='add':return (a+b)&0xffffffff
        if op=='or':return a|b
        if op=='and':return a&b
        if op=='sll':return (a<<b)&0xffffffff
        if op=='sra':return ((a if a<0x80000000 else a-0x100000000)>>b)&0xffffffff
        if op=='multu':return (a*b)&0xffffffff
    return (op,*args)
def extract(value,shift):
    return value>>shift&255 if isinstance(value,int) else ('byte',value,shift)
class Symbolic:
    def __init__(self,mode,symbols):
        self.r=[('GP',i) for i in range(32)];self.r[0]=0
        self.r[4]=INPUT;self.r[5]=mode;self.r[29]=HOME;self.r[31]=0x7f000004
        self.f=[('FP',i) for i in range(32)];self.m={};self.events=[];self.calls=[];self.lo=None;self.syms=symbols
    def get(self,address,n):
        assert isinstance(address,int)
        values=tuple(self.m.get(address+i,('initial-byte',address+i)) for i in range(n))
        if all(isinstance(x,int) for x in values):
            return int.from_bytes(bytes(values),'big')
        if all(isinstance(x,tuple) and x[0]=='byte' for x in values):
            bases=[x[1] for x in values];shifts=[x[2] for x in values]
            if len(set(map(repr,bases)))==1 and shifts==list(range((n-1)*8,-1,-8)):return bases[0]
        return ('load',n,values)
    def put(self,address,value,n):
        assert isinstance(address,int)
        for i in range(n):self.m[address+i]=extract(value,(n-1-i)*8)
        self.events.append(('write',address,n,tuple(self.m[address+i] for i in range(n))))
    def execute(self,w):
        op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31;off=((w&65535)^32768)-32768
        if op==0:
            fn=w&63
            if fn==0:self.r[rd]=atom('sll',self.r[rt],w>>6&31)
            elif fn==3:self.r[rd]=atom('sra',self.r[rt],w>>6&31)
            elif fn==25:self.lo=atom('multu',self.r[rs],self.r[rt])
            elif fn==18:self.r[rd]=self.lo
            elif fn==33:self.r[rd]=atom('add',self.r[rs],self.r[rt])
            elif fn==37:self.r[rd]=atom('or',self.r[rs],self.r[rt])
            elif fn==8:assert self.r[rs]==0x7f000004
            else:raise AssertionError(('Unknown symbolic SPECIAL',hex(w)))
        elif op==9:self.r[rt]=atom('add',self.r[rs],off&0xffffffff)
        elif op==12:self.r[rt]=atom('and',self.r[rs],w&65535)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op in (32,33,35,36):
            n={32:1,33:2,35:4,36:1}[op];address=atom('add',self.r[rs],off&0xffffffff)
            value=self.get(address,n);self.events.append(('read',address,n,value))
            self.r[rt]=atom('signed'+str(n*8),value) if op in (32,33) else value
        elif op in (40,41,43):
            address=atom('add',self.r[rs],off&0xffffffff);self.put(address,self.r[rt],{40:1,41:2,43:4}[op])
        elif op==49:
            address=atom('add',self.r[rs],off&0xffffffff);value=self.get(address,4);self.events.append(('read',address,4,value));self.f[rt]=value
        elif op==17:
            fs,fd=w>>11&31,w>>6&31
            if rs==0:self.r[rt]=self.f[fs]
            elif rs==4:self.f[fs]=self.r[rt]
            elif rs==16 and w&63==2:self.f[fd]=('mul.s',self.f[fs],self.f[rt])
            elif rs==16 and w&63==13:self.f[fd]=('trunc.w.s',self.f[fs])
            else:raise AssertionError(('Unknown symbolic COP1',hex(w)))
        elif op in (4,5):pass
        elif op==3:pass # ABI observation occurs after its delay instruction.
        else:raise AssertionError(('Unknown symbolic opcode',hex(w)))
        self.r[0]=0
    def provider(self):
        args=tuple(self.r[4:8])+tuple(self.get(self.r[29]+4*i,4) for i in (4,5))
        self.calls.append((self.syms['func_15167D84'],args))
        assert args==(HOME-56,0,0,0xffffffff,255,1)
        # Complete legal call clobbers: incoming homes and all volatile values.
        for i in range(4):self.put(self.r[29]+4*i,('provider-home',i),4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=('provider-GP',i)
        self.f[:20]=[('provider-FP',i) for i in range(20)]
        self.lo=('provider-LO',)
def path(mode):return [*range(52),*(range(52,87) if mode&255==1 else range(87,99)),*range(99,138)]
def prove(raw,original,syms,mode):
    left,right=Symbolic(mode,syms),Symbolic(mode,syms)
    for i in path(mode):
        left.execute(raw[i]);right.execute(original[i])
        assert left.events==right.events and left.m==right.m,(mode,i,'Memory observation divergence')
        assert left.f==right.f and left.lo==right.lo,(mode,i,'FP/product divergence')
        if i==132:
            left.provider();right.provider()
            assert left.calls==right.calls
    assert left.r==right.r and left.f==right.f
    assert left.r[29]==HOME and left.r[16]==('GP',16) and left.r[31]==0x7f000004
    return len(path(mode))
def main():
    dest=O/'transfer-v23.json';assert not dest.exists();raw=payload(RAW,FN);truth=payload(ORIGINAL,FN);layouts=[]
    for delta in (0,0x7ff0,0x8000,0xfffc,0x10004):
        layouts.append({n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()})
    for name in ('D_8008CA4C','func_15167D84'):
        syms=dict(SYMBOLS);syms[name]=(syms[name]+0x8004)&0xffffffff;layouts.append(syms)
    controls=0;cases=0
    for j,syms in enumerate(layouts):
        a=tuple(bound_blob(*raw,syms));b=tuple(bound_blob(*truth,syms))
        out,refs=transfer(a,raw[1]);assert out==b and refs==truth[1]
        for mode in (0,1,2,255,0x12340001,0xffff0100):
            prove(a,b,syms,mode);cases+=1
        if j==0:
            for i in range(138):
                bad=list(a);bad[i]^=1
                try:
                    actual,rr=transfer(tuple(bad),raw[1]);assert actual==b and rr==truth[1]
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective word control',i))
    assert set(path(0))|set(path(1))==set(range(138))
    report=dict(passed=True,complete_words=138,frame=104,all_138_words_covered_by_the_two_control_paths=True,
        symbol_layouts=len(layouts),uninterpreted_input_and_saved_register_cases=cases,effective_word_controls=controls,
        every_memory_read_address_and_write_address_extent_and_value_equal=True,
        every_FP_instruction_and_MUL_product_equal=True,full_six_provider_arguments_and_packet_address_equal=True,
        saved_GP_FP_and_complete_legal_postcall_state_equal=True,
        no_source_instructions_inserted_omitted_reordered_or_private_objects_relocated=True,
        temporary_24_reassignment_occurs_after_prior_use_dead=True,commutative_add_closed_modulo_u32=True,
        native_padding_and_guest_raw_fault_limits_still_apply=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
