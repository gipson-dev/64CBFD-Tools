"""Prove a closed pair of independent, nontrapping actor-range initializations.

Every other instruction and relocation already equals retail. The two ADDIU
operations read/write different saved GPRs, do not access memory, and do not
change FP condition or exception state. Their post-pair state is identical for
arbitrary initial registers and independent 32-bit symbol placements. No branch,
JAL continuation or function entry can enter the pair at its second word.
Consequently the rewrite preserves all subsequent loop paths and provider
effects without enumerating combinations of 25 actors. Interrupts or observation
between the two pure register operations are outside the ordinary C contract;
the fitted literal binary is separately checked for exact instruction identity.
"""
from tools.experiments.game_sequence_actor_reset_1501ea18_match import *
import io
PAIR=(93,94)
def symbolic_pair(words,refs):
    registers={i:('INITIAL_GPR',i)for i in range(32)};registers[0]=0
    for index in PAIR:
        w=words[index];rs,rt=w>>21&31,w>>16&31
        assert w>>26==9 and rs==rt and rs in(16,17)
        entries=refs.get(index*4,[]);assert len(entries)==1 and entries[0][0]=='R_MIPS_LO16'
        registers[rt]=('ADD32',registers[rs],('SIGNED_LO16',entries[0][1],w&65535))
    return registers
def compare(rb,rr,ob,orr):
    assert len(rb)==len(ob)==544
    raw=struct.unpack('>136I',rb);truth=struct.unpack('>136I',ob)
    different={i for i,(a,b)in enumerate(zip(raw,truth))if a!=b or rr.get(i*4,[])!=orr.get(i*4,[])}
    assert different==set(PAIR),different
    assert all((raw[i],rr.get(i*4,[]))==(truth[j],orr.get(j*4,[]))for i,j in((93,94),(94,93)))
    assert symbolic_pair(raw,rr)==symbolic_pair(truth,orr)
    branches=[];continuations=[]
    for i,w in enumerate(raw):
        op,rs=w>>26,w>>21&31
        if op in(1,4,5,6,7,20,21,22,23)or(op==17 and rs==8):branches.append(i+1+(((w&65535)^32768)-32768))
        if op==3:continuations.append(i+2)
        if op==0 and w&63==8:assert(w>>21&31)==31
        assert not(op==0 and w&63==9),'No indirect local call entries'
    assert 94 not in branches and 94 not in continuations
    assert raw[0]==truth[0]==0x27BDFFD8 and raw[-1]==truth[-1]==0x27BD0028
    return dict(conditional_branch_destinations=sorted(set(branches)),JAL_continuations=continuations)
def main():
    dest=O/'normalization-v13.json';assert not dest.exists()and json.loads((O/'parent-v14.json').read_bytes())['passed']
    source=O/'original-reference-v13.s';source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    original=O/'original-reference-v13.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(original),str(source)],cwd=C,capture_output=True,text=True);(O/'original-reference-v13.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    rb,rr=payload(O/'candidate-v12-owner.o',FN);ob,orr=payload(original,FN);topology=compare(rb,rr,ob,orr)
    assert struct.pack('>136I',*bound_blob(ob,orr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    keys=sorted({n for vs in orr.values()for _,n in vs});rebases=[]
    for low in(0,0x7FFC,0x8000,0xFFFC):
        syms={n:(0x15200000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)}
        raw=list(bound_blob(rb,rr,syms));truth=list(bound_blob(ob,orr,syms));raw[93],raw[94]=raw[94],raw[93];assert raw==truth
        rebases.append(dict(low=hex(low),all136_bound_words_equal_after_pair_swap=True))
    controls=[]
    for label,index,mask_ in(('wrong-start-destination',93,1<<16),('wrong-end-source',94,1<<21),('wrong-ADDIU-addend',93,1),('unrelated-parameter-compare',40,1<<11)):
        bad=bytearray(rb);word=struct.unpack_from('>I',bad,index*4)[0];struct.pack_into('>I',bad,index*4,word^mask_)
        try:compare(bytes(bad),rr,ob,orr)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective structural control',label))
    badrefs={i:list(vs)for i,vs in rr.items()};badrefs[93*4]=[('R_MIPS_LO16','D_800D121C')]
    try:compare(rb,badrefs,ob,orr)
    except AssertionError:controls.append('wrong-start-binding')
    else:raise AssertionError('Wrong binding accepted')
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert not any(r['function']==FN for r in old)and sum(r['filename']==OWNER for r in old)==698
    encode=lambda entries:';'.join(k+':'+n for k,n in entries)or'-';rows=[]
    raw=struct.unpack('>136I',rb);truth=struct.unpack('>136I',ob)
    for i in PAIR:rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{raw[i]:08X}',replacement=f'0x{truth[i]:08X}',expected_relocations=encode(rr.get(i*4,[])),replacement_relocations=encode(orr.get(i*4,[])),note='Normalize proved independent actor range address initialization order',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);added=stream.getvalue().encode();(O/'guard-additions-v13.csv').write_bytes(added);(O/'selected-guards-v13.csv').write_bytes(before+added)
    (O/'derived-v13.bin').write_bytes(ob);(O/'derived-v13-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    row=dict(passed=True,function=FN,raw_words=136,retail_words=136,frame=40,direct_words=134,closed_schedule_pair=list(PAIR),all_other134_words_and_bindings_exact=True,post_pair_all_GPRs_and_other_machine_state_equal_for_arbitrary_inputs=True,no_branch_or_continuation_into_pair_second_word=True,proof_covers_all_later_actor_loop_paths=True,rebased_placements=rebases,effective_structural_controls=controls,guard_rows=2,prior_owner_rows_preserved=698,insertions=0,omissions=0,retirements=0,slot_growth=0,source_SHA256=sha(O/'candidate-v12.c'),raw_SHA256=sha(O/'candidate-v12-owner.o'),scope=__doc__,**topology,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
