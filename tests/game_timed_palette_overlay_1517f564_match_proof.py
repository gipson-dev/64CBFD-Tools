"""Qualify the overlay's complete raw instruction relation, without installation."""
from pathlib import Path
from copy import deepcopy
import hashlib,json,re,struct,sys
from tools.experiments.game_timed_palette_overlay_1517f564_match import O,R,B
from tools.tests import game_record_mode_registry_1511f990_symbolic as core
from tools.experiments.game_timed_palette_overlay_1517f564_match import payload,bound_blob,parse_object
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ENTRY=0x1517f564;FN='func_1517F564';LOOKUP=0x15048a40;DRAW=0x1517f08c
SOURCE=O/'candidate-v6-before-capture-triple-first.c';RAW=O/'candidate-v6-before-capture-triple-first-owner.o'

def streams():
    data,refs=payload(RAW,FN)
    symbols={n:int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows}
    return struct.unpack('>111I',(O/'original-target.bin').read_bytes()),tuple(bound_blob(data,refs,symbols))

class State(core.State):
    def step(self,w,site=None,refs=None):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op!=17 or fmt not in(16,20) or fn in(6,7):return super().step(w,site,refs)
        assert(fmt,fn)in((16,0),(16,2),(16,13),(20,32)),('unsupported FP',hex(w))
        args=(self.f[fs],self.f[ft])if fn in(0,2)else(self.f[fs],)
        if site==38:
            # Here both operands are finite: one is a converted unsigned byte;
            # the other is (real sine-table result + 1) * 0.5. Multiplication,
            # including signs of zero and flags, commutes in every rounding mode.
            assert fn==2 and fmt==16
            args=tuple(sorted(args,key=repr))
        key=(fmt,fn,args,self.csr)
        self.fp_trace.append(key);self.f[fd]=('FP-result',*key);self.csr=('FP-environment',*key)

def run(words,path,phase=0,corrupt=False):
    s=State();s.r[29]=core.addr('frame');pc=0;visited=[];calls=[];steps=0
    while True:
        steps+=1;assert steps<300;visited.append(pc);w=words[pc];op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;imm=((w&65535)^32768)-32768
        if op in(1,4,5,6,7,20,21,22,23):
            if pc==6:take=path!='gate-off'
            elif pc==12:take=path!='alpha-off'
            elif pc==19:take=path=='stale-blend'
            elif pc in(33,61,78,95):
                value=s.r[rs]
                assert isinstance(value,tuple)and value[:2]==('public-read',1),('unsigned byte bound missing',pc,value)
                take=True
            elif op==4 and rs==rt:take=True
            else:raise AssertionError(('unqualified branch',pc,hex(w)))
            likely=op in(20,21,22,23)or op==1 and rt in(2,3)
            if take or not likely:visited.append(pc+1);s.step(words[pc+1],pc+1)
            pc=pc+1+imm if take else pc+2
        elif op==3:
            target=0x10000000|((w&0x3ffffff)<<2);s.r[31]=ENTRY+4*pc+8
            visited.append(pc+1);s.step(words[pc+1],pc+1)
            if target==LOOKUP:
                phase_address=s.r[4];assert phase_address==('public-read',1,0x800ddd89)
                calls.append((target,phase_address))
                # Complete original leaf code is separately qualified for all
                # 256 phases. It has no writes and returns a finite F0.
                for reg in(1,2,3,4):s.r[reg]=core.sym('lookup-return-r'+str(reg))
                s.f[0]=('actual-finite-sine',phase);s.f[2]=core.sym('lookup-return-f2')
            else:
                assert target==DRAW
                args=tuple(s.r[4:8])+(s.memory.load(core.at(s.r[29],16),4),s.memory.load(core.at(s.r[29],20),4))
                calls.append((target,args,s.csr))
                # O32 integer/pointer interface: no floating arguments. Compare
                # the exact state at the callee entry before the common effect.
                assert args[-1]==0
                s.r[2]=('draw-return-cursor',args)
            pc+=2
        elif op==0 and w&63==8:
            assert rs==31;s.step(words[pc+1],pc+1);visited.append(pc+1);break
        else:s.step(w,pc);pc+=1
    return s,visited,calls

def interface():
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();edges=[];pointers=[]
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==ENTRY:pointers.append(hex(4*i))
        if w>>26 in(2,3)and(0x10000000|((w&0x3ffffff)<<2))==ENTRY:edges.append(hex(4*i))
    assert edges==['0x46fec'] and not pointers,(edges,pointers)
    # The phase wrapper and complete quarter-wave lookup are original text.
    start,end=0x150489b0,0x15048a70;at=elf_slot_offset(image,start,end-start)
    code=dict(zip(range(start,end,4),struct.unpack('>'+str((end-start)//4)+'I',image[at:at+end-start])))
    table_at=elf_slot_offset(image,0x8009a220,260);table=image[table_at:table_at+260];floats=struct.unpack('>65f',table)
    assert all(-1<=v<=1 for v in floats)and sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    results=[]
    for phase in range(256):
        s=core.State();s.r[4]=phase;s.r[31]=0x12345678;s.r[29]=core.addr('frame')
        core.run_lookup(s,LOOKUP,code)
        value=s.f[0];negative=isinstance(value,tuple)and value[:3]==('FP-result',16,7)
        base=value[3][0]if negative else value
        assert base[0:2]==('public-read',4)and isinstance(base[2],int)
        assert 0x8009a220<=base[2]<=0x8009a320 and base[2]%4==0
        assert not s.memory.public_writes
        f=struct.unpack_from('>f',table,base[2]-0x8009a220)[0];f=-f if negative else f
        results.append(f)
    # Draw helper's incoming FPR values are all dead before first use.
    master=(R/'conker/asm/1AC2F0.s').read_text();a=master.index('glabel func_1517F08C\n');z=master.index('endlabel func_1517F08C',a)
    draw=[int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',master[a:z])]
    assert len(draw)==197
    # A proper CFG definite-definition check is required: do not infer this
    # from register numbers or a linear scan through branches.
    from tools.tests.game_record_mode_registry_1511f990_static import CFG
    cfg=CFG(draw,DRAW);all_f=frozenset(range(32));ins={n:all_f for n in cfg.edges};outs=dict(ins);ins[cfg.start]=frozenset();changed=True
    def rw(w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op==49:return set(),{ft}
        if op==57:return{ft},set()
        if op!=17:return set(),set()
        if fmt==0:return{fs},set()
        if fmt==4:return set(),{fs}
        if fmt in(2,6,8):return set(),set()
        assert fmt in(16,20)
        return({fs,ft}if fn in(0,1,2,3)or fn>=48 else{fs}),({fd}if fn<48 else set())
    assert not cfg.calls
    while changed:
        changed=False
        for n in cfg.edges:
            before=frozenset.intersection(*(outs[v]for v in cfg.predecessors[n]))if cfg.predecessors[n]else all_f
            if n==cfg.start:before=frozenset()
            use,defs=rw(draw[n[1]])if n[0]in('i','d')else(set(),set())
            after=before|defs
            if before!=ins[n]or after!=outs[n]:ins[n]=before;outs[n]=after;changed=True
    incoming=set()
    for n in cfg.edges:
        if n[0]in('i','d'):incoming|=rw(draw[n[1]])[0]-ins[n]
    assert not incoming,incoming
    row=dict(passed=True,exact_ROM_entry_edges=edges,exact_word_pointers=pointers,computed_callers_not_excluded=True,actual_lookup_words=len(code),actual_lookup_phases=256,lookup_finite_range=[min(results),max(results)],lookup_table_SHA256=hashlib.sha256(table).hexdigest(),draw_words=197,draw_CFG_states=len(cfg.edges),draw_incoming_FPRs=sorted(incoming),source_installed=False,matching_credit=0)
    output=O/'interface-qualification-v7.json'
    if output.exists():assert json.loads(output.read_bytes())==row
    else:output.write_text(json.dumps(row,indent=2)+'\n')
    return row

def main():
    assert not(O/'symbolic-qualification-v7.json').exists();interface_row=interface();original,raw=streams();assert len(original)==len(raw)==111
    assert original[20]==raw[20]==0xc7a20020 and original[0]==raw[0]==0x27bdffd0
    cover=[set(),set()];partitions=0;fpr_differences=set()
    for path in('gate-off','alpha-off','stale-blend','wave'):
        for phase in(range(256)if path=='wave'else[0]):
            machines=[run(w,path,phase)for w in(original,raw)];a,b=(v[0]for v in machines)
            assert a.memory.signature()==b.memory.signature()and a.memory.trace==b.memory.trace,(path,'ordered memory')
            assert a.fp_trace==b.fp_trace and a.csr==b.csr,(path,'ordered FP and CSR')
            assert machines[0][2]==machines[1][2],(path,'exact callee input')
            assert a.r==b.r and(a.hi,a.lo)==(b.hi,b.lo),(path,'GPR/HI/LO')
            assert a.f[20:]==b.f[20:] and a.r[29]==core.addr('frame')and a.r[31]==core.sym('r31')
            fpr_differences|={i for i in range(20)if a.f[i]!=b.f[i]}
            for i,(_,vis,_)in enumerate(machines):cover[i].update(vis)
            partitions+=1
    dead=set(range(111))-cover[0];assert dead=={35,36,37,63,64,65,66,80,81,82,83,97,98,99,100},dead
    differences=[i for i,(a,b)in enumerate(zip(original,raw))if a!=b];assert len(differences)==17
    # Negative controls target independent input, RGB roles and alpha arithmetic.
    controls=[]
    for name,index,word,path in(('wrong-stack-home',20,raw[20]+4,'stale-blend'),('wrong-blue-input',93,raw[93]^0x800,'stale-blend'),('wrong-alpha-operation',38,raw[38]^1,'wave')):
        bad=list(raw);bad[index]=word
        try:
            a=run(original,path)[0];b=run(bad,path)[0]
            equal=(a.r,a.memory.trace,a.fp_trace,a.csr)==(b.r,b.memory.trace,b.fp_trace,b.csr)
        except(AssertionError,core.Rejected):equal=False
        assert not equal,name;controls.append(name)
    row=dict(passed=True,function=FN,partitions=partitions,original_words=111,raw_words=111,frame=48,direct_words=94,guard_words=17,guard_indices=differences,ordered_memory_and_FP_operations_equal=True,symbolic_stale_blend_same_incoming_SP_offset=-16,all_GPR_saved_FP_HILO_SP_RA_equal=True,caller_saved_FPR_role_differences=sorted(fpr_differences),callee_incoming_FPRs=[],dead_words_proved_by_unsigned_byte_bounds=sorted(dead),alpha_finite_multiply_commutation_only=True,effective_controls=controls,portable_C_indeterminate_branch_claimed=False,hardware_trap_fault_all_register_identity_claimed=False,source_installed=False,matching_credit=0)
    (O/'symbolic-qualification-v7.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
