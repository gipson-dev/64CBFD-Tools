"""Independent GNU call rebases and effective private-provider controls."""
from tools.tests.game_entity_point_scan_150a64c8_match_objects import *
from tools.tests import game_entity_point_scan_150a64c8_match_protocol as protocol
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from unittest.mock import patch

def main():
    assert not(O/'rebases-v10.json').exists();controls=[];code=protocol.provider_code()
    for label,pc,word in(('private-RA-read',0x150a65c8,0x8fb50020),('incoming-home-read',0x150a65c8,0x8fb50034),('undeclared-T7-input',0x150a6570,0x01e01825)):
        bad=dict(code);bad[pc]=word
        with patch.object(protocol,'provider_code',lambda:bad):
            try:protocol.certify()
            except AssertionError:controls.append(label)
            else:raise AssertionError(('Ineffective provider control',label))
    assert protocol.certify()['passed'];entries=[]
    for label,file in(('original',O/'original-qualified-v6.o'),('raw',O/'selected-owner-v6.o'),('generic',O/'selected-v6-generic.o'),('generated',O/'selected-v6-generated.o')):
        blob,refs=payload(file,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v10-'+label),blob,refs))
    routes=[]
    for index,(entry,target)in enumerate(((0x150a64c8,0x150a6568),(0x160a64c8,0x13007ffc),(0x170a64c8,0x1a008000),(0x180a64c8,0x1b00fffc))):
        symbols={'func_150A6568':target};bound={}
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v10-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('func_150A6568 = '+hex(target)+';\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            command=['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)]
            q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/f'rebase-v10-{index}-{label}.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,symbols));expected=struct.pack('>'+str(len(prediction))+'I',*prediction)
            assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated'];routes.append(dict(entry=hex(entry),helper=hex(target),links=4))
    row=dict(passed=True,actual_GNU_links=16,routes=routes,one_retained_JAL_binding_rebased=True,all_normalized_words_equal_original=True,no_numeric_address_guard=True,effective_provider_controls=controls,source_installed=False,matching_credit=0)
    (O/'rebases-v10.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
