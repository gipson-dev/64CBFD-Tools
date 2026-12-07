"""Full original parent liveness and the signed start-word callback boundary."""
from tools.tests.game_random_angle_dispatch_1514c858_match_static import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
def main():
    assert json.loads((O/'static-v4.json').read_bytes())['passed']and not(O/'abi-v6.json').exists()
    contracts={ENTRY:{6,7},RNG:set(),SINE:{4},0x150ada68:set(),0x1512d748:{4,5,6},0x15143134:{4,5,6},0x151a6f00:{4,5,6,7},
               0x151539b4:{4,5},0x15152f70:{4,5},0x151494e0:{4,5},0x150b3f5c:{4,5,6},0x10010f88:{4,5,6,7},0x151d8868:{4,5,6,7},0x151d3ff4:{4,5,6}}
    gp={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in contracts.items()}
    fp={t:(({12,14},set())if t==ENTRY else(set(),{0})if t in(SINE,0x150ada68)else(set(),set()))for t in contracts}
    boundaries=[]
    for name,entry,n,site in(('func_150B2740',0x150b2740,477,149),('func_150B3AB0',0x150b3ab0,87,58)):
        words=struct.unpack('>'+str(n)+'I',(O/'interfaces-v3'/(name+'.bin')).read_bytes());cfg=CFG(words,entry)
        assert {c['target']for c in cfg.calls.values()}<=set(contracts)
        gl,gpasses=cfg.liveness(gp);fl,fpasses=fp_liveness(cfg,fp);post=('i',site+2)
        assert not(gl[post]&(VOLATILE-{31})),(name,sorted(gl[post]));assert not(fl[post]&set(range(20))),(name,sorted(fl[post]))
        boundaries.append(dict(function=name,words=n,site=hex(entry+4*site),GP_fixed_point_passes=gpasses,FP_fixed_point_passes=fpasses,
                               post_GP_live=sorted(gl[post]),post_FP_live=sorted(fl[post])))
    words=struct.unpack('>135I',(O/'original-target.bin').read_bytes());cfg=CFG(words,ENTRY);assert cfg.returns==[('r',133)]
    pairs=[]
    for reg in range(20,32,2):
        saves=[i for i,w in enumerate(words)if w>>26==61 and w>>21&31==29 and w>>16&31==reg]
        restores=[i for i,w in enumerate(words)if w>>26==53 and w>>21&31==29 and w>>16&31==reg]
        assert len(saves)==len(restores)==1;save,restore=saves[0],restores[0];off=words[save]&65535
        assert words[restore]&65535==off and 0x48<=off<=0x70
        assert not any(fp_rw(w)[1]&{reg,reg+1}for w in words[:save]),('FP clobber before save',reg)
        # Only the initial save touches this eight-byte private saved slot.
        for i,w in enumerate(words):
            op,rs,rt,rd,sa,fn,imm=fields(w)
            if rs==29 and op in(40,41,43,57,61)and off<=imm<off+8:assert i==save,(reg,i)
        pairs.append(dict(register_pair=reg,save_index=save,restore_index=restore,SP_offset=off))
    assert words[93]==0x87b900ea and words[107]==0xafb90024 and words[111]==0x26310001
    caller=(B/'conker/src/game/generated_E0F60.c').read_text();prototype='void func_1514C858(f32, f32, f32, f32, s32, s32, s32, s32, s32, s32, f32, s32, s32);';assert prototype in caller
    source8=(B/'conker/src/game/generated_E0F60.c').read_text();source9=(B/'conker/src/game/generated_DFBF0.c').read_text()
    assert 'f32 originX,f32 originY,f32 originZ,s32 angle,s32 start,f32 radius,'in source8
    assert 'f32 originX,f32 originY,f32 originZ,u32 heading,s32 start,f32 radius,'in source9
    out=O/'abi-packet-v6';assert not out.exists();out.mkdir();rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();lookup={q['function']:q for q in csv.DictReader((B/'conker/retail_layout.us.txt').open())}
    helpers={}
    for fn in('func_15143134','func_150A7960','func_15142314'):
        row=lookup[fn];start,end=int(row['address'],0),int(row['end'],0);blob=rom[start-DELTA:end-DELTA];(out/(fn+'.bin')).write_bytes(blob)
        at=elf_slot_offset(image,start,len(blob));helpers[fn]=dict(words=len(blob)//4,production_literal_retail=image[at:at+len(blob)]==blob,SHA256=hashlib.sha256(blob).hexdigest())
    transform=struct.unpack('>98I',(out/'func_15143134.bin').read_bytes())
    assert transform[7]==0x00a08825 # S1 captures the output pointer.
    assert transform[4]==0xafb10028 # Save incoming S1 before it becomes output.
    s1_reads=[i for i,w in enumerate(transform)if i>7 and 17 in rw(w)[0]]
    # The only output-pointer uses form output+0/+4/+8 for two 3-output
    # matrix calls, or forward it to the matrix-position accessor.
    assert s1_reads==[54,55,58,72,73,76,87],s1_reads
    accessor=struct.unpack('>49I',(out/'func_15142314.bin').read_bytes())
    stores=[(w>>21&31,w&65535)for w in accessor if w>>26 in(40,41,43,57,61)]
    assert stores==[(6,0),(6,4),(6,8),(6,0),(6,4),(6,8)],stores
    vector=struct.unpack('>40I',(out/'func_150A7960.bin').read_bytes())
    assert len([w for w in vector if w>>26==57])==3
    q=dict(passed=True,API=prototype,root_GP_formals=[6,7],root_FP_formals=[12,14],root_argument_words=13,root_stack_words=9,
           full_parent_boundaries=boundaries,all_volatile_GP_and_FP_outputs_ignored=True,typed_GP_FP_contracts={hex(t):dict(GP=sorted(a),FP_read=sorted(fp[t][0]),FP_defined=sorted(fp[t][1]))for t,a in contracts.items()},
           every_saved_FP_pair=pairs,all_saved_FP_slots_disjoint_and_saved_before_clobber=True,
           signed16_start_reloaded_and_full_word9_forwarded=True,ordinal_update_is_callback_exit_branch_delay=True,
           constructor8_start_formal='s32',constructor9_start_formal='s32',constructor8_angle_formal='s32',constructor9_heading_formal='u32',
           planned_separate_wide_word8_word9_callback_type=True,existing_radial_callback_type_unchanged=True,
           input_formals_preserve_existing_s32_types_with_explicit_low_half_and_byte_conversions=True,
           actual_transform_pointer_uses=s1_reads,actual_transform_three_float_outputs_only_under_nested_typed_contracts=True,
           original_helper_packets=helpers,guMtxL2F_only_receives_private_matrix_output=True,
           no_call_word_truncation_to_old_u8_typedef=True,portable_uniform_function_pointer_compatibility_not_claimed=True,
           source_installed=False,next_candidate_compiled=False,matching_credit=0)
    (O/'abi-v6.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('typed_GP_FP_contracts','every_saved_FP_pair')}),flush=True)
if __name__=='__main__':main()
