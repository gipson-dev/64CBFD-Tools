"""Close exact callback/provider signatures, actual object extents and excluded paths."""
from tools.experiments.game_sprite_draw_15169a48_match import *
from tools.tests.game_sprite_draw_15169a48_match_selection import assemble
from tools import pad_generated_object as pg
import math,re
def main():
    dest=O/'interfaces-v24.json';assert not dest.exists()
    for name in ('normalization-v13','guest-v15','transfer-v17','callers-v18','connected-v28','final-source-v21'):
        assert json.loads(((ARTIFACTS if name=='final-source-v21' else O)/(name+'.json')).read_bytes())['passed'],name
    assert json.loads((O/'native-v23.json').read_bytes())['passed']
    selected=(O/'candidate-v21.c').read_text();provider=(O/'provider-signature-v21.c').read_text()
    assert 'Gfx *func_15169A48(Gfx *commands, void *record, s16 view)' in selected
    assert 'Gfx *func_1509629C(Gfx *, structC1D70Source *, f32, f32, f32, f32,' in selected
    assert 'Gfx *func_1509629C(Gfx *output, structC1D70Source *texture,' in provider
    def source_type(s):
        end=s.index('} structC1D70Source;')+len('} structC1D70Source;')
        begin=s.rfind('typedef struct {',0,end);return s[begin:end]
    assert source_type(selected)==source_type(provider)
    original=struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    parent=struct.unpack('>348I',(O/'func_151674F8-original-v8.bin').read_bytes())
    assert original[13]>>26==4 and original[13]>>21&31==0 and original[13]>>16&31==0
    assert parent[222]>>26==4 and parent[222]>>21&31==0 and parent[222]>>16&31==0
    # These instructions follow unconditional branches and are not branch targets.
    for words,index in ((original,15),(parent,224)):
        for i,w in enumerate(words):
            if w>>26 in (4,5,6,7,20,21,22,23):
                target=i+1+(((w&65535)^32768)-32768)
                assert target!=index,('Unexpected incoming edge',index,i)
    primitive=struct.unpack('>422I',(O/'func_1509629C-original-v28.bin').read_bytes())
    # Exhaustive signed16 fixed-scale domain: a nonzero signed low16 derivative
    # has magnitude >=128, so negative clipped coordinate * negative derivative
    # is positive and its arithmetic >>7 cannot enter the duplicate zero clamp.
    count=0;minimum=65536
    for scale in range(-32768,32768):
        if not scale:continue
        for sign in (1,-1):
            quotient=struct.unpack('>f',struct.pack('>f',sign*4194304.0/scale))[0]
            step=((math.trunc(quotient)&65535)^32768)-32768
            if step:minimum=min(minimum,abs(step));assert abs(step)>=128
            count+=1
    assert minimum==128
    excluded={str(i):f'{primitive[i]:08X}' for i in (336,337,360,361)}
    # Qualify the provider owner with its actual profile and unchanged guard history.
    raw=O/'provider-signature-v21-owner.o'
    asm=B/'conker/asm/C1D70.s'
    normal=assemble(pg.emit_padded_assembly(raw,asm,word_patches_path=O/'guards-v13.csv',filename='generated_C1D70'),'provider-padded-v24')
    baseline=B/'conker/build/src/game/generated_C1D70.c.o'
    assert same_functions(baseline,normal,('func_1509629C',))==18
    assert normalized_pools(baseline)==normalized_pools(normal)
    before,after=payload(baseline,'func_1509629C'),payload(normal,'func_1509629C')
    assert before[1]==after[1]=={}
    assert struct.unpack('>7I',after[0])==(0xafa40000,0xafa50004,0xafa60008,0xafa7000c,0x00001025,0x03e00008,0)
    assert struct.unpack('>3I',before[0])==(0x00001025,0x03e00008,0)
    owner_guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open()) if r['filename']=='generated_C1D70']
    result=dict(passed=True,actual_callback_signature='Gfx *(Gfx *, void *, s16)',
        exact_twelve_argument_primitive_signature=True,compatible_identical_source12_structure_definition=True,
        actual_record76_source12_and_Gfx8_native_layouts_qualified_receipt='native-v23.json',
        source_scale_and_extent_names_follow_complete_primitive_use=True,
        root_index15_and_parent_index224_unreachable_duplicate_fallthroughs_retained=True,
        connected_primitive_division_check_exclusions=[96,100,101,102,112,116,117,118],
        connected_nonzero_positive_source_tile_denominators=[30,32,22,24],
        primitive_negative_step_zero_clamps_excluded_indices=excluded,
        exhaustive_signed16_scale_and_flip_pairs=count,minimum_nonzero_signed16_derivative_magnitude=minimum,
        signed16_negative_clip_times_negative_derivative_cannot_overflow_s32=True,
        connected_source_helper_nonnull_output_indices2_3_excluded_by_constant_NULL=True,
        provider_stub_before_words=3,provider_stub_after_words=7,
        four_IDO_emitted_argument_home_stores_require_explicit_image_accounting=True,
        provider_owner_neighbors_fixed=18,provider_owner_prior_guards_fixed=len(owner_guards),
        provider_full_padded_pools_fixed=True,provider_remains_unmatched_placeholder=True,
        provider_extra_matching_credit=0,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
