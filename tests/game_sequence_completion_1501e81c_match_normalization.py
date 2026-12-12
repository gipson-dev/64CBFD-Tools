"""Rebase and challenge the complete dataflow proof before deriving guards.

The ordinary domain uses two valid group indices, a camera object disjoint
from the sequence globals and private frame, and the real distinct global
bindings. Public state may change arbitrarily at provider boundaries. The
four non25->25 saved-scene paths are binary-only; they receive no portable C
or native qualification. Full asynchronous/private-alias/FCSR behavior is
reserved for literal original/fitted binary checks.
"""
from tools.tests.game_sequence_completion_1501e81c_match_proof import *
import io
def main():
    dest=O/'normalization-v11.json';assert not dest.exists()and json.loads((O/'proof-v9.json').read_bytes())['passed']
    raw,truth=streams();rows,rv,tv=compare(raw,truth);assert len(rows)==26 and sum(r[-1]for r in rows.values())==4 and len(rv)==len(tv)==127
    rb,rr=payload(O/'candidate-v8-owner.o',FN);ob,orr=payload(O/'original-reference-v9.o',FN)
    keys=sorted({n for refs in (rr,orr)for vs in refs.values()for _,n in vs});placements=[]
    for low in (0,0x7FFC,0x8000,0xFFFC):
        syms={n:(0x15200000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)}
        a,b=streams(syms);cases,av,bv=compare(a,b,syms);assert len(cases)==26 and len(av)==len(bv)==127;placements.append(dict(low=hex(low),paths=26,ordinary_C_paths=22,binary_only_paths=4))
    controls=[]
    specs=(('wrong-mode-argument',2,1<<21),('reversed-active-gate',11,1<<26),('wrong-zero-mode-opcode',16,1),('wrong-event-byte-home',18,1),('wrong-nonzero-mode-opcode',20,1),('wrong-minus100',29,1),('signed-sequence-limit',31,4<<26),('slot-clear-to-group',44,16<<16),('nonzero-FOV-clear',59,1<<16),('wrong-FOV-scale',68,0x80),('wrong-camera-field',69,4),('reversed-phase-gate',76,1<<26),('wrong-successor-index',82,1),('wrong-saved-scene-home',90,4),('wrong-fifth-argument-home',98,4),('wrong-post-scene-sentinel',101,1),('wrong-fade-duration',112,1),('wrong-fifth-fade-argument',113,1<<16))
    for label,index,bits in specs:
        bad=list(raw);bad[index]^=bits
        try:compare(tuple(bad),truth)
        except (AssertionError,KeyError,TypeError,ValueError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label,index,hex(raw[index])))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())))
    assert not any(r['function']==FN for r in old)and sum(r['filename']==OWNER for r in old)==700
    a,b=struct.unpack('>127I',rb),struct.unpack('>127I',ob);added=[];encode=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
    for i,(x,y)in enumerate(zip(a,b)):
        if x==y and rr.get(4*i,[])==orr.get(4*i,[]):continue
        added.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{x:08X}',replacement=f'0x{y:08X}',expected_relocations=encode(rr.get(4*i,[])),replacement_relocations=encode(orr.get(4*i,[])),note='Normalize proved sequence completion register roles and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(added);append=stream.getvalue().encode();(O/'guard-additions-v11.csv').write_bytes(append);(O/'selected-guards-v11.csv').write_bytes(before+append)
    (O/'derived-v11.bin').write_bytes(ob);(O/'derived-v11-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    row=dict(passed=True,function=FN,raw_words=127,retail_words=127,raw_frame=72,retail_frame=72,direct_words_at_original_bindings=sum(x==y for x,y in zip(raw,truth)),guard_rows=len(added),prior_owner_rows_preserved=700,paths=26,ordinary_C_paths=22,binary_only_saved_scene_paths=4,all127_words_reachable_in_both=True,rebased_placements=placements,effective_instruction_controls=controls,insertions=0,omissions=0,retirements=0,slot_growth=0,scope=__doc__,source_SHA256=sha(O/'candidate-v8.c'),raw_SHA256=sha(O/'candidate-v8-owner.o'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
