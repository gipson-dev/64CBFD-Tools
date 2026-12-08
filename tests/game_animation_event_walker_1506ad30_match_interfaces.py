from tools.experiments.game_animation_event_walker_1506ad30_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw
from tools import pad_generated_object as pg
from tools.tests.game_animation_event_walker_1506ad30_match_selection import assemble
def writers(cfg,reg):
    before={n:set()for n in cfg.edges};after={n:set()for n in cfg.edges};before[cfg.start]={('entry',-1)}
    changed=True;passes=0
    while changed:
        changed=False;passes+=1;assert passes<1000
        for n in cfg.edges:
            incoming=set().union(*(after[p]for p in cfg.predecessors[n]))
            if n==cfg.start:incoming.add(('entry',-1))
            k,i,*_=n
            defines=reg in rw(cfg.words[i])[1]if k in('i','d')else k=='c'and reg in {1,2,3,*range(4,16),24,25,31}
            outgoing={(k,i)}if defines else incoming
            if incoming!=before[n]or outgoing!=after[n]:before[n]=incoming;after[n]=outgoing;changed=True
    return before
def main():
    dest=O/'interfaces-v41.json';assert not dest.exists();parents=[]
    for name,entry in(('func_1505B9C4',0x1505B9C4),('func_1507BDB0',0x1507BDB0),('func_15085430',0x15085430)):
        b=(O/'inventory-v1'/(name+'.bin')).read_bytes();words=struct.unpack('>'+str(len(b)//4)+'I',b);cfg=CFG(words,entry);reaching={r:writers(cfg,r)for r in(4,5,6)}
        for i,row in cfg.calls.items():
            if row['target']!=0x1506AD30:continue
            defs=reaching[6][('c',i)];values=[]
            for k,j in defs:
                assert k in('i','d'),(name,i,defs);w=words[j];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
                if op==9 and rs==0 and rt==6:values.append(((w&65535)^32768)-32768)
                elif op==0 and rs==rt==0 and rd==6 and fn in(33,37):values.append(0)
                else:raise AssertionError((name,i,j,hex(w)))
            assert set(values)<={0,1}and values
            parents.append(dict(function=name,call_index=i,VA=hex(entry+4*i),mode_reaching_constants=values,
              reaching_formal_words={str(r):[dict(kind=k,index=j,word=hex(words[j])if j>=0 else None)for k,j in sorted(reaching[r][('c',i)])]for r in(4,5,6)}))
    assert len(parents)==4
    raw=tuple(bound_blob(*payload(O/'candidate-v32-owner.o',FN),SYMBOLS));original=struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    assert raw[:19]==original[:19]and raw[5]==0x30D000FF and raw[16]==0xAFA60058
    # Recompile the placement semantic C caller with the recovered formal.
    companion_source='src/game/generated_B21B0.c';source=O/'companion-source-v41.c';assert not source.exists()
    t=(B/'conker'/companion_source).read_text();old='f32 func_1506AD30(struct127 *, f32, s32);';assert t.count(old)==1
    source.write_text('#include <ultra64.h>\n#include "'+(O/'candidate-v32-structs.h').relative_to(C).as_posix()+'"\n'+t.replace(old,'f32 func_1506AD30(struct127 *, f32, u8);'))
    accepted=(TOOLROOT/'experiments/game_player_position_setup_15005818_match.py').read_text();tree=ast.parse(accepted);ns=dict(globals(),SOURCE=companion_source)
    for name in('commands','compile_actual'):
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name);code=ast.get_source_segment(accepted,node)
        code=code.replace("'pad_c_object.py'in rows[-2][1]","any(v in rows[-2][1]for v in('pad_c_object.py','pad_generated_object.py'))")
        exec(compile(code,'<qualified-ABI-companion-actual-Make>','exec'),ns)
    fresh=ns['compile_actual'](source,'ABI-companion-v41');saved=O/'ABI-companion-v41-owner.o';assert not saved.exists();saved.write_bytes(fresh.read_bytes())
    prior=R/'conker/build/game-next-function-15085430-n297-private/selected-v16-owner.o';n=same_functions(prior,saved);assert normalized_pools(prior)==normalized_pools(saved)
    padded=assemble(pg.emit_padded_assembly(saved,B/'conker/asm/B21B0.s',word_patches_path=B/'conker/retail_word_patches.us.csv',filename='generated_B21B0',rodata_symbol='jtbl_8009D970'),'ABI-companion-padded-v41')
    expected=B/'conker/build/src/game/generated_B21B0.c.o';assert padded.read_bytes()==expected.read_bytes()
    result=dict(passed=True,original_direct_call_sites=parents,all_four_original_mode_words_proven_zero_or_one=True,
      recovered_formal='f32(struct127 *,f32,u8)',initial_s32_provider_declaration_superseded_only_after_caller_census_and_compiler_shape_and_guest_native_proofs=True,
      original_and_candidate_first_19_words_equal_including_full_word_home_and_low_byte_mask=True,
      guest_all_256_mode_bytes_with_high_words_preserved=True,native_typed_caller_converts_to_u8=True,
      placement_semantic_C_caller_prototype_recompiled=True,companion_raw_functions_identical=n,companion_pools_identical=True,companion_padded_byte_identical=True,
      whole_header_dependency_and_full_caller_execution_and_image_adoption_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='original_direct_call_sites'}),flush=True)
if __name__=='__main__':main()
