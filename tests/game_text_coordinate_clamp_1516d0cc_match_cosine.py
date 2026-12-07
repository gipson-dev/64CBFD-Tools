"""Qualify the actual scalar cosine ABI and pin all of its literal inputs."""
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import *
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_interfaces import CFG,COS
from tools.tests.game_text_coordinate_clamp_1516d0cc_match_abi import fp_liveness,SAVED,VOLATILE
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    p=O/'cosine-v9.json';assert not p.exists();blob=(O/'interfaces-v2/cosf.bin').read_bytes();words=struct.unpack('>88I',blob);cfg=CFG(words,COS);assert not cfg.calls
    incoming=cfg.incoming_summary({});gp=set(incoming['reads'])-set(SAVED)-{31};assert not gp,gp
    flive,passes=fp_liveness(cfg,{});assert flive[cfg.start]&set(range(20))=={12},flive[cfg.start]
    assert not any(w>>26==17 and w>>21&31 in(2,6)for w in words),'Actual cosine unexpectedly uses CFC1/CTC1'
    source='conker/src/libultra/gu/cosf.c';assert(B/source).read_bytes()==(R/source).read_bytes()
    header='conker/include/libc/math.h';assert 'float cosf(float);'in(B/header).read_text()
    image=(B/'conker/build/conker.us.elf').read_bytes();directory=O/'cosine-v9';assert not directory.exists();directory.mkdir();rows={}
    for name,size in(('D_80085EA0',4),('D_80085EA4',4),('D_80085EA8',4),('D_80085EAC',4),('D_80098D70',20),('D_8002C920',4)):
        address=SYMBOLS[name];at=elf_slot_offset(image,address,size);data=image[at:at+size];assert len(data)==size
        (directory/(name+'.bin')).write_bytes(data);rows[name]=dict(address=hex(address),bytes=size,words=list(struct.unpack('>'+str(size//4)+'I',data)),sha256=hashlib.sha256(data).hexdigest())
    result=dict(passed=True,actual_provider_words=88,provider_SHA256=sha(O/'interfaces-v2/cosf.bin'),actual_provider_production_byte_exact=True,API='f32 cosf(f32 angle)',incoming_semantic_GPRs=sorted(gp),incoming_semantic_FPRs=[12],return_FPR=0,callee_has_no_nested_calls=True,no_CFC1_or_CTC1_in_original=True,FPR_fixed_point_passes=passes,provider_source=source,provider_source_SHA256=sha(B/source),scalar_header_SHA256=sha(B/header),pools=rows,native_provider_adapter_required='Replace only the existing incompatible s32 pointer bit-read with a defined union representation; do not claim an unchanged strict-aliasing cosine C body.',source_installed=False,matching_credit=0)
    p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
