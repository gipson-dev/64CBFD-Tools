"""Require rejection of independent instruction corruptions and memory-model mistakes."""
from tools.tests.game_visibility_bitplane_150a6760_match_proof import *

def main():
    ps=programs();controls={}
    for label,stream,old,new in(
        ('wrong-original-counter-decrement',0,0x25adffff,0x25adfffe),
        ('wrong-raw-plane-mask',1,0x3083001f,0x3083000f),
        ('wrong-raw-zero-test',1,0x2d480001,0x2d480002),
        ('wrong-raw-tree-child-offset',1,0x85a90002,0x85a90004),
        ('wrong-raw-flag-address',1,0xa4ce0000,0xa4ce0002),
        ('wrong-raw-primary-link',1,0x84c4000c,0x84c40004),
        ('wrong-raw-bit-wrap',1,0x30f80007,0x30f80003),
        ('unsigned-raw-primary-link',1,0x84c4000c,0x94c4000c)):
        words=list(ps[stream][0]);require(words.count(old)==1,('Corruption site not unique',label))
        words[words.index(old)]=new;changed=list(ps);changed[stream]=(tuple(words),ps[stream][1])
        try:certify(changed)
        except Rejected as error:controls[label]=repr(error.args)[:1300]
        else:raise AssertionError(('Ineffective correspondence control',label))
    mem=Memory();out=core.sym('possibly-aliased-output');other=core.sym('independent-or-aliased-address');value=core.sym('flags')
    before=mem.load(add(out,12),2);mem.store(out,value,2)
    require(mem.load(add(out,12),2)==before,'Same-object disjoint load should commute')
    require(mem.load(out,2)==b('and',value,65535),'Exact public alias must forward stored bytes')
    arbitrary=mem.load(other,2)
    require(arbitrary[0]=='READ'and arbitrary[1]==tuple(mem.public_writes),'Arbitrary public alias lost its write version')
    require(resolve_hi(add(('HI','D_800DBE30'),scale(P,2)),'D_800DBE30')==add(('global','D_800DBE30'),P,P),'Indexed HI/LO address disagrees')
    row=dict(passed=True,effective_correspondence_controls=controls,partial_public_alias_versions_retained=True,exact_public_alias_forwarded=True,disjoint_same_object_offsets_commute=True,indexed_HI_LO_address_checked=True,source_installed=False,matching_credit=0)
    (O/'proof-controls-v7.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(dict(passed=True,effective_correspondence_controls=len(controls),public_memory_model_controls=3,indexed_address_control=True)),flush=True)
if __name__=='__main__':main()
