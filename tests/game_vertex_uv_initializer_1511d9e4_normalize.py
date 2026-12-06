"""Derive only certified GPR operand fields; retain every other bit and binding."""
from pathlib import Path
import copy,json,shutil,struct,subprocess,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments.game_vertex_uv_initializer_1511d9e4_match import *
from tools.tests.game_vertex_uv_initializer_1511d9e4_proof import prove,skeleton
SELECTED='candidate-v27-pointer-types'
def original():
    obj=O/'original-qualified-v25.o'
    if not obj.exists():
        src=O/'original-qualified-v25.s';assert not src.exists();src.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True);(O/'original-qualified-v25-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    b,r=payload(obj,FN);assert struct.pack('>120I',*bound_blob(b,r,SYMBOLS))==(O/'original-target.bin').read_bytes();return obj
def normalize(blob,refs):
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');expected,bindings=payload(raw,FN)
    assert(blob,refs)==(expected,bindings),'Unexpected source/binding input to certified normalization'
    retail,rrefs=payload(original(),FN);assert refs==rrefs
    a=tuple(bound_blob(retail,rrefs,SYMBOLS));b=tuple(bound_blob(blob,refs,SYMBOLS));demands=json.loads((O/'provider-and-caller-demands-v23.json').read_bytes());prove(a,b,set(demands['complete_UV_helper_GPR_entry_reads']))
    ws,rs=list(struct.unpack('>120I',blob)),struct.unpack('>120I',retail)
    assert sum(x!=y for x,y in zip(ws,rs))==57
    for i,(x,y)in enumerate(zip(ws,rs)):assert skeleton(x)==skeleton(y),('Uncertified non-GPR rewrite',i)
    return retail,copy.deepcopy(refs)
def main():
    proof=json.loads((O/'closed-register-proof-v24.json').read_bytes());assert proof['guards']==57 and len(proof['effective_proof_controls'])==4
    assert json.loads((O/'boundary-controls-v25.json').read_bytes())['passed']
    raw=O/(SELECTED+'-make/src/game/generated_142560.c.o.compact');b,r=payload(raw,FN);z,zr=normalize(b,r);assert(z,zr)==payload(original(),FN)
    for dst,src in(('selected-source-v29.c',O/(SELECTED+'-source.c')),('selected-owner-v29.o',raw)):
        assert not(O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,raw_words=120,retail_words=120,frame=48,direct_words=63,guards=57,insertions=0,omissions=0,raw_relocation_sites=len(r),normalized_relocation_sites=len(zr),all_bindings_fixed=True,only_GPR_operand_fields_changed=True,actual_callee_entry_demands_and_caller_liveness_audited=True,raw_volatile_return_GPR_identity_not_claimed=True,FP_rewrite_or_commutation=False,source_installed=False,matching_credit=0)
    path=O/'normalization-recipe-v29.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
