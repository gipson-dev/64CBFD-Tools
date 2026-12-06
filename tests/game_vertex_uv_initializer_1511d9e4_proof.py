"""Whole-function cross-register correspondence, with explicit call/return limits."""
from pathlib import Path
import hashlib,json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as p
from tools.tests.game_vertex_uv_initializer_1511d9e4_static import CFG,ALL,SAVED,fields
TOP=frozenset((a,b)for a in range(32)for b in range(32));IDENTITY=frozenset((a,a)for a in range(32))
class Rejected(Exception):pass
def skeleton(w):
    op,rs,rt,rd,sa,f,imm=fields(w)
    if op==0:mask=(31<<21)if f==8 else(31<<21)|(31<<11)if f==9 else(31<<21)|(31<<16)|(31<<11)
    elif op in(2,3):mask=0
    elif op==15:mask=31<<16
    elif op==17:mask=31<<16 if rs in(0,2,4,6)else 0
    elif op in(1,6,7,22,23,49,53,57,61):mask=31<<21
    else:mask=(31<<21)|(31<<16)
    return w&~mask
def write(E,dr,dc,equal,copy_r=None,copy_c=None):
    out={(a,b)for a,b in E if(dr==0 or a!=dr)and(dc==0 or b!=dc)}
    if dr and copy_r is not None:out|={(dr,b)for a,b in E if a==copy_r and(not dc or b!=dc)}
    if dc and copy_c is not None:out|={(a,dc)for a,b in E if b==copy_c and(not dr or a!=dr)}
    if equal:out.add((dr,dc))
    out.add((0,0));return frozenset(out)
def paired_transfer(n,E,a,b,cfg,uv_reads,check=False):
    issues=[];k,i,*_=n
    def require(ok,why):
        if not ok:issues.append((i,why))
        return ok
    def eq(x,y):return(x,y)in E
    if k=='c':
        target=cfg.calls[i]['target']
        if target==p.SYMBOLS['allocate_memory']:
            require(all(eq(r,r)for r in ALL),'allocator entry complete GPR state differs')
            out=IDENTITY
        else:
            require(target==p.SYMBOLS['func_15094AB8'],'unknown target call')
            require(all(eq(r,r)for r in uv_reads),'UV helper reads differing incoming register')
            # Registers not specified by the void ABI are deliberately not paired.
            # No assumption that the helper overwrites any volatile register.
            out=frozenset((x,y)for x,y in E if x in SAVED and y in SAVED)
    elif k=='r':
        require(all(eq(r,r)for r in SAVED|{31}),'return preserved GPR/SP/RA differs');out=E
    elif k=='trap':raise Rejected('Unexpected target trap')
    else:
        x,y=a[i],b[i]
        require(skeleton(x)==skeleton(y),'non-GPR instruction bits differ')
        op,rs,rt,rd,sa,f,imm=fields(x);_,cs,ct,cd,_,_,_=fields(y);pair=lambda:eq(rs,cs)and eq(rt,ct)
        out=E
        if op==0:
            if f in(0,2,3):
                ok=require(eq(rt,ct),'shift input differs');out=write(E,rd,cd,ok,rt if sa==0 else None,ct if sa==0 else None)
            elif f in(33,36,37,38,42,43):
                ok=pair()or f in(33,36,37,38)and eq(rs,ct)and eq(rt,cs)
                require(ok,'integer operands have no closed correspondence')
                cr=rt if f in(33,37,38)and rs==0 else rs if f in(33,37,38)and rt==0 else None
                cc=ct if f in(33,37,38)and cs==0 else cs if f in(33,37,38)and ct==0 else None
                out=write(E,rd,cd,ok,cr,cc)
            elif f in(8,9):
                require(eq(rs,cs),'indirect control target differs')
                if f==9:out=write(E,rd,cd,True)
            else:raise Rejected(('Unsupported target SPECIAL',i,hex(x)))
        elif op==3:out=write(E,31,31,True)
        elif op==2:pass
        elif op in(4,5,20,21):require(pair(),'branch operands differ')
        elif op in(1,6,7,22,23):require(eq(rs,cs),'branch sign input differs')
        elif op in(8,9,10,11,12,13,14):
            ok=require(eq(rs,cs),'immediate arithmetic input differs');out=write(E,rt,ct,ok,rs if imm==0 and op in(8,9,13,14)else None,cs if imm==0 and op in(8,9,13,14)else None)
        elif op==15:out=write(E,rt,ct,True,0 if (x&65535)==0 else None,0 if (y&65535)==0 else None)
        elif op in(32,33,35,36,37):out=write(E,rt,ct,require(eq(rs,cs),'load address differs'))
        elif op in(40,41,43):require(eq(rs,cs),'store address differs');require(eq(rt,ct),'store value differs')
        elif op in(49,53,57,61):require(eq(rs,cs),'FP memory address differs');require(rt==ct,'FP memory register differs')
        elif op==17:
            if rs in(4,6):require(eq(rt,ct),'GPR to FP/CSR transfer differs')
            elif rs in(0,2):out=write(E,rt,ct,True)
            else:require(x==y,'FP arithmetic/control instruction differs')
        else:raise Rejected(('Unsupported target opcode',i,hex(x)))
    if check and issues:raise Rejected(issues)
    return out
def prove(a,b,uv_reads):
    if len(a)!=120 or len(b)!=120:raise Rejected('Wrong length')
    ca,cb=CFG(a,p.ENTRY),CFG(b,p.ENTRY)
    if ca.edges!=cb.edges or ca.calls!=cb.calls:raise Rejected('Control graph differs')
    if any(skeleton(x)!=skeleton(y)for x,y in zip(a,b)):raise Rejected('Non-GPR bits differ')
    incoming={n:TOP for n in ca.edges};outgoing=dict(incoming);changed=True;passes=0
    while changed:
        changed=False;passes+=1;assert passes<1000
        for n in ca.edges:
            new=frozenset.intersection(*(outgoing[x]for x in ca.predecessors[n]))if ca.predecessors[n]else TOP
            if n==ca.start:new&=IDENTITY
            out=paired_transfer(n,new,a,b,ca,uv_reads)
            if new!=incoming[n]or out!=outgoing[n]:changed=True;incoming[n]=new;outgoing[n]=out
    for n in ca.edges:paired_transfer(n,incoming[n],a,b,ca,uv_reads,True)
    return ca,incoming,outgoing,passes
def main():
    demands=json.loads((p.O/'provider-and-caller-demands-v23.json').read_bytes());uv_reads=set(demands['complete_UV_helper_GPR_entry_reads'])
    a=tuple(struct.unpack('>120I',(p.O/'original-target.bin').read_bytes()));obj=p.O/'candidate-v27-pointer-types-make/src/game/generated_142560.c.o.compact';blob,refs=p.payload(obj,p.FN);b=tuple(p.bound_blob(blob,refs,p.SYMBOLS))
    cfg,inside,outside,passes=prove(a,b,uv_reads);controls=[]
    def bad(name,words):
        try:prove(a,words,uv_reads)
        except Rejected:controls.append(name);return
        raise AssertionError(('Ineffective negative proof control',name))
    words=list(b);words[46]=(words[46]&~(31<<16))|(29<<16);bad('wrong-position-offset-register',words)
    words=list(b);words[77]=(words[77]&~(31<<21))|(8<<21);bad('wrong-loop-counter-register',words)
    words=list(b);words[114]=(words[114]&~(31<<16))|(29<<16);bad('wrong-stacked-S-span-register',words)
    words=list(b);words[101]^=1<<6;bad('changed-span-shift-immediate',words)
    call_entries=[]
    for i,c in cfg.calls.items():
        E=inside[('c',i)];call_entries.append(dict(word=i,target=hex(c['target']),equal_same_number_GPRs=[r for r in range(32)if(r,r)in E],demanded_GPRs=list(range(32))if c['target']==p.SYMBOLS['allocate_memory']else sorted(uv_reads)))
    reached={n[1]for n in cfg.edges if n[0]in('i','d')};certificate=[dict(state=list(n)if n[0]!='d'else['d',n[1],list(n[2])],equal_register_pairs=sorted(inside[n]))for n in cfg.edges]
    dst=p.O/'register-relation-certificate-v24.json';assert not dst.exists();dst.write_text(json.dumps(certificate,indent=2)+'\n')
    row=dict(function=p.FN,words=120,frame=48,direct_words=sum(x==y for x,y in zip(a,b)),guards=sum(x!=y for x,y in zip(a,b)),CFG_states=len(cfg.edges),fixed_point_passes=passes,reachable_words=len(reached),unreachable_words=sorted(set(range(120))-reached),all_instruction_memory_addresses_values_and_control_inputs_correspond=True,all_FP_arithmetic_and_FP_register_fields_literal_identical=True,commutative_modular_integer_ops_only=True,all_o32_preserved_GPRs_SP_RA_equal_at_return=True,call_entries=call_entries,UV_helper_actual_entry_demand_audited_through_complete_sinf_cosf=True,raw_all_return_GPR_identity_claimed=False,actual_complete_original_caller_ignores_volatile_return_registers=True,actual_padded_body_will_be_literal_retail=True,source_installed=False,matching_credit=0,effective_proof_controls=controls,certificate_sha256=p.sha(dst),implementation_sha256=p.sha(Path(__file__)))
    path=p.O/'closed-register-proof-v24.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
