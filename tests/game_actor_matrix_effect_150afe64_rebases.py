"""Independent GNU links across carry seams for every data/helper binding."""
import json,struct
from tools.experiments import game_actor_matrix_effect_150afe64_match as p
SYMBOLS=dict(D_800D154C=0x800d154c,func_150A7960=0x150a7960,func_150E1AB0=0x150e1ab0,func_150E2DB4=0x150e2db4)
def normalize(words):
    assert len(words)==118
    return words
from tools.tests.game_actor_matrix_effect_150afe64_objects import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections

def main():
    entries=[]
    for label,path in(('original',p.O/'original-target-qualified.o'),('raw',p.O/'selected-owner.o'),('generic',p.O/'selected-generic.o'),('generated',p.O/'selected-generated.o')):
        blob,refs=p.payload(path,p.FN);obj=assemble(assembly(blob,refs,p.FN),'rebase-'+label);entries.append((label,obj,blob,refs))
    routes=[];data_names=('D_800D154C',)
    for group,base in enumerate((0x80007ffc,0x80008000,0x8000fffc,0x80010000)):
        symbols={n:base+4*i for i,n in enumerate(data_names)};symbols.update({n:v+group*0x1000000 for n,v in SYMBOLS.items()if n not in data_names});entry=p.ENTRY+group*0x1000000;bound={}
        for label,obj,blob,refs in entries:
            script=p.O/('rebase-'+str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in symbols.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=p.subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',p.FN,str(obj),'-o',str(elf)],cwd=p.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];pred=p.bound_blob(blob,refs,symbols);expected=struct.pack('>'+str(len(pred))+'I',*pred);assert address==entry and text[:len(blob)]==expected and text[len(blob):]==bytes(len(text)-len(blob));bound[label]=pred
        assert bound['original']==bound['generic']==bound['generated']==normalize(bound['raw']);routes.append(dict(data_base=hex(base),entry=hex(entry),links=4,all_bound_words_equal=True))
    report=dict(actual_GNU_links=16,routes=routes,raw_C_words_and_bindings_match_bound_retail=True,source_installed=False,matching_credit=0);(p.O/'rebases.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
