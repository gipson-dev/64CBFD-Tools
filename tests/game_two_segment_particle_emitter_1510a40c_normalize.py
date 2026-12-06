"""Derive the four guarded words from their actual integer operations and lifetimes."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *
import copy,shutil
SELECTED='candidate-v14-named-state'

def original():
    obj=O/'original-qualified-v16.o'
    if not obj.exists():
        src=O/'original-qualified-v16.s';assert not src.exists();src.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
        q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True);(O/'original-qualified-v16-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    b,r=payload(obj,FN);assert struct.pack('>281I',*bound_blob(b,r,SYMBOLS))==(O/'original-target.bin').read_bytes();return obj

def normalize(blob,refs):
    w=list(struct.unpack('>281I',blob));assert w[0]==0x27bdfeb8 and w[-1]==0x27bd0148
    assert w[53:55]==[0x27a50128,0x24500240]and w[192:194]==[0x30500001,0x0010482b]
    assert w[195]==0x01208025 and refs[194*4]==[('R_MIPS_26','func_150ADA68')]
    assert all(not refs.get(i*4)for i in(53,54,192,193))
    out=list(w);out[53],out[54]=w[54],w[53]
    source,destination,mask=w[192]>>21&31,w[192]>>16&31,w[192]&65535
    boolean_destination=w[193]>>11&31
    out[192]=(source<<21)|(destination<<11)|37
    out[193]=(12<<26)|(destination<<21)|(boolean_destination<<16)|mask
    return struct.pack('>281I',*out),copy.deepcopy(refs)

def main():
    selected=O/(SELECTED+'-make/src/game/generated_1368C0.c.o.compact');b,r=payload(selected,FN);z,nr=normalize(b,r);assert(z,nr)==payload(original(),FN)
    from tools.tests.game_two_segment_particle_emitter_1510a40c_proof import certify
    proof=certify(b,r,z,nr)
    for dst,src in(('selected-source-v16.c',O/(SELECTED+'-source.c')),('selected-owner-v16.o',selected)):
        assert not(O/dst).exists();shutil.copyfile(src,O/dst)
    row=dict(function=FN,raw_words=281,retail_words=281,frame=328,direct_words=277,guards=4,insertions=0,omissions=0,raw_relocation_sites=len(r),normalized_relocation_sites=len(nr),all_bindings_fixed=True,source_installed=False,matching_credit=0)
    (O/'normalization-recipe-v16.json').write_text(json.dumps(row,indent=2)+'\n');(O/'closed-proof-v16.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(row),flush=True);print(json.dumps(proof),flush=True)

if __name__=='__main__':main()
