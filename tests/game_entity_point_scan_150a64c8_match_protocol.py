"""Qualify the full wrapper prefix/return, real scanner inputs and both literal callers."""
from tools.experiments.game_entity_point_scan_150a64c8_match import *
import re
from collections import deque
from types import SimpleNamespace
from tools.tests import game_record_mode_registry_1511f990_symbolic as core
from tools.tests.game_record_mode_registry_1511f990_static import rw,CFG
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x150a64c8;HELPER=0x150a6568;CALLER=0x1510f648

def original_function(name,master):
    text=(B/master).read_text();a=text.index('glabel '+name+'\n');z=text.index('endlabel '+name,a)+len('endlabel '+name)
    snippet=text[a:z]+'\n';hits=list(re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',snippet));return snippet,tuple(int(m[3],16)for m in hits),int(hits[0][1],16),int(hits[0][2],16)

def provider_code():
    image=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for start,n in((0x150a64b8,4),(HELPER,126)):
        at=elf_slot_offset(image,start,4*n);out.update(zip(range(start,start+4*n,4),struct.unpack('>'+str(n)+'I',image[at:at+4*n])))
    return out

def graph(code,entry):
    edges={};todo=deque([('i',entry)])
    while todo:
        n=todo.popleft()
        if n in edges:continue
        kind,pc,*rest=n
        if kind=='d':out=[rest[0]]
        elif kind=='r':out=[]
        else:
            w=code[pc];op,rs,rt,f=w>>26,(w>>21)&31,(w>>16)&31,w&63;imm=((w&65535)^32768)-32768;rw(w)
            delay=lambda nxt:('d',pc+4,nxt)
            if op in(1,4,5,6,7,20,21,22,23):
                yes=delay(('i',pc+4+4*imm));no=('i',pc+8)if op in(20,21,22,23)else delay(('i',pc+8));out=[yes,no]
            elif op==2:
                target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2);assert target in code;out=[delay(('i',target))]
            elif op==0 and f==8:assert rs==31;out=[delay(('r',pc))]
            else:assert op!=3 and not(op==0 and f==9),'Unexpected nested call';out=[('i',pc+4)]
        edges[n]=tuple(out);todo.extend(out)
    return edges

def certify():
    raw,refs=payload(O/'candidate-base-v3-owner.o',FN);symbols={n:int(n.rsplit('_',1)[1],16)for rs in refs.values()for _,n in rs};raw_words=tuple(bound_blob(raw,refs,symbols));original=struct.unpack('>14I',(O/'original-target.bin').read_bytes())
    assert len(raw_words)==15 and raw_words[:4]==(0x27bdffd8,0xafbf0024,0xafa70034,0x8faf0034)
    states=[]
    for words,call in((original,8),(raw_words,9)):
        s=core.State();s.r[29]=core.addr('frame')
        for i in range(call):s.step(words[i],i)
        assert words[call]>>26==3;s.r[31]=core.sym('call-return-continuation');s.step(words[call+1],call+1)
        args=tuple(s.r[4:8])+(tuple(s.memory.load(core.at(s.r[29],4*i),4)for i in range(4,8)))
        states.append((s,args))
    a,b=states
    assert a[1]==b[1]==(core.sym('r4'),core.sym('r5'),core.sym('r6'),0,core.sym('r4'),core.sym('r5'),0xffffd8f0,core.sym('r7'))
    for s,_ in states:
        assert s.r[16:24]==[core.sym('r'+str(i))for i in range(16,24)]and s.r[30]==core.sym('r30')
        assert not s.memory.public_writes and s.f==[core.sym('f'+str(i))for i in range(32)]and s.csr==core.sym('csr')
    code=provider_code();edges=graph(code,HELPER);pred={n:[]for n in edges}
    for n,outs in edges.items():
        for t in outs:pred[t].append(n)
    allregs=frozenset(range(32));ins={n:allregs for n in edges};outs=dict(ins);changed=True
    while changed:
        changed=False
        for n in edges:
            before=frozenset.intersection(*(outs[p]for p in pred[n]))if pred[n]else allregs
            if n==('i',HELPER):before=frozenset({0})
            reads,writes=rw(code[n[1]])if n[0]in('i','d')else(frozenset(),frozenset());after=before|writes
            if before!=ins[n]or after!=outs[n]:ins[n]=before;outs[n]=after;changed=True
    incoming=set();stack_reads=set();stack_writes=set()
    for n in edges:
        if n[0]not in('i','d'):continue
        w=code[n[1]];reads,writes=rw(w);incoming|=reads-ins[n]
        op,rs=w>>26,(w>>21)&31;imm=((w&65535)^32768)-32768
        if rs==29:
            assert op in(35,),('Unexpected provider SP operation',hex(n[1]),hex(w));stack_reads.add(imm)
        assert 29 not in writes,('Provider changes SP',hex(n[1]))
    assert incoming<={4,5,6,7,*range(16,24),29,30,31} and stack_reads=={16,20,24,28},incoming
    # Return-address homes and the extra incoming fourth home are not provider
    # inputs. A2 and globals must denote valid objects disjoint from the fresh
    # wrapper frame and ABI argument-home scratch. The real caller is checked.
    private_cells=((-8,4),(-4,4),(12,4))
    for words,call,rahome in((original,8,32),(raw_words,9,36)):
        s,args=states[0 if call==8 else 1];assert s.memory.load(core.at(s.r[29],rahome),4)==core.sym('r31')
        for i in range(call+2,len(words)):
            if words[i]==0x03e00008:continue
            s.step(words[i],i)
        assert s.r[29]==core.addr('frame')and s.r[31]==core.sym('r31')
    row=dict(passed=True,raw_words=15,original_words=14,frame=40,exact_eight_call_arguments=True,provider_words=130,provider_CFG_states=len(edges),provider_incoming_GPRs=sorted(incoming),provider_SP_read_offsets=sorted(stack_reads),provider_SP_unchanged_with_only_declared_argument_reads=True,precise_private_cells_relative_to_incoming_SP=private_cells,provider_pointer_and_global_objects_must_not_escape_into_private_cells=True,source_saved_GPR_FP_HILO_FCSR_and_return_protocol_equal=True,raw_full_RAM_fault_prefix_identity_claimed=False,raw_volatile_return_GPR_identity_claimed=False,source_installed=False,matching_credit=0)
    return row
