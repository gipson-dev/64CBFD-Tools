"""Effective mutation controls for the complete coordinate-transition proof."""
from tools.experiments.game_staged_coordinate_transition_1511f4d0_match import *
import copy
from tools.tests.game_staged_coordinate_transition_1511f4d0_proof import certify,Rejected,Memory,core

def main():
    raw=O/'candidate-v9-progress-extraction-order-make/src/game/generated_142560.c.o.compact'
    blob,refs=payload(raw,FN);words=list(struct.unpack('>166I',blob));positive=certify(blob,refs);assert positive['terminal_symbolic_paths']==32
    controls=[]
    def reject(label,changed=None,bindings=None):
        try:certify(struct.pack('>166I',*(words if changed is None else changed)),refs if bindings is None else bindings)
        except (Rejected,AssertionError) as ex:controls.append(dict(name=label,reason=repr(ex.args)[:1400]));return
        raise AssertionError(('Ineffective complete-proof control',label))
    def mutate(label,index,value):
        bad=list(words);bad[index]=value;reject(label,bad)
    assert words[5]==0x30620003;mutate('wrong-two-bit-mode-mask',5,words[5]^2)
    i=next(i for i,w in enumerate(words)if w==0x46083282);w=words[i]
    mutate('commuted-floating-multiply-operands',i,(w&~((31<<16)|(31<<11)))|((w>>11&31)<<16)|((w>>16&31)<<11))
    i=next(i for i,w in enumerate(words)if w>>26==41 and w&65535==0x150);mutate('wrong-third-record-coordinate-field',i,words[i]+4)
    i=next(i for i,w in enumerate(words)if w==0x2408000d);mutate('wrong-division-denominator',i,words[i]+1)
    i=next(i for i,w in enumerate(words)if w>>26==35 and(w>>21&31)==29 and w&65535==0);mutate('uninitialized-private-coordinate-home',i,words[i]+16)
    i=next(i for i,w in enumerate(words)if w>>26==43 and w&65535==0x84);mutate('private-frame-address-escapes',i,(words[i]&~(31<<16))|(29<<16))
    i=next(i for i,w in enumerate(words)if w==0 and i>90);mutate('saved-register-clobber',i,0x00008025)
    moved=copy.deepcopy(refs);i=next(i for i,row in moved.items()if row[0][0]=='R_MIPS_HI16');moved[i]=[('R_MIPS_HI16','D_800BE9C0')];reject('wrong-tick-HI16-binding',bindings=moved)
    # An uncertain intervening write must not be bypassed to forward an older exact store.
    m=Memory(32);a=core.addr('record',0x7c);m.store(a,17,4);m.store(core.addr('global:D_800BE9E4'),29,4)
    assert m.load(a,4)!=17 and len(m.load(a,4)[1])==2
    # Fresh private memory, in contrast, must reject any initial-byte read.
    try:Memory(32).load(core.addr('frame',-4),4)
    except Rejected:controls.append(dict(name='initial-private-byte-read',reason='Rejected without treating old stack contents as zero'))
    else:raise AssertionError('Uninitialized private read accepted')
    row=dict(function=FN,passed=True,effective_controls=controls,all_nine_controls_rejected=len(controls)==9,uncertain_alias_forwarding_regression_passed=True,positive_certificate_sha256=sha(O/'closed-progress-proof-v14.json'),positive_raw_owner_sha256=sha(raw),positive_original_assembly_object_sha256=sha(O/'original-qualified-v12.o'),implementation_sha256=sha(Path(__file__).with_name('game_staged_coordinate_transition_1511f4d0_proof.py')),symbolic_implementation_sha256=sha(Path(__file__).with_name('game_staged_coordinate_transition_1511f4d0_symbolic.py')),source_installed=False,matching_credit=0)
    path=O/'proof-controls-v15.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
