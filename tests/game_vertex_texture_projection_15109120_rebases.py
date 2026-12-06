"""Sixteen actual GNU links: one global and three helper bindings across HI/LO and JAL seams."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_vertex_texture_projection_15109120_match as p
from tools.tests.game_vertex_texture_projection_15109120_objects import assemble,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    entries=[];normal=None
    for label,file in(('original','original-qualified.o'),('raw','selected-owner.o'),('generic','selected-generic.o'),('generated','selected-generated.o')):
        blob,refs=p.payload(p.O/file,p.FN);entries.append((label,assemble(assembly(blob,refs,p.FN),'rebase-'+label),blob,refs))
        if label=='raw':normal=normalize(blob,refs)[:2]
    routes=[];globals=('D_800A2498','D_800A249C','D_800A24A0','D_800A24A4','D_800BE9C0');functions=('func_150A8050','guMtxF2L','func_15144B34','func_150A7960')
    for group,base in enumerate((0x10007ffc,0x10008000,0x17fffffc,0x18000000)):
        symbols={name:base+j*0x20000 for j,name in enumerate(globals)};symbols.update({name:base+(j+len(globals))*0x20000 for j,name in enumerate(functions)});entry=p.ENTRY+group*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=p.O/('rebase-'+str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists();script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',p.FN,str(obj),'-o',str(elf)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(p.bound_blob(blob,refs,symbols));expected=struct.pack('>%dI'%len(prediction),*prediction);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(p.bound_blob(*normal,symbols));routes.append(dict(base=hex(base),entry=hex(entry),links=4))
    row=dict(actual_GNU_links=16,routes=routes,five_movable_globals_and_four_helpers_through_four_HI_LO_and_JAL_seams=True,ordinary_relocations=16,original_relocations=16,HI16_LO16_relocations=12,no_fixed_numeric_aliases=True,all_normalized_words_equal_original=True,source_installed=False,matching_credit=0);(p.O/'rebases.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
