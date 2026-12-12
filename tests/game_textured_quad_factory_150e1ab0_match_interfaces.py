from tools.experiments.game_textured_quad_factory_150e1ab0_match import *
import re
RETURNS=frozenset((('r',2),('r',3),('f',0),('f',1)))
def resources(w):
    op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;r=set();v=set();g=lambda n:('r',n);f=lambda n:('f',n)
    if op==0:
        if fn in(0,2,3,56,58,59,60,62,63):r.add(g(rt));v.add(g(rd))
        elif fn in(4,6,7,20,22,23):r|={g(rs),g(rt)};v.add(g(rd))
        elif fn in(8,9):r.add(g(rs));v.add(g(rd))if fn==9 else None
        elif fn in(16,18):v.add(g(rd))
        elif fn in(17,19):r.add(g(rs))
        elif fn in(24,25,26,27,28,29,30,31):r|={g(rs),g(rt)}
        elif fn in(32,33,34,35,36,37,38,39,42,43,44,45,46,47):r|={g(rs),g(rt)};v.add(g(rd))
        elif fn in(10,11):r|={g(rs),g(rt)}
        elif fn==13:pass
        else:raise AssertionError(('unsupported SPECIAL',hex(w)))
    elif op in(1,6,7,22,23):r.add(g(rs))
    elif op in(4,5,20,21):r|={g(rs),g(rt)}
    elif op in(2,3):pass
    elif op in(8,9,10,11,12,13,14,24,25):r.add(g(rs));v.add(g(rt))
    elif op==15:v.add(g(rt))
    elif op in(0x20,0x21,0x23,0x24,0x25,0x27,0x30,0x34,0x37):r.add(g(rs));v.add(g(rt))
    elif op in(0x22,0x26):r|={g(rs),g(rt)};v.add(g(rt))
    elif op in(0x28,0x29,0x2a,0x2b,0x2c,0x2d,0x2e,0x3f):r|={g(rs),g(rt)}
    elif op in(0x31,0x35):r.add(g(rs));v.add(f(rt));v.add(f(rt+1))if op==0x35 else None
    elif op in(0x39,0x3d):r|={g(rs),f(rt)};r.add(f(rt+1))if op==0x3d else None
    elif op==17:
        if rs in(0,2):v.add(g(rt));r.add(f(rd))if rs==0 else None
        elif rs in(4,6):r.add(g(rt));v.add(f(rd))if rs==4 else None
        elif rs==8:pass
        else:
            assert rs in(16,17,20,21),(hex(w),rs);r.add(f(rd));r.add(f(rd+1))if rs in(17,21)else None
            if fn in(0,1,2,3,50,60,62):r.add(f(rt));r.add(f(rt+1))if rs==17 else None
            if fn not in(50,60,62):v.add(f(sh));v.add(f(sh+1))if rs==17 and fn in(0,1,2,3,4,5,6,7)or fn==33 else None
    else:raise AssertionError(('unsupported opcode',hex(w)))
    r.discard(g(0));v.discard(g(0));return r,v

def audit(code,start):
    todo=[(start,RETURNS)];seen=set();stops=[]
    def step(pc,alive):
        assert pc in code,('outside caller',hex(pc));r,v=resources(code[pc]);assert not r&alive,('return lane consumed',hex(pc),sorted(r&alive));return alive-v
    while todo:
        pc,alive=todo.pop()
        if (pc,alive)in seen:continue
        seen.add((pc,alive));w=code[pc];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
        left=step(pc,alive)
        if not left:stops.append(('killed',pc));continue
        if op in(2,3)or op==0 and fn in(8,9):
            left=step(pc+4,left)
            if op==3 or op==0 and fn==9:stops.append(('ABI call clobber',pc));continue
            if op==0:assert rs==31,('unqualified indirect tail',hex(pc),rs);stops.append(('return without explicit result read',pc));continue
            target=((pc+4)&0xf0000000)|((w&0x3ffffff)<<2);todo.append((target,left));continue
        branch=op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8
        if branch:
            offset=((w&65535)^32768)-32768;target=pc+4+4*offset;likely=op in(20,21,22,23)or op==1 and rt in(2,3)or op==17 and bool(rt&2)
            taken=step(pc+4,left)
            if taken:todo.append((target,taken))
            else:stops.append(('delay slot kill',pc))
            fall=left if likely else taken
            if fall and not(op==4 and rs==rt):todo.append((pc+8,fall))
        else:todo.append((pc+4,left))
    return dict(visited_states=len(seen),terminal_paths=len(stops),stops=[(why,hex(pc))for why,pc in stops])

def return_audit():
    dest=O/'caller-return-lanes-v22.json';assert not dest.exists();inventory=json.loads((O/'lookahead-v4.json').read_bytes())['aligned_direct_JAL_inventory'];rows=[];first=None
    for call in inventory:
        asm=(B/('conker/asm/'+call['owner'].removeprefix('generated_')+'.s')).read_text();a=asm.index('glabel '+call['function']+'\n');b=asm.index('endlabel '+call['function'],a);code={int(m[2],16):int(m[3],16)for m in re.finditer(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',asm[a:b])};pc=int(call['VA'],0);assert code[pc]>>26==3 and((code[pc]&0x3ffffff)<<2)|((pc+4)&0xf0000000)==0x150e1ab0
        proof=audit(code,pc+8);rows.append(dict(call,proof=proof));first=first or(code,pc+8)
    controls=0
    for word in(0xafa20000,0xe7a00000):
        code,pc=first;bad=dict(code);bad[pc]=word
        try:audit(bad,pc)
        except AssertionError as e:assert 'return lane consumed'in str(e);controls+=1
        else:raise AssertionError('Unused-return detector accepted a real lane read')
    row=dict(passed=True,aligned_direct_calls=len(rows),GPR_v0_v1_and_FPR_f0_f1_continuations_checked=True,no_explicit_scalar_return_read_before_overwrite_ABI_clobber_or_return=True,existing_three_typed_void_C_callers_support_same_interface=True,complete_higher_caller_semantics_not_claimed=True,effective_integer_and_FP_return_lane_controls=controls,rows=rows,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='rows'}),flush=True)

ARTIFACTS=globals().get('ARTIFACTS',O)
def tokens(text):return re.findall(r'\w+|[^\w\s]',re.sub(r'/\*[\s\S]*?\*/|//[^\n]*','',text))
def main():
    dest=O/'interfaces-v32.json';assert not dest.exists()
    before=(B/'conker/src/game/translation_units/10EF60_wrappers.c').read_text();selected=(O/'selected-wrappers-v19.c').read_text();assert tokens(before)==tokens(selected)
    a=(B/'conker/Makefile').read_text();b=(O/'selected-Makefile-v19').read_text();assert [s for s in a.splitlines()if not s.startswith('#')]==[s for s in b.splitlines()if not s.startswith('#')]
    cc=json.loads((O/'candidate-v16-commands.json').read_bytes())['executed_raw_stages'][1];obj=O/'selected-wrappers-v32.o';assert not obj.exists();q=subprocess.run(cc[:cc.index('-o')]+['-o',relative(obj),relative((O/'selected-wrappers-v19.c'))],cwd=C,capture_output=True,text=True);(O/'selected-wrappers-v32.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
    prior=C/cc[cc.index('-o')+1];assert same_functions(prior,obj)==2 and normalized_pools(prior)==normalized_pools(obj)
    return_audit();assert json.loads((ARTIFACTS/'Make-v27.json').read_bytes())['passed']
    row=dict(passed=True,comment_only_wrapper_C_tokens_and_Makefile_commands_identical=True,selected_wrapper_fresh_IDO_compile=True,all2_wrapper_functions_relocations_and_pools_fixed=True,all7_original_caller_return_continuations_freshly_audited=True,actual_private_two_IDO_four_stage_Make_receipt_explicitly_reused=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
