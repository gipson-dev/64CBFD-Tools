from pathlib import Path
"""Effective data, FP-order, stack-lifetime, binding and callee-demand controls."""
import copy,hashlib,json,struct
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests.game_vertex_uv_oscillator_1511d7bc_proof import certify,Rejected
def main():
    raw=p.O/'candidate-v15-cache-and-path-counter-make/src/game/generated_142560.c.o.compact';blob,refs=p.payload(raw,p.FN);words=list(struct.unpack('>138I',blob));positive=json.loads((p.O/'closed-scheduling-proof-v43.json').read_bytes());assert positive['guards']==60
    controls=[]
    def reject(label,changed=None,bindings=None,**kw):
        try:certify(struct.pack('>138I',*(words if changed is None else changed)),refs if bindings is None else bindings,**kw)
        except Rejected as ex:controls.append(dict(name=label,reason=repr(ex.args)));return
        raise AssertionError(('Ineffective proof control',label))
    bad=list(words);assert bad[52]&63==3;bad[52]^=1<<6;reject('wrong-packed-rate-shift',bad)
    bad=list(words);assert bad[67]==0xafa50040;bad[67]+=4;reject('counter-zero-spill-to-wrong-home',bad)
    bad=list(words);assert bad[78]>>26==35;bad[78]+=4;reject('speculated-amplitude-load-from-coordinate-home',bad)
    bad=list(words);w=bad[95];assert w>>26==17 and w&63==2;bad[95]=(w&~((31<<16)|(31<<11)))|((w>>11&31)<<16)|((w>>16&31)<<11);reject('commuted-floating-multiply-operands',bad)
    bad=list(words);store=next(i for i in range(104,129)if bad[i]>>26==41);bad[store]=(bad[store]&~(31<<21))|(29<<21);reject('loop-vertex-store-uses-stack',bad)
    moved=copy.deepcopy(refs);assert moved[91*4]==[('R_MIPS_HI16','D_800BE9C0')];moved[91*4]=[('R_MIPS_HI16','D_800BE9E4')];reject('wrong-page-HI16-binding',bindings=moved)
    reject('material-helper-adds-incoming-T2-demand',extra_material_reads=(10,))
    code={}
    for entry,name in((p.SYMBOLS['func_15048A40'],'sine-lookup-func_15048A40'),(p.SYMBOLS['func_150489B0'],'cosine-lookup-func_150489B0')):
        data=(p.O/('original-'+name+'.bin')).read_bytes();code.update({entry+4*i:w for i,w in enumerate(struct.unpack('>'+str(len(data)//4)+'I',data))})
    cos=p.SYMBOLS['func_150489B0'];site=next(pc for pc,w in code.items()if cos<=pc<cos+144 and w==0);mutant=dict(code);mutant[site]=0xa3a40040;reject('actual-lookup-writes-private-counter-home',code=mutant)
    row=dict(function=p.FN,passed=True,effective_controls=controls,all_eight_controls_rejected=len(controls)==8,positive_certificate_sha256=p.sha(p.O/'closed-scheduling-proof-v43.json'),positive_raw_owner_sha256=p.sha(raw),positive_original_assembly_object_sha256=p.sha(p.O/'original-qualified-v28.o'),implementation_sha256=p.sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_proof.py')),symbolic_implementation_sha256=p.sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_symbolic.py')),relation_implementation_sha256=p.sha(Path(__file__).with_name('game_vertex_uv_oscillator_1511d7bc_relation.py')),source_installed=False,matching_credit=0)
    path=p.O/'proof-controls-v44.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
