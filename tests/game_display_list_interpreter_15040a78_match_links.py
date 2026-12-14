"""Real GNU links, all stale guards, adjacency carries and literal fault cuts."""
from tools.tests.game_display_list_interpreter_15040a78_match_qualify import *
from tools.tests import game_display_list_interpreter_15040a78_match_model as model
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

def state(m):return(m.memory,m.r,m.f,getattr(m,'fcsr',None),m.hi,m.lo,m.calls,m.snapshots,m.trace,m.current_pc,m.delay_of)
def text_object(data,refs,label):
    lines=['.text','.globl '+FN,'.type '+FN+',@function',FN+':']
    for i,(w,)in enumerate(struct.iter_unpack('>I',data)):
        for k,n in refs.get(4*i,[]):lines.append('.reloc ., '+k+', '+n)
        lines.append('.word 0x%08X'%w)
    lines.append('.size '+FN+',.-'+FN);return assemble('\n'.join(lines)+'\n',label)

def main():
    dest=O/'links-v15b.json';assert not dest.exists();fit=tuple(bound_blob(*payload(O/'selected-v12-generic.o',FN),SYMBOLS));truth=model.programs()[1][0];assert fit==truth
    original_table=struct.unpack('>6I',(O/'original-switch-table-v8.bin').read_bytes());links=0;carry=[];rebased_runs=0
    names=sorted({n for ob in(RAW,ORIGINAL,O/'selected-v12-generic.o')for rr in payload(ob,FN)[1].values()for _,n in rr})
    for j,low in enumerate((0,0x7FC0,0x7FF8,0x8000,0xFFC0,0xFFF8)):
        anchors={n:0x80400000+i*0x10000+low for i,n in enumerate(names)}
        anchors['D_800C6860']=0x80410000+low;anchors['D_800C68A0']=anchors['D_800C6860']+64
        anchors['D_800844B0']=0x80510000+low;anchors['jtbl_80098A94_game']=anchors['.rodata']=0x80610000+low
        result=[]
        for label,ob in(('raw',RAW),('original',ORIGINAL),('generic',O/'selected-v12-generic.o'),('generated',O/'selected-v12-generated.o')):
            data,fs,rs=parse_object(ob);mapped={a:[(k,'jtbl_80098A94_game'if n=='.rodata'else n)for k,n in rr]for a,rr in rs.items()};assembly,missing=emit_function(data,fs[FN],mapped,FN,anchors);assert not missing
            output=assemble(assembly,'GNU-v15b-%d-%s'%(j,label));script=output.with_suffix('.ld');elf=output.with_suffix('.elf')
            script.write_text('SECTIONS { . = 0x15040A78; .text : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) } }\n'+'\n'.join('%s = 0x%X;'%(n,v)for n,v in anchors.items()if n!='.rodata'))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(output)],capture_output=True,text=True);output.with_suffix('.link.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            blob=sections(elf)['.text'][1][:592];assert blob==struct.pack('>148I',*bound_blob(*payload(ob,FN),anchors));result.append(blob);links+=1
        assert result[1]==result[2]==result[3]
        # Both legal adjacent labels must remain independent across a signed-low
        # carry. The unfitted C-object end addend is deliberately not installed.
        ws=struct.unpack('>148I',result[0]);original_words=struct.unpack('>148I',payload(RAW,FN)[0]);rr=payload(RAW,FN)[1]
        los=[at//4 for at,v in rr.items()if v==[('R_MIPS_LO16','D_800C6860')]and original_words[at//4]&65535==0]
        lo=min(los);register=ws[lo]>>21&31
        his=[at//4 for at,v in rr.items()if at//4<lo and v==[('R_MIPS_HI16','D_800C6860')]and ws[at//4]>>16&31==register];assert len(his)==1
        actual=(((ws[his[0]]&65535)<<16)+(((ws[lo]&65535)^32768)-32768))&0xFFFFFFFF
        if actual!=anchors['D_800C6860']:
            assert low in(0x7FC0,0x7FF8)
            carry.append(dict(low=hex(low),unfitted_actual_base=hex(actual),required_base=hex(anchors['D_800C6860']),retained_distinct_end_binding_verified=True))
        else:assert low not in(0x7FC0,0x7FF8)
        old=(model.SEGMENTS,model.CALLBACKS,model.JUMP);model.SEGMENTS,model.CALLBACKS,model.JUMP=(anchors['D_800C6860'],anchors['D_800844B0'],anchors['jtbl_80098A94_game'])
        try:
            for c in(model.Case(),model.Case(commands=((model.ROOT,0xDE000000,0x01000000),(model.ROOT+8,0,0),(model.CHILD,0xDF000000,0)),mode=2)):
                for body in result[1:]:model.check((struct.unpack('>148I',body),original_table),c);rebased_runs+=1
        finally:model.SEGMENTS,model.CALLBACKS,model.JUMP=old
    rows=[r for r in csv.DictReader(GUARDS.open())if r['function']==FN];assert len(rows)==96
    raw,refs=payload(RAW,FN);stale=[]
    for row in rows:
        at=int(row['offset'],0);bad=bytearray(raw);bad[at+3]^=1;ob=text_object(bytes(bad),refs,'stale-v15b-%03d'%(at//4))
        for generic in(False,True):
            try:emit(O/'baseline-v4-owner.o',generic,GUARDS,{FN:ob})
            except ValueError:stale.append([at//4,generic])
            else:raise AssertionError(('stale word accepted',at,generic))
    cuts=0
    for c in(model.Case(),model.Case(commands=((model.ROOT,0xDE000000,0x20000),(model.ROOT+8,0,0),(model.CHILD,0xDF000000,0)),mode=1),model.Case(last=model.ROOT-8)):
        full,_=model.check((truth,original_table),c)
        for cut in range(full.all_accesses):
            pair=[]
            for words in(truth,fit):
                m=model.Machine(words,c,original_table);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Fault cut did not fire')
                pair.append(state(m))
            assert pair[0]==pair[1];cuts+=1
    row=dict(passed=True,GNU_rebased_links=links,layouts=6,adjacent_segment_end_plus64_preserved=True,rebased_original_and_two_fitted_guest_runs=rebased_runs,unfitted_addend_carry_witnesses=carry,raw_C_object_not_linked_directly=True,effective_stale_guards=stale,original_fitted_literal_access_cut_pairs=cuts,raw_fault_prefix_identity_claimed=False,whole_image_exclusions=0,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_stale_guards'}),flush=True)
if __name__=='__main__':main()
