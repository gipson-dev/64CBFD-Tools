"""Closed owner, both padders, real caller ABI and independent binding routes."""
from tools.tests.game_depth_clear_151106a8_match_guest import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
OWNER='generated_13D350'
def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    command=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'objects-v8b.json').exists();selected=O/'flow-v3-nested-owner.o';old=O/'before-v2-owner.o';names=set(parse_object(selected)[1]);assert len(names)==34
    for name in names-{FN}:assert payload(selected,name)==payload(old,name),name
    assert normalized_pools(selected)==normalized_pools(old)
    source=(O/'flow-v3-nested.c').read_text();prior=(B/('conker/'+SOURCE)).read_text()
    replacement=source[source.index('extern s32 D_800BE9C4;'):source.index('\ns32 func_151108C4')].rstrip()
    assert prior.replace('s32 func_151106A8() {\n    return 0;\n}',replacement)==source
    assert 'Gfx *func_151106A8(Gfx *commands)'in replacement
    assert CALLER_WORDS[6]==0x0d4441aa and CALLER_WORDS[7]==0
    api=(B/'conker/src/game_476D0.c').read_text()
    for n in('func_1501A490','func_1501A680','func_1501A6CC'):assert n in api
    body=(O/'original-target.s').read_text().replace('glabel '+FN,'.globl '+FN+'\n.type '+FN+', @function\n'+FN+':').replace('endlabel '+FN,'.size '+FN+', .-'+FN)
    original=assemble('.set noat\n.set noreorder\n.section .text,"ax"\n'+body,'original-v8b');assert payload(selected,FN)==payload(original,FN)
    for kind in('generated','generic'):
        options=dict(filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
        emitted=pg.emit_padded_assembly(selected,B/'conker/asm/13D350.s',**options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**options)
        actual=assemble(emitted,'selected-v8b-'+kind);expected_options=dict(options,function_objects={FN:original})
        predicted=pg.emit_padded_assembly(selected,B/'conker/asm/13D350.s',**expected_options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**expected_options)
        expected=assemble(predicted,'original-substitution-v8b-'+kind);assert actual.read_bytes()==expected.read_bytes()
        for name in names-{FN}:assert payload(actual,name)==payload(B/('conker/build/'+SOURCE+'.o'),name),name
        assert alloc_pools(actual)==alloc_pools(B/('conker/build/'+SOURCE+'.o'))
    for name in names:assert payload(O/'selected-v8b-generic.o',name)==payload(O/'selected-v8b-generated.o',name),name
    for section in('.text','.data'):assert sections(O/'selected-v8b-generic.o')[section]==sections(O/'selected-v8b-generated.o')[section]
    # Generated padding retains 21 original data/label symbols absent from the generic route.
    # Each complete route must still equal its independent original-substitution object.
    entries=[]
    for label,path in(('original',original),('raw',selected),('generic',O/'selected-v8b-generic.o'),('generated',O/'selected-v8b-generated.o')):
        blob,refs=payload(path,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v8b-'+label),blob,refs))
    used={n for _,_,_,refs in entries for rows in refs.values()for _,n in rows};assert used=={'D_800BE620','D_800BE624','D_800BE9C4','D_80082FA4','D_80082FA0','D_800BEAC2','func_1501A490','func_1501A680','func_1501A6CC'}
    for index in range(4):
        entry=ENTRY+0x1000000*index;s={n:SYMBOLS[n]for n in used}
        if index:
            s={n:(0x11000000 if n.startswith('func_')else 0x81000000)+i*0x10000+(0x7ffc,0x8000,0xfffc)[index-1]for i,n in enumerate(sorted(used))}
        bound=[]
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v8b-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s));assert address==entry and text[:540]==struct.pack('>135I',*prediction)and text[540:]==bytes(len(text)-540);bound.append(prediction)
        assert all(w==bound[0]for w in bound)
    a,b=streams();pairs=0
    for c in(Case(view=1),Case(maxview=0),Case(maxview=1,force=0),Case(maxview=2,force=1,caller=1),Case(mutation=4),Case(redirect=1),Case(alias=1)):
        full=Machine(a,c).run()
        for cut in range(full.all_accesses+1):
            machines=[]
            for words in(a,b):
                m=Machine(words,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                machines.append(m)
            x,y=machines;assert(x.memory,x.r,x.f,x.hi,x.lo,x.condition,x.trace,x.calls,x.current_pc,x.dispatched_word)==(y.memory,y.r,y.f,y.hi,y.lo,y.condition,y.trace,y.calls,y.current_pc,y.dispatched_word);pairs+=1
    result=dict(passed=True,body_words=135,frame=32,direct_words=135,target_guards=0,whole_owner_raw_and_padded_neighbors_fixed=33,retained_ASM_providers=['func_15114CC4','func_15114D24'],both_padders_equal_original_substitution=True,allocatable_pools_fixed=True,target_API='Gfx *(Gfx *)',authentic_caller_window_words=12,full_parent_implementation_claimed=False,external_bindings=len(used),actual_GNU_links=16,dispatched_access_cut_pairs=pairs,source_installed=False,matching_credit=0)
    (O/'objects-v8b.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
