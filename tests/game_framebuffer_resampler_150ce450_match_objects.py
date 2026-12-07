"""ABI, whole-owner padding, independent relocations and dispatched cuts."""
from tools.tests.game_framebuffer_resampler_150ce450_match_guest import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
OWNER='generated_FB600'
def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    command=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    assert not(O/'objects-v8.json').exists()
    selected=O/'operand-v5-byte-addresses-owner.o';old=O/'before-v2-owner.o';names=set(parse_object(selected)[1]);assert len(names)==5
    for name in names-{FN}:assert payload(selected,name)==payload(old,name),name
    assert normalized_pools(selected)==normalized_pools(old)
    source=(O/'operand-v5-byte-addresses.c').read_text();prior=(B/('conker/'+SOURCE)).read_text();assert source.count('void func_150CE450(struct FrameEffectNode1515FDA0 *record, void *framebuffer)')==1
    replacement=source[source.index('typedef struct {\n    u8 retained00[0x10];'):source.index('\n/* Retarget an embedded owner reference')].rstrip()
    assert prior.replace('s32 func_150CE450() {\n    return 0;\n}',replacement)==source
    image=(B/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(image,TABLE,12);assert struct.unpack_from('>3I',image,p)[0]==ENTRY and ROM[0x22fb98:0x22fb9c]==struct.pack('>I',ENTRY)
    assert source.count('s16 sourceX[640];')==1 and source.count('s16 sourceY[480];')==1
    caller_source=(B/'conker/src/game/generated_18D250.c').read_text();assert 'extern void (*D_8008B0D8[])(FrameEffectNode1515FDA0 *, void *);'in caller_source
    assert CALLER_WORDS[84]==0x0320f809 and CALLER_WORDS[85]==0,[(i,hex(w))for i,w in enumerate(CALLER_WORDS)if w&63==9 and w>>26==0]
    body=(O/'original-target.s').read_text().replace('glabel '+FN,'.globl '+FN+'\n.type '+FN+', @function\n'+FN+':').replace('endlabel '+FN,'.size '+FN+', .-'+FN)
    original=assemble('.set noat\n.set noreorder\n.section .text,"ax"\n'+body,'original-v8');assert payload(selected,FN)==payload(original,FN)
    for kind in('generated','generic'):
        options=dict(filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
        emitted=pg.emit_padded_assembly(selected,B/'conker/asm/FB600.s',**options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**options)
        actual=assemble(emitted,'selected-v8-'+kind)
        expected_options=dict(options,function_objects={FN:original})
        predicted=pg.emit_padded_assembly(selected,B/'conker/asm/FB600.s',**expected_options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**expected_options)
        expected=assemble(predicted,'original-substitution-v8-'+kind);assert actual.read_bytes()==expected.read_bytes()
        for name in names-{FN}:assert payload(actual,name)==payload(B/('conker/build/'+SOURCE+'.o'),name),name
        assert alloc_pools(actual)==alloc_pools(B/('conker/build/'+SOURCE+'.o'))
    assert(O/'selected-v8-generic.o').read_bytes()==(O/'selected-v8-generated.o').read_bytes()
    entries=[]
    for label,path in(('original',original),('raw',selected),('generic',O/'selected-v8-generic.o'),('generated',O/'selected-v8-generated.o')):
        blob,refs=payload(path,FN);entries.append((label,assemble(assembly(blob,refs,FN),'rebase-v8-'+label),blob,refs))
    used={n for _,_,_,refs in entries for rows in refs.values()for _,n in rows};assert used=={'D_800BE620','memcpy'}
    for index in range(4):
        entry=ENTRY+0x1000000*index;s={n:SYMBOLS[n]for n in used}
        if index:s={'D_800BE620':0x81000000+index*0x10000+(0x7ffc,0x8000,0xfffc)[index-1],'memcpy':0x11000000+index*0x10000+0x8004}
        bound=[]
        for label,obj,blob,refs in entries:
            script=O/f'rebase-v8-{index}-{label}.ld';elf=script.with_suffix('.elf');assert not script.exists()and not elf.exists()
            script.write_text(''.join(n+' = '+hex(v)+';\n'for n,v in sorted(s.items()))+'SECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
            q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            address,text=sections(elf)['.text'];prediction=tuple(bound_blob(blob,refs,s));assert address==entry and text[:580]==struct.pack('>145I',*prediction)and text[580:]==bytes(len(text)-580);bound.append(prediction)
        assert all(w==bound[0]for w in bound)
    a,b=streams();pairs=0
    for c in(Case(enabled=0),Case(x0=0,x1=1,y0=0,y1=1,step=0),Case(x0=1,x1=1,y0=1,y1=1),Case(x0=0,x1=1,y0=0,y1=1,step=0,mutation=1),Case(alias=1,x0=0,x1=1,y0=0,y1=1,step=0)):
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
    result=dict(passed=True,body_words=145,frame=48,direct_words=145,target_guards=0,whole_owner_raw_and_padded_neighbors_fixed=4,both_padders_equal_original_substitution=True,allocatable_pools_fixed=True,callback_API='void(struct FrameEffectNode1515FDA0 *,void *)',original_caller_words=len(CALLER_WORDS),actual_GNU_links=16,dispatched_access_cut_pairs=pairs,source_installed=False,matching_credit=0)
    (O/'objects-v8.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
