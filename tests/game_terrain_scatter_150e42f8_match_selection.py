"""Seven checked words; full split owner equals independent original substitution."""
from tools.experiments.game_terrain_scatter_150e42f8_match import *
from tools.experiments.game_terrain_scatter_150e42f8_match import assemble
from tools import pad_c_object as pc
import io
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def emit(raw,guards):
    return pc.emit_padded_assembly(O/'split-main-v10-owner.o',B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:raw},word_patches_path=guards)
def main():
    dest=O/'normalization-v23.json';assert not dest.exists()
    raw=O/'candidate-root-v20-owner.o';original=O/'original-v8.o'
    a,ar=payload(raw,FN);b,br=payload(original,FN);a=struct.unpack('>135I',a);b=struct.unpack('>135I',b)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');changed=[]
    for i,(x,y) in enumerate(zip(a,b)):
        old=ar.get(4*i,[]);new=br.get(4*i,[])
        if x==y and old==new:continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=spec(old),replacement_relocations=spec(new),
            note='Normalize independent terrain-scatter address setup' if i<29 else 'Normalize closed terrain-scatter height and Z saved-register roles',
            insert_after='',insert_after_relocations='',omit='false'));changed.append(i)
    assert changed==[26,27,28,63,68,104,106],changed
    suffix=O/'guard-suffix-v23.csv';guards=O/'guards-v23.csv';assert not suffix.exists() and not guards.exists()
    suffix.write_bytes(out.getvalue().encode());guards.write_bytes(head+suffix.read_bytes())
    padded=assemble(emit(raw,guards),'normalized-v23')
    assert padded.read_bytes()==(O/'baseline-template-with-original-v11.o').read_bytes()
    assert payload(padded,FN)==payload(original,FN)
    before=B/('conker/build/'+SOURCE+'.o')
    assert same_functions(before,padded,(FN,))==8 and normalized_pools(before)==normalized_pools(padded)
    report=dict(passed=True,raw_and_retail_words=135,raw_and_retail_frame=128,direct_words=128,guard_rows=7,changed_indices=changed,
        prior_owner_guards=50,complete_prior_guard_prefix_unchanged=guards.read_bytes().startswith(head),insertions=0,omissions=0,
        entire_split_owner_equals_independent_original_substitution=True,other_padded_functions_fixed=8,pools_fixed=True,
        source_installed=False,matching_credit=0,semantic_guest_native_callers_images_still_pending=True,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
