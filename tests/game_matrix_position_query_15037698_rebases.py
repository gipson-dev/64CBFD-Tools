"""Actual GNU links for the moved HI16, shared LO16 and call binding."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests.game_matrix_position_query_15037698_objects import assemble
from tools.tests.game_matrix_position_query_15037698_programs import normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    entries=[]
    for label,path in [('original',O/'original-target-qualified.o'),('raw',O/'selected-owner.o'),('generic',O/'selected-generic.o'),('generated',O/'selected-generated.o')]:
        blob,refs=p.payload(path,p.FN);obj=assemble(assembly(blob,refs,p.FN),'rebase-'+label);entries.append((label,obj,blob,refs))
    routes=[]
    for group,base in enumerate((0x80007ffc,0x80008000,0x8000fffc,0x80010000)):
        syms=dict(D_800CC4A4=base,func_15038468=0x15038468+group*0x1000000);entry=p.ENTRY+group*0x1000000;bound={};raw_payload=None
        for label,obj,blob,refs in entries:
            script=O/('rebase-'+str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(name+' = '+hex(value)+';'for name,value in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',p.FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=p.bound_blob(blob,refs,syms);expected=struct.pack('>%dI'%len(prediction),*prediction);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
            if label=='raw':raw_payload=(blob,refs)
        normalized,bindings=normalize(*raw_payload);assert bound['original']==bound['generic']==bound['generated']==p.bound_blob(normalized,bindings,syms)
        routes.append(dict(data_base=hex(base),entry=hex(entry),links=4,all122_relocated_words_equal_original_after_projection=True))
    row=dict(actual_GNU_links=16,routes=routes,all_three_bindings_and_moved_HI16_carry_seams_checked=True,source_installed=False,matching_credit=0);(O/'rebases.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
