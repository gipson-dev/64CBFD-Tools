"""Independent GNU carries and full literal fault states of the natural body."""
from tools.tests.game_queued_event_router_1502a8a0_match_qualify import *
from tools.tests import game_queued_event_router_1502a8a0_match_model as model
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.tests.game_owner_pool import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def main():
    dest=O/'links-v14.json';assert not dest.exists();objects=(('raw',RAW),('original',ORIGINAL),('generic',O/'selected-v9-generic.o'),('generated',O/'selected-v9-generated.o'))
    names=sorted({n for label,ob in objects for rr in payload(ob,FN)[1].values()for _,n in rr});links=0
    for j,low in enumerate((0,0x7FF8,0x7FFC,0x8000,0xFFF8)):
        anchors={n:((0x15400000 if n.startswith('func_')else 0x80400000)+i*0x10000+low)for i,n in enumerate(names)}
        for n in('D_800C35E8','D_800C35F0','D_800C3958','D_800C3C88'):anchors[n]=0x80400000+low+SYMBOLS[n]-SYMBOLS['D_800C35E8']
        result=[]
        for label,ob in objects:
            text,fs,rs=parse_object(ob);assembly,missing=emit_function(text,fs[FN],rs,FN,anchors);assert not missing
            output=assemble(assembly,'GNU-v14-%d-%s'%(j,label));script=output.with_suffix('.ld');elf=output.with_suffix('.elf')
            script.write_text('SECTIONS { . = 0x1502A8A0; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(output)],capture_output=True,text=True);output.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            data=sections(elf)['.text'][1][:588];assert data==struct.pack('>147I',*bound_blob(*payload(ob,FN),anchors));result.append(data);links+=1
        assert result[0]==result[1]==result[2]==result[3]
    cuts=0;ws=model.programs()
    for c in(model.Case(kind=2,mutation=7),model.Case(kind=3,mutation=7,mode=2),model.Case(kind=0,mode=255),model.Case(kind=2,found=0)):
        full=model.check(ws[1],c)
        for cut in range(full.all_accesses):
            states=[]
            for words in ws:
                m=model.Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Literal access cut did not fire')
                states.append(model.state(m))
            assert states[0]==states[1]==states[2];cuts+=1
    row=dict(passed=True,GNU_links=links,layouts=5,low_halves=['0','7FF8','7FFC','8000','FFF8'],all_raw_original_and_both_fitted_words_equal=True,all_four_global_relative_data_relations_preserved=True,all_JAL_and_HI_LO_bindings_GNU_checked=True,raw_original_fitted_literal_access_cut_sets=cuts,fault_runs=cuts*3,full_private_and_public_fault_state_equal=True,source_C_fault_semantics_not_claimed=True,no_new_guards_or_pools=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
