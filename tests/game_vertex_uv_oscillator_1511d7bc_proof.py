"""Closed scheduling, actual-lookup footprint and loop-register correspondence.

Valid public objects do not overlap the fresh, unescaped automatic frame.
Raw instruction/fault-prefix identity is deliberately not asserted. The
normalized output will retain every original instruction and binding.
"""
from pathlib import Path
from collections import deque
import ast,hashlib,json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests.game_vertex_uv_oscillator_1511d7bc_static import CFG,ALL,SAVED,fields,rw
from tools.tests.game_vertex_uv_oscillator_1511d7bc_symbolic import State,Memory,Rejected,require,sym,addr,binary,condition,restrict_angle,run_lookup
TOP=frozenset((a,b)for a in range(32)for b in range(32))
from tools.tests.game_vertex_uv_oscillator_1511d7bc_relation import skeleton,paired_transfer as paired_instruction
VOLATILE=frozenset({1,2,3,*range(4,16),24,25,31})

def prefix_facts(words):
    cfg=CFG(words,p.ENTRY);unknown=tuple([0]+[None]*31);inside={n:unknown for n in cfg.edges};outside=dict(inside);changed=True;passes=0
    def transfer(n,values):
        v=list(values);kind,i,*_=n
        if kind=='c':
            for r in VOLATILE:v[r]=None
        elif kind in('i','d'):
            w=words[i];op,rs,rt,rd,sa,f,imm=fields(w);reads,writes=rw(w)
            for r in writes:v[r]=None
            a,b=values[rs],values[rt]
            if op==0 and f in(0,2,3)and b is not None:v[rd]=binary({0:'sll',2:'srl',3:'sra'}[f],b,sa)
            elif op==0 and f in(33,35,36,37,38,42,43):
                if a is not None and b is not None:v[rd]=binary({33:'add',35:'sub',36:'and',37:'or',38:'xor',42:'slt',43:'sltu'}[f],a,b)
                elif f in(33,37,38)and a==0:v[rd]=b
                elif f in(33,37,38)and b==0:v[rd]=a
            elif op in(9,10,11,12,13,14)and a is not None:v[rt]=binary({9:'add',10:'slt',11:'sltu',12:'and',13:'or',14:'xor'}[op],a,imm&0xffffffff if op in(9,10,11)else w&65535)
            elif op==15:v[rt]=(w&65535)<<16
        v[0]=0;return tuple(v)
    while changed:
        changed=False;passes+=1;require(passes<1000,'Constant fixed point did not close')
        for n in cfg.edges:
            ps=cfg.predecessors[n];rows=[outside[x]for x in ps]
            new=tuple(rows[0][r]if rows and all(x[r]==rows[0][r]for x in rows)else None for r in range(32))
            if n==cfg.start:new=unknown
            new=(0,*new[1:]);out=transfer(n,new)
            if inside[n]!=new or outside[n]!=out:changed=True;inside[n]=new;outside[n]=out
    require(inside[('i',52)][5]==0,('Prefix does not establish zero A1',inside[('i',52)][5]))
    require(inside[('d',67,('c',66))][5]==0,'Index home is not written from a known zero')
    require(words[67]==0xafa50040,'Unexpected counter spill home/delay')
    return dict(CFG_states=len(cfg.edges),fixed_point_passes=passes,A1_at_word52=0,A1_at_real_sine_delay67=0,index_home='SP+0x40',no_allocator_or_other_volatile_writes_assumed=True)

def initial():
    s=State();s.r[2]=sym('packed');s.r[5]=0;s.r[8]=sym('state');s.r[9]=sym('coordinates');s.r[16]=addr('record');s.r[29]=addr('frame')
    s.memory.store(addr('frame',0x18),sym('incoming-S0'),4);s.memory.store(addr('frame',0x1c),sym('incoming-RA'),4);s.memory.trace=[];return s
def steps(s,words,refs,begin,end):
    for i in range(begin,end):s.step(words[i],i,refs)
def call_start(s,i):s.r[31]=p.ENTRY+4*(i+2)
def same_effects(a,b,label):
    require(a.memory.signature()==b.memory.signature(),(label,'Complete memory relation differs'))
    require((a.f,a.hi,a.lo,a.csr)==(b.f,b.hi,b.lo,b.csr),(label,'FP/HILO/environment differs'))
def required_equal(a,b,registers,label):
    require(all(a.r[r]==b.r[r]for r in registers),(label,'Incoming GPR demand differs',[r for r in registers if a.r[r]!=b.r[r]]))
def relation(a,b):return frozenset((i,j)for i in range(32)for j in range(32)if a.r[i]==b.r[j])
def public_trace(s):return[e for e in s.memory.trace if not isinstance(e[1],tuple)or e[1][:2]!=('address','frame')]
def tail_entry(s,words,refs):
    steps(s,words,refs,129,131);call_start(s,131);s.step(words[132],132,refs)
def symbolic_cases(a,ar,b,br,code,demands,emit=True):
    x,y=initial(),initial();steps(x,a,ar,52,66);steps(y,b,br,52,66);call_start(x,66);call_start(y,66);x.step(a[67],67,ar);y.step(b[67],67,br)
    same_effects(x,y,'pre-sine schedule');require(public_trace(x)==public_trace(y),'Public access order differs before sine')
    required_equal(x,y,{4,29,31},'actual sine demand');require(x.r[4]==y.r[4],'Angle expressions differ');angle=x.r[4]
    require(angle[0]=='and'and 255 in angle[1:],'Angle is not the complete unsigned byte domain')
    require(x.memory.initialized(0x34,4)and x.memory.initialized(0x38,4)and x.memory.initialized(0x40,4),'Speculated coefficient/counter homes are not initialized')
    common=TOP;rows=[];footprint=set();zero_returns=[]
    for value in range(256):
        q,r=restrict_angle(x,angle,value),restrict_angle(y,angle,value)
        for name,site in(('func_15048A40',66),('func_150489B0',69)):
            entry=p.SYMBOLS[name]
            if site==69:
                q.step(a[68],68,ar);r.step(b[68],68,br);call_start(q,69);call_start(r,69);q.step(a[70],70,ar);r.step(b[70],70,br)
            required_equal(q,r,{4,29,31},name+' actual complete input');before_q=len(q.memory.trace);before_r=len(r.memory.trace)
            run_lookup(q,entry,code);run_lookup(r,entry,code);same_effects(q,r,name+' complete output')
            require(q.r[29]==r.r[29]==addr('frame'),'Lookup did not restore target SP')
            for e in q.memory.trace[before_q:]+r.memory.trace[before_r:]:
                if e[0]=='W':
                    require(isinstance(e[1],tuple)and e[1][:2]==('address','frame'),'Lookup writes public memory')
                    for off in range(e[1][2],e[1][2]+e[2]):require(off<=15,('Lookup writes a private target home',off));footprint.add(off)
            require(q.memory.load(addr('frame',0x40),4)==r.memory.load(addr('frame',0x40),4)==0,'Lookup invalidated the counter-zero fact')
        q.memory.trace=[];r.memory.trace=[];q.fp_trace=[];r.fp_trace=[]
        steps(q,a,ar,71,82);steps(r,b,br,71,84);ca,cb=condition(q,a[82]),condition(r,b[84]);require(ca==cb,'Count branch predicates differ')
        q.step(a[83],83,ar);r.step(b[85],85,br);same_effects(q,r,'count branch/delay');require(public_trace(q)==public_trace(r),'Phase/ticks/count public access sequence differs')
        # The raw zero-count path reads two initialized private homes. They
        # were written before sine and cannot be touched by either lookup.
        spec=[item for item in r.reads if item[0]in(78,79)]
        require([(v[1],v[2])for v in spec]==[(addr('frame',0x38),4),(addr('frame',0x34),4)],'Unexpected speculative spill accesses')
        z,w=q.copy(),r.copy();tail_entry(z,a,ar);tail_entry(w,b,br);same_effects(z,w,'zero-count material entry');required_equal(z,w,demands,'zero-count material entry')
        zero_returns.append(hashlib.sha256(repr((z.memory.signature(),z.f,z.hi,z.lo,z.csr,tuple(z.r[k]for k in demands))).encode()).hexdigest())
        steps(q,a,ar,84,104);steps(r,b,br,86,104);same_effects(q,r,'positive-count loop ingress');require(q.fp_trace==r.fp_trace,'FP operations or their ordering differ')
        require(q.r[5]==r.r[5]==0,'Loop index is not zero at induction setup');E=relation(q,r);common&=E
        rows.append(dict(angle=value,initial_register_relation_pairs=len(E),FP_operations_literal_order=6,zero_path_entry_sha256=zero_returns[-1]))
    return common,dict(unsigned_byte_cases=256,all_other_word_values_symbolic=True,private_lookup_write_offsets=sorted(footprint),initialized_speculated_homes=[0x34,0x38],counter_zero_home=0x40,complete_FP_operation_sequences_correspond=True,FP_rewrite_or_commutation=False,zero_path_material_GPR_demands=sorted(demands),zero_path_entry_hashes=zero_returns,loop_entry_relation_pairs=sorted(common),cases=rows)

def loop_proof(a,b,seed,demands):
    ca,cb=CFG(a,p.ENTRY),CFG(b,p.ENTRY);start=('i',104);todo=deque([start]);nodes={}
    while todo:
        n=todo.popleft()
        if n in nodes:continue
        require(n[1]>=104,('Loop/tail leaves proved region',n));require(ca.edges[n]==cb.edges[n],('Loop CFG differs',n));nodes[n]=ca.edges[n];todo.extend(nodes[n])
    require(all(skeleton(a[n[1]])==skeleton(b[n[1]])for n in nodes if n[0]in('i','d')),'Loop/tail non-GPR fields differ')
    pred={n:[]for n in nodes}
    for n,outs in nodes.items():
        for v in outs:pred[v].append(n)
    inside={n:TOP for n in nodes};outside=dict(inside);passes=0;changed=True
    def transfer(n,E,check=False):
        if n[0]=='c':
            require(ca.calls[n[1]]==cb.calls[n[1]]==dict(target=p.SYMBOLS['func_1511A494'],tail=False),'Unexpected tail helper')
            if check:require(all((r,r)in E for r in demands),'Actual material helper consumes an unpaired register')
            return frozenset((x,y)for x,y in E if x in SAVED and y in SAVED)
        return paired_instruction(n,E,a,b,ca,set(),check)
    while changed:
        changed=False;passes+=1;require(passes<1000,'Loop relation did not close')
        for n in nodes:
            v=frozenset.intersection(*(outside[x]for x in pred[n]))if pred[n]else TOP
            if n==start:v&=seed
            out=transfer(n,v)
            if v!=inside[n]or out!=outside[n]:changed=True;inside[n]=v;outside[n]=out
    for n in nodes:transfer(n,inside[n],True)
    return dict(CFG_states=len(nodes),fixed_point_passes=passes,all_loop_instruction_addresses_values_and_control_inputs_correspond=True,actual_material_helper_demands=sorted(demands),all_o32_preserved_GPRs_SP_RA_equal_at_return=True,raw_all_return_GPR_identity_claimed=False,certificate=[dict(state=repr(n),equal_register_pairs=sorted(inside[n]))for n in nodes])

def certify(blob,refs,code=None,extra_material_reads=()):
    original,orefs=p.payload(p.O/'original-qualified-v28.o',p.FN)
    require(sorted(x for values in refs.values()for x in values)==sorted(x for values in orefs.values()for x in values),'Symbol binding multiset changed')
    a=tuple(p.bound_blob(original,orefs,p.SYMBOLS));b=tuple(p.bound_blob(blob,refs,p.SYMBOLS));require(len(a)==len(b)==138,'Wrong function length');require(a[:52]==b[:52],'Literal prefix changed')
    require({i:c['target']for i,c in CFG(a,p.ENTRY).calls.items()}=={i:c['target']for i,c in CFG(b,p.ENTRY).calls.items()},'Call sites/identities changed')
    facts=prefix_facts(a);require(prefix_facts(b)==facts,'Counter constant proof differs')
    info=json.loads((p.O/'provider-demands-v31.json').read_bytes());require(info['actual_complete_math_inputs']==[4,29,31],'Actual math input summary changed');demands=set(info['material_helper_conservative_inputs'])|set(extra_material_reads)
    if code is None:
        code={}
        for entry,name in((p.SYMBOLS['func_15048A40'],'sine-lookup-func_15048A40'),(p.SYMBOLS['func_150489B0'],'cosine-lookup-func_150489B0')):
            data=(p.O/('original-'+name+'.bin')).read_bytes();code.update({entry+4*i:w for i,w in enumerate(struct.unpack('>'+str(len(data)//4)+'I',data))})
    seed,phase=symbolic_cases(a,orefs,b,refs,code,demands);loop=loop_proof(a,b,seed,demands)
    return dict(function=p.FN,raw_words=138,retail_words=138,frame=72,direct_words=sum(x==y for x,y in zip(a,b)),guards=sum(x!=y for x,y in zip(a,b)),literal_prefix_words=52,prefix_constant_facts=facts,phase=phase,loop=loop,valid_fresh_unescaped_frame_disjoint_from_public_objects=True,raw_fault_prefix_or_instruction_access_order_identity_claimed=False,all_public_and_complete_private_return_memory_and_FP_correspond=True,source_installed=False,matching_credit=0)

def main():
    raw=p.O/'candidate-v15-cache-and-path-counter-make/src/game/generated_142560.c.o.compact';blob,refs=p.payload(raw,p.FN);row=certify(blob,refs)
    (p.O/'closed-scheduling-proof-v43.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('phase','loop')}),flush=True)
if __name__=='__main__':main()
