"""Qualify the real callback entries and complete sole literal caller."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import *
from collections import deque
from tools.tests.game_record_mode_registry_1511f990_static import rw,CFG,fields
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset

def functions():
    result={}
    for line in (B/'conker/retail_layout.us.txt').read_text().splitlines():
        p=line.split(',')
        if len(p)>=5 and p[0]in('init','game','debugger'):result[p[2]]=(p[0],int(p[3],0),int(p[4],0))
    return result

def body(name):
    section,start,end=functions()[name];offset=start-(0x10000000 if section=='init'else 0x15000000)+(0 if section=='init'else 0x2d4b0)
    rom=(R/'conker/conker.us.bin').read_bytes();raw=rom[offset:offset+end-start]
    path=O/('original-v27-'+name+'.bin')
    if path.exists():assert path.read_bytes()==raw
    else:path.write_bytes(raw)
    return start,tuple(struct.unpack('>'+str(len(raw)//4)+'I',raw))

def first_use(words,entry,start,reg,allow_private_save=False):
    code=dict(zip(range(entry,entry+len(words)*4,4),words));todo=deque([(start,None)]);seen=set();defs=set();saves=set();returns=set();calls=set()
    while todo:
        pc,pending=state=todo.popleft()
        if state in seen:continue
        seen.add(state);assert len(seen)<2000 and pc in code,(hex(pc),reg)
        w=code[pc];reads,writes=rw(w);op,rs,rt,rd,sa,f,imm=fields(w)
        if reg in reads:
            assert allow_private_save and op==43 and rs==29 and rt==reg,('incoming value consumed',hex(pc),reg,hex(w))
            saves.add(pc)
        if reg in writes:defs.add(pc);continue
        if pending is not None:todo.append((pending,None));continue
        if op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
            likely=op in(20,21,22,23)or op==1 and rt in(2,3)or op==17 and rs==8 and rt&2
            yes,no=True,True
            if op in(4,20)and rs==rt:no=False
            if op in(5,21)and rs==rt:yes=False
            if yes:todo.append((pc+4,pc+4+4*imm))
            if no:todo.append((pc+8,None)if likely else(pc+4,pc+8))
        elif op in(2,3):
            target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2)
            if op==3:
                assert reg not in (4,5,6,7),('argument needs explicit callee summary',reg)
                calls.add(target);todo.append((pc+4,pc+8))
            else:assert target in code;todo.append((pc+4,target))
        elif op==0 and f in(8,9):
            if f==8:
                assert rs==31;assert reg not in rw(code[pc+4])[0];returns.add(pc)
            else:
                assert reg not in(4,5,6,7);calls.add(None);todo.append((pc+4,pc+8))
        elif op==0 and f==13:pass
        else:todo.append((pc+4,None))
    return dict(states=len(seen),first_definitions=[hex(x)for x in sorted(defs)],private_saves=[hex(x)for x in sorted(saves)],returns_without_read=[hex(x)for x in sorted(returns)],C_ABI_calls_preserving_value=[None if x is None else hex(x)for x in sorted(calls,key=lambda x:-1 if x is None else x)])

def main():
    assert not(O/'ABI-progress-v27.json').exists()
    callback_rows={}
    for target in (*CALLBACKS,QUERY0,QUERY1):
        name='func_%08X'%target;entry,words=body(name)
        callback_rows[name]=dict(words=len(words),inherited_saved_roles={str(reg):first_use(words,entry,entry,reg,True)for reg in(18,19,20)})
    caller,words=body('func_10005020');assert caller==0x10005020 and len(words)==32
    callsites=[i for i,w in enumerate(words)if w>>26==3 and ((caller+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)==ENTRY]
    assert callsites==[15],callsites
    site=callsites[0];assert words[site+1]==0xafa4001c
    continuation={str(reg):first_use(words,caller,caller+4*(site+2),reg)for reg in(2,8,9,10,11,12,13,14,15,24,25)}
    symbols={n:r for _,n,r,_ in __import__('tools.experiments.game_actor_state_tick_integration',fromlist=['symbol_rows']).symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
    image=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(image,TABLE,16);assert struct.unpack_from('>4I',image,at)==(*CALLBACKS,0)
    q0,q0words=body('func_15181CC8') if False else (QUERY0,struct.unpack('>14I',(O/'original-v27-func_15181CC8.bin').read_bytes()))
    assert len(q0words)==14
    report=dict(passed=True,callback_entries=callback_rows,callback_table_nonnull_slots=list(map(hex,CALLBACKS)),null_next_slot_preserved=True,sole_literal_caller='func_10005020',caller_words=32,caller_frame=32,callsite_ROM='0x505c',A0_framebuffer_saved_to_caller_SP_plus_28_in_delay_slot=True,return_value_unused_before_definition=True,continuation_first_use=continuation,computed_callers_not_excluded=True,child_saved_register_proof_scope='First reads of inherited S2/S3/S4 are private frame saves or occur after local definition; opaque descendants retain the ordinary C ABI contract',source_installed=False,matching_credit=0)
    (O/'ABI-progress-v27.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(passed=True,callback_entries=len(callback_rows),caller_words=32,return_value_unused=True,scratch_registers_checked=len(continuation))),flush=True)

if __name__=='__main__':main()
