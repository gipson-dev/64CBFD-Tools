"""Bounded first-use audit of both literal callers and their real helpers."""
from tools.tests.game_entity_point_scan_150a64c8_match_protocol import *
from tools.tests.game_record_mode_registry_1511f990_static import fields

def master_code(path):
    text=(B/path).read_text()
    return {int(m[2],16):int(m[3],16) for m in re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text)}

def first_use(code,start,reg):
    # Public C callees consume their declared arguments, never incoming T0/T7.
    # Preserve the scratch register conservatively across those calls rather
    # than pretending each C callee necessarily overwrites it.
    c_abi={0x10003c40,0x10004074,0x150492cc,0x15047d60,0x15047c00}
    todo=deque([(start,(),None)]);seen=set();writes=set();returns=set();calls=set();indirect=set()
    def advance(pc,stack,pending):
        return [(pending,stack,None)] if pending is not None else [(pc+4,stack,None)]
    while todo:
        pc,stack,pending=state=todo.popleft()
        if state in seen:continue
        seen.add(state);assert len(seen)<10000
        assert pc in code,('Code missing',hex(pc),reg)
        word=code[pc];reads,defs=rw(word)
        assert reg not in reads,('Incoming scratch consumed',reg,hex(pc),hex(word))
        if reg in defs:writes.add(pc);continue
        op,rs,rt,rd,sa,fn,imm=fields(word)
        if pending is not None:
            todo.extend(advance(pc,stack,pending));continue
        if op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
            likely=op in(20,21,22,23)or op==1 and rt in(2,3)or op==17 and rs==8 and rt&2
            yes,no=True,True
            if op in(4,20)and rs==rt:no=False
            if op in(5,21)and rs==rt:yes=False
            if yes:todo.append((pc+4,stack,pc+4+4*imm))
            if no:todo.append((pc+8,stack,None)if likely else(pc+4,stack,pc+8))
        elif op in(2,3):
            target=((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
            if op==3:
                calls.add(target)
                if target in c_abi:todo.append((pc+4,stack,pc+8));continue
                assert target in code,('Unqualified call',hex(pc),hex(target),reg)
                assert len(stack)<5;todo.append((pc+4,stack+(pc+8,),target))
            else:todo.append((pc+4,stack,target))
        elif op==0 and fn==8:
            if rs==31:
                # This helper intentionally returns to its saved constant RA.
                if pc==0x150a3f54:todo.append((pc+4,stack,0x150a44dc))
                elif stack:todo.append((pc+4,stack[:-1],stack[-1]))
                else:
                    assert reg not in rw(code[pc+4])[0]
                    returns.add(pc)
            else:
                if pc==0x150ac288:
                    assert stack and stack[-1]==0x150ab5c8
                    indirect.add(pc);todo.append((pc+4,stack[:-1],stack[-1]));continue
                # Four continuation addresses are initialized by the actual
                # handwritten caller before the wrapper call. Use the exact
                # site-specific stored value; no external return is guessed.
                assert pc in(0x150ab404,0x150ab604,0x150ac2a4,0x150ab984),('Unqualified computed jump',hex(pc),reg)
                targets={0x150ab404:(0x150ab4a8,),0x150ab604:(0x150ab644,),0x150ab984:(0x150ab988,),0x150ac2a4:(0x150ac2ac,)}[pc]
                indirect.add(pc)
                for target in targets:todo.append((pc+4,stack,target))
        elif op==0 and fn==13:pass
        else:todo.append((pc+4,stack,None))
    return dict(states=len(seen),first_definitions=[hex(v)for v in sorted(writes)],returns_without_consumption=[hex(v)for v in sorted(returns)],qualified_C_ABI_calls_preserving_scratch=[hex(v)for v in sorted(calls&c_abi)],inlined_real_calls=[hex(v)for v in sorted(calls-c_abi)],bounded_indirect_sites=[hex(v)for v in sorted(indirect)])

def main():
    code={}
    for name in('D0F20','D86A0','DAC30','13BB20'):code.update(master_code('conker/asm/'+name+'.s'))
    report={}
    for name,start in(('coordinate',0x1510f6b0),('handwritten',0x150ab320)):
        report[name]={str(reg):first_use(code,start,reg)for reg in(8,15)}
    print(json.dumps(report,indent=2),flush=True)
    assert not(O/'caller-first-use-v4.json').exists()
    (O/'caller-first-use-v4.json').write_text(json.dumps(dict(passed=True,callers=report,scope='Incoming T0/T7 reads before first definition or real return; no full downstream semantic claim'),indent=2)+'\n')
if __name__=='__main__':main()
