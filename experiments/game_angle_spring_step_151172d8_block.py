from tools.experiments import game_angle_spring_step_151172d8_packet as target_packet
"""Closed temporary-register and unescaped four-cell private-frame normalization.

No arithmetic change, control-flow change, insertion, omission, frame resize or
public read elimination is allowed. The proof's observation boundary is the o32
interfaces and ordinary public objects disjoint from the unescaped private frame.
Hidden-register observers, private-frame introspection, MMIO and fault prefixes
are outside that boundary. Guest/native/callee/image acceptance is still separate.
"""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
from tools.experiments import game_angle_spring_step_151172d8_compile as r
CELL_MAP={0x30:0x24,0x24:0x2C,0x28:0x34,0x2C:0x20}
GP=[(5,24,{5:2},'captured-control'),(24,34,{24:3,25:24},'sound-index'),(39,40,{8:25},'sound-range'),(51,55,{9:8},'timestep')]
FP=[(12,14,{0:8},'target-conversion'),(55,60,{8:10,10:4,4:6},'timestep-conversion'),(72,76,{6:8,8:10},'acceleration-products'),(80,82,{10:4},'damping')]

def fields(w):
    op=w>>26;fmt=w>>21&31;fn=w&63
    if op==0:
        if fn in(0,2,3):return(16,11),()
        if fn==8:return(21,),()
        if fn in(33,35,36,37):return(21,16,11),()
        raise AssertionError(('Unsupported SPECIAL',hex(w)))
    if op in(2,3):return(),()
    if op==15:return(16,),()
    if op in(4,5,9,12,13,14,20,21,33,35,43):return(21,16),()
    if op in(49,57):return(21,),(16,)
    if op==17:
        if fmt in(0,4):return(16,),(11,)
        if fmt==8:return(),()
        assert fmt in(16,20),(fmt,hex(w))
        if fn in(0,1,2,3):return(),(11,16,6)
        if fn in(4,5,6,7,32,36):return(),(11,6)
        if fn in(50,60,62):return(),(11,16)
    raise AssertionError(('Unsupported instruction',hex(w)))

def uses(w,kind):
    op=w>>26;rs,rt,rd=w>>21&31,w>>16&31,w>>11&31;fmt=rs;fn=w&63
    read=set();write=set()
    if kind=='gp':
        if op==0:
            if fn in(0,2,3):read={rt};write={rd}
            elif fn==8:read={rs}
            else:read={rs,rt};write={rd}
        elif op==3:write={31}
        elif op==15:write={rt}
        elif op in(4,5,20,21):read={rs,rt}
        elif op in(9,12,13,14):read={rs};write={rt}
        elif op in(33,35):read={rs};write={rt}
        elif op==43:read={rs,rt}
        elif op in(49,57):read={rs}
        elif op==17 and fmt==4:read={rt}
        elif op==17 and fmt==0:write={rt}
        return read-{0},write-{0}
    if op==49:write={rt}
    elif op==57:read={rt}
    elif op==17:
        fs,ft,fd=w>>11&31,w>>16&31,w>>6&31
        if fmt==4:write={fs}
        elif fmt==0:read={fs}
        elif fmt!=8:
            read={fs,ft}if fn in(0,1,2,3,50,60,62)else{fs}
            if fn not in(50,60,62):write={fd}
    return read,write

def rename(w,gp,fp):
    gs,fs=fields(w)
    for shifts,mapping in((gs,gp),(fs,fp)):
        for shift in shifts:
            old=w>>shift&31
            if old in mapping:w=(w&~(31<<shift))|(mapping[old]<<shift)
    return w

def canonical(words,refs,cell_map=CELL_MAP):
    assert len(words)==114 and words[0]==0x27BDFFC8 and words[111]==0x27BD0038
    assert len(cell_map)==len(set(cell_map.values()))==4
    assert all(0x20<=v<=0x34 and v%4==0 for v in[*cell_map,*cell_map.values()])
    result=[]
    for i,w in enumerate(words):
        gp={};fp={}
        for start,end,mapping,_ in GP:
            if start<=i<=end:gp.update(mapping)
        for start,end,mapping,_ in FP:
            if start<=i<=end:fp.update(mapping)
        if w>>26 in(49,57)and w>>21&31==29:
            off=w&65535;assert off in set(cell_map)|{0x3C},(i,hex(w))
            w=(w&0xFFFF0000)|cell_map.get(off,off)
        result.append(rename(w,gp,fp))
    return tuple(result),refs

def paths(words):
    todo=[(0,())];result=[]
    while todo:
        pc,trace=todo.pop();assert 0<=pc<114 and pc not in trace
        w=words[pc];op=w>>26;fmt=w>>21&31;rt=w>>16&31;fn=w&63
        branch=op in(4,5,20,21)or(op==17 and fmt==8)
        if branch:
            signed=(w&65535)-0x10000 if w&32768 else w&65535;target=pc+1+signed
            possible=(True,)if op in(4,20)and fmt==rt else(False,)if op in(5,21)and fmt==rt else(True,False)
            likely=op in(20,21)or(op==17 and bool(rt&2))
            for taken in possible:
                seq=trace+(pc,)+((pc+1,)if taken or not likely else())
                todo.append((target if taken else pc+2,seq))
        elif op==3:todo.append((pc+2,trace+(pc,pc+1)))
        elif op==0 and fn==8:
            assert fmt==31;result.append(trace+(pc,pc+1))
        else:
            assert op!=2;todo.append((pc+1,trace+(pc,)))
    assert result and all(t[-1]==113 for t in result)
    return result

def close_lifetimes(words,traces,groups,kind,side):
    caller_gp={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25}
    for start,end,mapping,label in groups:
        keys=set(mapping if side=='raw'else mapping.values());assert len(keys)==len(mapping)
        for trace in traces:
            active=[i for i in trace if start<=i<=end]
            if not active:continue
            defined=set()
            for i in active:
                reads,writes=uses(words[i],kind)
                assert(reads&keys)<=defined,('Read before role definition',label,side,i,reads&keys,defined)
                defined|=writes&keys
            live=set(keys)
            for i in trace[trace.index(active[-1])+1:]:
                reads,writes=uses(words[i],kind)
                if words[i]>>26==3:
                    args={4,5,6,7}if i==45 and kind=='gp'else{12,14}if i==61 and kind=='fp'else set()
                    assert not(live&args),('Renamed live call argument',label,side,i,live&args)
                    live-=caller_gp if kind=='gp'else set(range(20))
                if words[i]>>26==0 and words[i]&63==8 and kind=='fp':reads|={0}
                assert not(reads&live),('Role escaped its interval',label,side,i,reads&live)
                live-=writes
            assert not(live- (caller_gp if kind=='gp'else set(range(20))))

def stack_objects(words,traces,raw):
    cells=set(CELL_MAP if raw else CELL_MAP.values())
    touched=set();written=set()
    for trace in traces:
        initialized=set()
        for i in trace:
            w=words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31;off=w&65535
            if op in(49,57)and rs==29 and off in cells:
                touched.add(off)
                if op==57:initialized.add(off);written.add(off)
                else:assert off in initialized,('Private read before write',raw,i,hex(off))
            gr,_=uses(w,'gp')
            if 29 in gr:
                assert(op in(35,43,49,57)and rs==29 and not(op==43 and rt==29))or(op==9 and rs==rt==29),(i,hex(w))
    assert touched==written==cells

def main():
    target_packet.prepare()
    target=r.O/'replay-original-target.o';p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(target),str(r.O/'original-func_151172D8.s')],cwd=r.R,capture_output=True,text=True)
    assert p.returncode==0 and not(p.stdout or p.stderr),p.stderr
    raw,refs=r.payload(r.O/'selected-owner.o',r.FN);truth,truth_refs=r.payload(target,r.FN)
    words=struct.unpack('>114I',raw);original=struct.unpack('>114I',truth)
    assert canonical(words,refs)==(original,truth_refs)
    symbols={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    assert struct.pack('>114I',*r.bound_blob(truth,truth_refs,symbols))==(r.O/'original-func_151172D8.bin').read_bytes()
    traces=paths(words);assert traces==paths(original)
    for side,stream in(('raw',words),('original',original)):
        close_lifetimes(stream,traces,GP,'gp',side);close_lifetimes(stream,traces,FP,'fp',side)
        stack_objects(stream,traces,side=='raw')
    changes=[i for i,(a,b)in enumerate(zip(words,original))if a!=b or refs.get(i*4,[])!=truth_refs.get(i*4,[])]
    assert len(changes)==36
    controls=[]
    for label,index,xor in[('wrong-target-word-source',8,1<<16),('wrong-private-target-slot',53,4),('wrong-float-product-source',59,1<<16),('wrong-restored-actor-home',65,4)]:
        bad=list(words);bad[index]^=xor
        try:assert canonical(bad,refs)==(original,truth_refs)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    bad_refs={i:list(v)for i,v in refs.items()};bad_refs[51*4]=[('R_MIPS_HI16','D_800BE9E0')]
    try:assert canonical(words,bad_refs)==(original,truth_refs)
    except AssertionError:controls.append('wrong-HI-binding-with-same-current-high-literal')
    else:raise AssertionError('Ineffective binding control')
    q=dict(function=r.FN,words=114,frame=56,direct_words_and_bindings=78,checked_words=36,
           complete_instruction_and_binding_identity_after_role_normalization=True,
           private_float_cells={hex(a):hex(b)for a,b in CELL_MAP.items()},
           all_private_cells_initialized_before_every_read=True,private_addresses_do_not_escape=True,
           RA_argument_homes_and_outgoing_argument_slots_unchanged=True,
           all_GP_FP_role_definitions_and_dead_boundaries_checked=True,overapproximated_branch_paths=len(traces),
           no_public_read_elimination_or_arithmetic_change=True,insertions=0,omissions=0,
           effective_controls=controls,scope='o32 call/return interfaces; ordinary public objects disjoint from unescaped private frame; no hidden-register observer, MMIO or fault-prefix claim',
           remaining_acceptance='Caller/callee ABI audit, guest/native, both padders, actual recipe, rebases, image and production remain required',
           source_installed=target_packet.installed(),matching_credit=0,script_SHA256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (r.O/'replay-block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
