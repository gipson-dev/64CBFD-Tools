"""Closed complete source/binding guards; no inserted or omitted target slots."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
import copy,shutil
from tools.tests.game_record_mode_registry_1511f990_proof import certify,original
LABEL='candidate-v55-cached-count-compound-flags'
def normalize(blob,refs):
    row=json.loads((O/(LABEL+'-report.json')).read_bytes());expected=R/row['raw_object'];assert(blob,refs)==payload(expected,FN),'Unexpected raw source/bindings'
    proof=certify(((tuple(bound_blob(*payload(original(),FN),SYMBOLS)),payload(original(),FN)[1]),(tuple(bound_blob(blob,refs,SYMBOLS)),refs)));assert proof['total_partitions']==216
    result,bindings=payload(original(),FN);assert len(result)==len(blob)==648
    return result,copy.deepcopy(bindings)
def main():
    source=(O/(LABEL+'-source.c')).read_text().replace('/* Non-matching placeholders for the text-only asm slice asm/14CE30.s. */','/* Frame-local record-mode registry and propagation. */')
    source=source.replace('        } else if (mode == 1 || mode == 2) {','        } else if (mode == 1 || mode == 2) {\n            /* The read-only lookup leaves the captured count valid here. */').replace('                        D_800DBFC8[other].record[0x73] |= mode;','                        /* A peer write can change the table or count through an alias. */\n                        D_800DBFC8[other].record[0x73] |= mode;')
    path=O/'selected-source-v70.c';assert not path.exists();path.write_text(source)
    obj=compile_actual(path,'selected-v70');row=json.loads((O/(LABEL+'-report.json')).read_bytes());assert all(payload(obj,n)==payload(R/row['raw_object'],n)for n in parse_object(obj)[1]);assert normalized_pools(obj)==normalized_pools(R/row['raw_object'])
    dst=O/'selected-owner-v70.o';assert not dst.exists();shutil.copyfile(obj,dst)
    b,r=payload(obj,FN);z,zr=normalize(b,r);a,c=struct.unpack('>162I',b),struct.unpack('>162I',z);guards=sum(x!=y or r.get(4*i,[])!=zr.get(4*i,[])for i,(x,y)in enumerate(zip(a,c)))
    row=dict(function=FN,raw_words=162,retail_words=162,frame=0,direct_words=162-guards,guards=guards,insertions=0,omissions=0,raw_binding_sites=len(r),original_binding_sites=len(zr),source_comments_change_no_code_or_pools=True,source_sha256=sha(path),raw_owner_sha256=sha(dst),source_installed=False,matching_credit=0)
    (O/'normalization-recipe-v70.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
