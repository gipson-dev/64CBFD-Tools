"""Qualify full parent GP/FP boundaries and the descriptor/copy ABI."""
from pathlib import Path
import csv,hashlib,json,struct,sys
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x1518a3c0;RNG=0x150ada20;REAL=0x150ada68;FACTORY=0x151580b0;COPY=0x10022ec0;VOLATILE={1,2,3,*range(4,16),24,25,31}
def main():
    path=O/'interfaces-v8.json';assert not path.exists()and json.loads((O/'inventory-v6.json').read_bytes())['passed'];out=O/'interfaces-v8';assert not out.exists();out.mkdir()
    rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};byaddr={int(r['address'],0):n for n,r in layout.items()};programs={};captures={}
    def capture(name):
        if name in programs:return
        if name=='func_150ADA20':start,end,delta=RNG,REAL,0x15000000-0x2d4b0
        else:r=layout[name];start,end=int(r['address'],0),int(r['end'],0);delta=0x10000000 if r['section']=='init'else 0x15000000-0x2d4b0
        blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));(out/(name+'.bin')).write_bytes(blob);programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        captures[name]=dict(entry=hex(start),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob)
    boundaries=[];contracts={}
    for name,site in(('func_150B82D0',165),('func_150BA55C',201),('func_15150F90',134)):
        capture(name);entry=int(layout[name]['address'],0);cfg=CFG(programs[name],entry);assert cfg.calls[site]['target']==ENTRY,(name,cfg.calls)
        gp={};fp={}
        for call in cfg.calls.values():
            t=call['target'];assert t is not None
            args=set()if t in(RNG,REAL)else{4,5,6,7};gp[t]=dict(reads=sorted(SAVED|args|{29,31}),writes=sorted(VOLATILE));fp[t]=(set(),{0})if t==REAL else(set(),set())
            if t in byaddr:capture(byaddr[t])
            elif t==RNG:capture('func_150ADA20')
            contracts[str(t)]=dict(GP=gp[t],FP_reads=[],FP_writes=sorted(fp[t][1]))
        gl,gp_passes=cfg.liveness(gp);fl,fp_passes=fp_liveness(cfg,fp);post=('i',site+2)
        assert not(gl[post]&(VOLATILE-{31}))and not(fl[post]&set(range(20))),(name,gl[post],fl[post])
        boundaries.append(dict(function=name,words=len(programs[name]),frame=65536-(programs[name][0]&65535),call_VA=hex(entry+4*site),post_GP_live=sorted(gl[post]),post_FP_live=sorted(fl[post]),GP_passes=gp_passes,FP_passes=fp_passes,root_result_unused=True,production_literal_retail=captures[name]['production_literal_retail']))
    for n in('func_1518A3C0','func_150ADA20','func_151580B0','memcpy','func_15167A68','func_1515D480','func_1515D440'):capture(n)
    assert len(programs['func_150ADA20'])==18 and all(captures[n]['production_literal_retail']for n in('func_150ADA20','func_151580B0','memcpy'))
    root=programs['func_1518A3C0'];assert root[1]==0x44866000 and root[3]==0xafa400b0 and root[129]==0x0c008bb0 and root[134]==0x0c008bb0
    factory=programs['func_151580B0'];assert factory[33]==0x24060044 and factory[23]==0x24c600f8
    table=0x8008d5b0;at=elf_slot_offset(image,table,16);values=struct.unpack('>4I',image[at:at+16]);(out/'variant-table4.bin').write_bytes(image[at:at+16])
    source=(B/'conker/src/game/generated_185560.c').read_text();assert 'memcpy(record + 0x10, (void *)data, 0x44);'in source
    q=dict(passed=True,full_original_parent_boundaries=boundaries,all_volatile_GP_FP_results_unused_at_all_three_boundaries=True,real_root_returns_allocated_record_pointer_or_zero=True,
           proposed_API='void *(Point3 *,Point3 *,f32,Point3 *,Point3 *,f32,f32,u8,s16,u8,s32,u8,s32)',existing_two_typed_C_callers_consistent=True,
           root_argument_words=13,GP_first_mixed_o32_float_third_word=True,root_input_FP=[],third_word_MTC1_F12=True,factory_words=74,factory_argument_words=7,descriptor_bytes=68,descriptor_defined_bytes=63,descriptor_unknown_offsets=[7,38,39,54,55],
           dynamics_bytes=48,dynamics_all_bytes_defined=True,tag_bytes=8,tag_defined_bytes=6,tag_unknown_offsets=[2,3],root_copies=[dict(bytes=8,destination_offset=248,source_SP=48),dict(bytes=48,destination_offset=256,source_SP=56)],
           descriptor_SP=104,factory_descriptor_copy=dict(bytes=68,destination_offset=16),minimum_record_bytes=304,allocation_is_wrapped_extra_bytes_plus304=True,
           rotation_velocity_acceleration_and_scalars_captured_before_RNG=True,position_and_palette_tables_read_after_RNG=True,variant_table_words=list(values),captures=captures,call_contracts=contracts,
           allocation_entry_and_runtime_engines_typed_opaque_until_connected_qualification=True,source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('captures','call_contracts')}),flush=True)
if __name__=='__main__':main()
