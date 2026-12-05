"""Actual GNU links across independent HI/LO seams and aliased resource fields."""
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests.game_linked_emitter_150faaec_objects import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
    recipe=json.loads((p.O/'normalization-recipe.json').read_bytes());normal=struct.pack('>126I',*recipe['normalized_words_unbound']);normal_refs={int(k):[tuple(r)for r in v]for k,v in recipe['normalized_relocations'].items()}
    entries=[]
    for label,path in [('original',p.O/'original-qualified.o'),('raw',p.O/'selected-owner.o'),('generic',p.O/'selected-generic.o'),('generated',p.O/'selected-generated.o')]:
        blob,refs=p.payload(path,p.FN);obj=assemble(assembly(blob,refs,p.FN),'rebase-'+label);entries.append((label,obj,blob,refs))
    routes=[]
    for group,base in enumerate((0x80007ffc,0x80008000,0x8000fffc,0x80010000)):
        syms={n:(base+(j+1)*0x20000)&0xffffffff for j,n in enumerate(('D_800A1DB8','D_800A1DBC','D_800BE9A4'))};syms.update(D_80088B2C=base,D_80088B30=base+4,D_80088B34=base+8)
        for j,n in enumerate(('func_150ADA20','func_150ADA68','func_1514470C','func_150F4570')):syms[n]=0x15000000+(group+1)*0x1000000+j*0x100
        entry=0x150faaec+(group+1)*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=p.O/('rebase-'+str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(name+' = '+hex(value)+';'for name,value in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',p.FN,str(obj),'-o',str(elf)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(p.bound_blob(blob,refs,syms));expected=struct.pack('>%dI'%len(prediction),*prediction);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=prediction
        assert bound['original']==bound['generic']==bound['generated']==tuple(p.bound_blob(normal,normal_refs,syms))
        routes.append(dict(resource_base=hex(base),entry=hex(entry),links=4,all_126_normalized_relocated_words_equal_original=True))
    row=dict(actual_GNU_links=16,routes=routes,all_ten_symbols_checked=True,three_resource_fields_rebased_together_at_offsets_0_4_8=True,all_four_HI_LO_carry_seams_checked=True,source_installed=False,matching_credit=0);(p.O/'rebases.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
