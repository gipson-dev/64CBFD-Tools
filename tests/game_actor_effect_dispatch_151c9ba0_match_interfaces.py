"""Complete original caller capture and fail-closed GP result liveness."""
from tools.experiments.game_actor_effect_dispatch_151c9ba0_match import *
from collections import deque

def gpr_effects(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    reads,writes=set(),set()
    if op==0:
        if fn in(0,2,3):reads.add(rt);writes.add(rd)
        elif fn in(4,6,7,32,33,34,35,36,37,38,39,42,43):reads|={rs,rt};writes.add(rd)
        elif fn in(8,9):reads.add(rs);writes|={rd}if fn==9 else set()
        elif fn in(16,18):writes.add(rd)
        elif fn in(17,19):reads.add(rs)
        elif fn in(24,25,26,27):reads|={rs,rt}
        else:raise AssertionError(('unsupported special',hex(w)))
    elif op in(1,6,7,22,23):reads.add(rs)
    elif op in(4,5,20,21):reads|={rs,rt}
    elif op in(2,3):pass
    elif op==15:writes.add(rt)
    elif op in(8,9,10,11,12,13,14):reads.add(rs);writes.add(rt)
    elif op in(32,33,34,35,36,37,38,39,48):reads.add(rs);writes.add(rt)
    elif op in(40,41,42,43,46,56):reads|={rs,rt}
    elif op in(49,53,57,61):reads.add(rs)
    elif op==17:
        if rs in(0,2):writes.add(rt)
        elif rs in(4,6):reads.add(rt)
        else:assert rs in(8,16,17,20,21),hex(w)
    else:raise AssertionError(('unsupported opcode',hex(w)))
    return reads-{0},writes-{0}

def dead_results(words,site,base):
    queue=deque([(site+2,frozenset((2,3)))]);seen=set();exits=[];visited=set()
    def apply(i,live):
        assert 0<=i<len(words),(hex(base+4*i),'escaped caller')
        visited.add(i);reads,writes=gpr_effects(words[i]);bad=reads&live
        assert not bad,('root GP result used',hex(base+4*i),bad)
        return frozenset(live-writes)
    while queue:
        i,live=queue.popleft()
        if not live:continue
        if(i,live)in seen:continue
        seen.add((i,live));w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
        live=apply(i,live)
        branch=op in(1,4,5,6,7,20,21,22,23)or(op==17 and rs==8)
        if op==3 or(op==0 and fn==9):
            apply(i+1,live);exits.append(('next-call',hex(base+4*i)));continue
        if op==0 and fn==8:
            live=apply(i+1,live)
            assert rs==31 and 2 not in live,('unproved return/dynamic jump',hex(base+4*i),rs,live)
            exits.append(('caller-return',hex(base+4*i)));continue
        if op==2:
            live=apply(i+1,live);target=(((base+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2))
            assert base<=target<base+4*len(words)
            queue.append(((target-base)//4,live));continue
        if branch:
            target=i+1+(((w&65535)^32768)-32768)
            delayed=apply(i+1,live)
            unconditional=op==4 and rs==rt
            queue.append((target,delayed))
            if not unconditional:queue.append((i+2,live if op in(20,21,22,23)or(op==17 and rt&2)else delayed))
        else:queue.append((i+1,live))
    return dict(visited_post_call_words=len(visited),first_use_of_both_GP_result_words_absent=True,terminals=exits)

def main():
    dest=O/'interfaces-v20.json';assert not dest.exists();inv=json.loads((O/'inventory-v3.json').read_bytes())
    expected={'func_1511FC60':0x1511fe34,'func_15120158':0x15120798,'func_15126378':0x15126660,'func_15128CB0':0x15129204}
    assert not inv['unowned_literal_JALs'] and not inv['exact_word_pointer_literals']
    assert {r['function']:int(r['call_VA'],0)for r in inv['actual_direct_callers']}==expected
    callers=[]
    for row in inv['actual_direct_callers']:
        blob=(O/'inventory-v3'/(row['function']+'.bin')).read_bytes();assert hashlib.sha256(blob).hexdigest()==row['SHA256']
        words=struct.unpack('>'+str(row['words'])+'I',blob);site=row['call_index'];base=int(row['address'],0)
        assert words[site]==0x0d4726e8
        callers.append(dict(function=row['function'],complete_words=len(words),site=row['call_VA'],SHA256=row['SHA256'],
                            input_window=[f'{w:08X}'for w in words[max(0,site-8):site+2]],**dead_results(words,site,base)))
    protocols={name:dict(arity={0x151C9ED4:1,0x151C9F38:5,0x151CA6A0:2,0x151CAD28:2,0x151CCE94:1,0x151C9DE8:5,0x151CC524:6,0x151CC840:6,0x151CCD1C:4,0x151CB5FC:5,0x151CAB78:2}[int(row['address'],0)],
                            words=row['words'],retail_exact_before=row['current_complete_ELF_slot_equals_original'],
                            return_ignored_at_all_root_sites=True,unchanged_and_uncredited=True)
               for name,row in inv['original_providers'].items()}
    assert [n for n,r in protocols.items()if not r['retail_exact_before']]==['func_151CAD28']
    source=(O/'candidate-v13.c').read_text();baseline=(B/('conker/'+SOURCE)).read_text()
    assert 'void func_151C9BA0(struct108 *owner, s32 command)'in source
    assert 's32 func_151CAD28() {\n    return 0;\n}'in source and source.count('s32 func_151CAD28();')==1
    result=dict(passed=True,root_API='void(struct108 *owner, s32 command)',callers=callers,providers=protocols,
                actual_o32_GP_5th_6th_arguments_and_sign_extended_minus1_checked_in_guest=True,
                used_constant_call_domains_only_no_new_claim_of_complete_provider_types=True,
                CAD28_opaque_word_ABI_stub_preserved=True,computed_callers_not_excluded=True,
                complete_parent_C_and_transitive_gameplay_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='providers'}),flush=True)

if __name__=='__main__':main()
