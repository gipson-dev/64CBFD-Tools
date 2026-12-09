"""Check a closed instruction correspondence before proposing any guard rows."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
from collections import Counter, defaultdict, deque
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import rw
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw


def plan():
    data, refs = payload(O/'candidate-v4-owner.o', FN)
    raw = list(bound_blob(data, refs, SYMBOLS))
    truth = list(struct.unpack('>146I', (O/'original-target.bin').read_bytes()))
    spill = [i for i,w in enumerate(raw) if w == 0xafa6002c]
    reload = [i for i,w in enumerate(raw) if w == 0x8fa6002c]
    assert len(spill) == len(reload) == 1
    lowered, operations = [], []
    for i,w in enumerate(raw):
        op,rs,rt,imm = w>>26,w>>21&31,w>>16&31,w&65535
        if i == spill[0]:
            operations.append(dict(raw_index=i, kind='omit-private-address-spill'))
            continue
        before = w
        if i == reload[0]:
            w = 0x27a600bc
            kind = 'rematerialize-identical-height-address'
        elif rs == 29 and op == 9 and rt == 29:
            assert imm in (0xff18,232)
            w = (w&0xffff0000)|(0xff20 if imm&0x8000 else 224)
            kind = 'private-frame'
        elif rs == 29 and op in (9,35,41,43,49,57,40) and imm >= 48:
            assert imm <= 232
            w -= 8
            kind = 'same-entry-relative-local-object'
        else:
            kind = 'unchanged'
        lowered.append((i,w))
        if w != before:
            operations.append(dict(raw_index=i, kind=kind, before=hex(before), after=hex(w)))
    assert len(lowered)==len(truth)==146
    counts = Counter(w for i,w in lowered)
    missing, extra = Counter(truth)-counts, counts-Counter(truth)
    assert not missing and not extra,dict(missing={hex(k):v for k,v in missing.items()},extra={hex(k):v for k,v in extra.items()})
    pending = defaultdict(deque)
    for i,(raw_index,w) in enumerate(lowered):
        pending[w].append(i)
    positions = {pending[w].popleft(): i for i,w in enumerate(truth)}
    assert len(positions)==146 and not any(pending.values())
    conflicts=[];edges=0
    def resources(w):
        reads,writes=rw(w);fr,fw=fp_rw(w)
        return ({'r'+str(r) for r in reads if r} | {'f'+str(r) for r in fr},
                {'r'+str(r) for r in writes if r} | {'f'+str(r) for r in fw})
    # O32 calls delimit separate straight-line regions; input argument words,
    # saved lifetimes and external observations are qualified separately.
    calls=[i for i,(_,w) in enumerate(lowered) if w>>26==3]
    assert calls==[4,74,139],calls
    boundaries=[(0,4),(6,74),(76,139),(141,146)]
    for start,end in boundaries:
        for i in range(start,end):
            ri,wi=resources(lowered[i][1])
            for j in range(i+1,end):
                rj,wj=resources(lowered[j][1])
                if wi&(rj|wj) or ri&wj:
                    edges+=1
                    if positions[i]>positions[j]:
                        conflicts.append((i,j,positions[i],positions[j],sorted(wi&(rj|wj)|ri&wj)))
    return raw,truth,lowered,positions,operations,conflicts,edges


def shape_main():
    dest=O/'shape-v7.json';assert not dest.exists()
    raw,truth,lowered,positions,operations,conflicts,edges=plan()
    report=dict(passed=not conflicts,raw_words=147,retail_words=146,
                complete_lowered_word_multiset_identical=True,raw_frame=232,retail_frame=224,
                locals_keep_same_entry_relative_addresses=True,operations=operations,
                register_dependencies=edges,conflicts=conflicts,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='operations'}),flush=True)

"""Recover the void two-pointer boundary from its complete original caller."""
from tools.experiments.game_dual_height_effect_151d69b4_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG, SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness


def interfaces_main():
    dest=O/'interfaces-v8.json';assert not dest.exists()
    inv=json.loads((O/'inventory-v3.json').read_bytes())
    assert len(inv['actual_direct_callers'])==1 and not inv['unowned_literal_JALs'] and not inv['exact_word_pointer_literals']
    row=inv['actual_direct_callers'][0]
    blob=(O/'inventory-v3'/(row['function']+'.bin')).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==row['SHA256']
    words=struct.unpack('>276I',blob);cfg=CFG(words,int(row['address'],0));site=row['call_index']
    assert words[site-1]==0x02202025 and words[site+1]==0x02002825
    volatile={1,2,3,*range(4,16),24,25,31};gp={};fp={}
    for call in cfg.calls.values():
        target=call['target'];arity=2 if target==0x151d69b4 else 4
        gp[target]=dict(reads=sorted(SAVED|set(range(4,4+arity))|{29,31}),writes=sorted(volatile))
        fp[target]=(set() if target==0x151d69b4 else set(range(20)),set(range(20)))
    live,passes=cfg.liveness(gp);flive,fpasses=fp_liveness(cfg,fp);post=('i',site+2)
    assert not live[post]&(volatile-{31}) and not flive[post]&set(range(20))
    body=(O/'candidate-v4.c').read_text()
    assert 'void func_151D69B4(EffectPosition151D69B4 *source, HeightActor71820 *actor)' in body
    for signature in ('void func_1504715C(HeightResult71820 *, HeightActor71820 *);',
                      'void func_15153F18(void *, void *, s32, s32, s32);',
                      'void func_15150178(void *, void *, s32, u8, s32);'):
        assert signature in body
    result=dict(passed=True,complete_caller=row['function'],caller_words=276,site=row['call_VA'],
                original_S1_source_and_S0_actor_arguments=True,all_volatile_GP_FP_outputs_dead=True,
                GP_live=sorted(live[post]),FP_live=sorted(flive[post]),GP_passes=passes,FP_passes=fpasses,
                unknown_calls_conservatively_read_all20_volatile_FP=True,
                two_pointer_void_API_recovered_from_original=True,all3_existing_provider_APIs_preserved=True,
                leading_pointer_forces_GP_O32_argument_words=True,no_header_or_caller_edits=True,
                no_known_literal_indirect_registration=True,computed_callers_not_excluded=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

def main():
    shape_main();interfaces_main()

if __name__=="__main__":main()
