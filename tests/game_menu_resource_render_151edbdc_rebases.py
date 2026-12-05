"""Sixteen actual GNU links: thirteen movable symbols, fixed KSEG0 components."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_menu_resource_render_151edbdc_match as p
from tools.tests.game_menu_resource_render_151edbdc_objects import assemble
from tools.tests.game_menu_resource_render_151edbdc_normalize import normalize,FIXED_IDS
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    entries=[];normal=None
    for label,file in(('original','original-qualified.o'),('raw','selected-owner.o'),('generic','selected-generic.o'),('generated','selected-generated.o')):
        blob,refs=p.payload(p.O/file,p.FN);entries.append((label,assemble(assembly(blob,refs,p.FN),'rebase-'+label),blob,refs))
        if label=='raw':normal=normalize(blob,refs)[:2]
    routes=[];globals=('D_8008FE1C','D_8008FE20','D_800BE9C0','D_80089470','D_800E0C38','D_80090110','D_800E0C30','D_80090058','D_80090128');functions=('guMtxIdentF','func_1503F4B0','func_150ADA20','func_1510D0EC')
    for group,base in enumerate((0x80007ffc,0x80008000,0x8000fffc,0x80010000)):
        symbols={name:base+j*0x20000 for j,name in enumerate(globals)};symbols.update({name:0x10010000+j*0x20000+group*0x1000000 for j,name in enumerate(functions)});symbols.update(FIXED_IDS);entry=p.ENTRY+group*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=p.O/('rebase-'+str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',p.FN,str(obj),'-o',str(elf)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(p.bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(p.bound_blob(*normal,symbols));routes.append(dict(base=hex(base),entry=hex(entry),links=4))
    row=dict(actual_GNU_links=16,routes=routes,thirteen_movable_symbols_through_four_carry_seams=True,ordinary_relocations=30,original_relocations=30,fixed_numeric_texture_ID_aliases=FIXED_IDS,fixed_components_not_independent_movable_globals=True,all_normalized_words_equal_original=True,source_installed=False,matching_credit=0);(p.O/'rebases.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
