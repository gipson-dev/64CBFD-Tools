"""Qualify the actual single-slot lifetime callback and complete parent ABI."""
from pathlib import Path
from collections import deque
import csv,hashlib,json,struct,sys
from tools.experiments.game_actor_pulse_callback_151332dc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,SAVED,rw,fields
from tools.tests.game_random_angle_dispatch_1514c858_match_static import fp_liveness
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
ENTRY=0x151332dc;PARENT=0x151321d0;TRIG=0x151423d8;COPY=0x10022ec0
VOLATILE={1,2,3,*range(4,16),24,25,31}
def main():
    dest=O/'interfaces-v3.json';assert not dest.exists() and json.loads((O/'inventory-v2.json').read_bytes())['passed']
    folder=O/'interfaces-v3';assert not folder.exists();folder.mkdir()
    pins=json.loads((B/'fingerprints.json').read_bytes());rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==pins['inputs']['conker/conker.us.bin']
    image=(B/'conker/build/conker.us.elf').read_bytes();layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};captures={};programs={}
    def capture(name):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);delta=0x10000000 if row['section']=='init' else 0x15000000-0x2d4b0
        blob=rom[start-delta:end-delta];at=elf_slot_offset(image,start,len(blob));(folder/(name+'.bin')).write_bytes(blob)
        captures[name]=dict(entry=hex(start),words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),production_literal_retail=image[at:at+len(blob)]==blob);programs[name]=struct.unpack('>'+str(len(blob)//4)+'I',blob)
    for name in ('func_151332DC','func_151321D0','func_151423D8','memcpy','func_1514672C','func_1516972C'):capture(name)
    assert captures['func_151321D0']['words']==119 and all(v['production_literal_retail'] for n,v in captures.items() if n!='func_151332DC')
    table_at=elf_slot_offset(image,0x80089988,4);table=image[table_at:table_at+4];assert table==rom[0x22e448:0x22e44c]==ENTRY.to_bytes(4,'big');(folder/'lifetime-table1.bin').write_bytes(table)
    table_source=(R/'conker/asm/data/22E370.rodata.s').read_text();block=table_source.split('dlabel D_80089988\n',1)[1].split('enddlabel D_80089988',1)[0]
    assert block.count('.word')==1 and '.word func_151332DC' in block
    parent=CFG(programs['func_151321D0'],PARENT);assert parent.calls[23]['target'] is None
    assert programs['func_151321D0'][17]==0x920a0077 and programs['func_151321D0'][23]==0x0320f809 and programs['func_151321D0'][22]==0x8f399988
    parent.calls[23]['target']=ENTRY
    gp={v['target']:dict(reads=sorted(SAVED|{4,29,31}),writes=sorted(VOLATILE)) for v in parent.calls.values()}
    fp={v['target']:(set(),set(range(20))) for v in parent.calls.values()}
    gl,gpasses=parent.liveness(gp);fl,fpasses=fp_liveness(parent,fp);post=('i',25)
    assert gl[post] & (VOLATILE-{31})=={2},gl[post]
    assert not fl[post]&set(range(20))
    root=CFG(programs['func_151332DC'],ENTRY);assert {v['target'] for v in root.calls.values()}=={TRIG,COPY}
    contracts={TRIG:dict(reads=sorted(SAVED|{4,29,31}),writes=sorted(VOLATILE)),COPY:dict(reads=sorted(SAVED|{4,5,6,29,31}),writes=sorted(VOLATILE))}
    summary=root.incoming_summary(contracts);assert set(summary['reads'])-SAVED-{31}=={4},summary
    fp_in,_=fp_liveness(root,{TRIG:(set(),set(range(20))),COPY:(set(),set(range(20)))})
    assert not fp_in[root.start]&set(range(20))
    incoming={root.start:frozenset({None})};queue=deque([root.start]);steps=0
    while queue:
        n=queue.popleft();steps+=1;assert steps<10000;k,i,*_=n;out=incoming[n]
        if k in ('i','d') and 2 in rw(root.words[i])[1]:
            op,rs,rt,rd,sa,f,imm=fields(root.words[i]);out=frozenset({imm}) if op==9 and rs==0 and rt==2 else frozenset({None})
        elif k=='c':out=frozenset({None})
        for child in root.edges[n]:
            merged=incoming.get(child,frozenset())|out
            if merged!=incoming.get(child):incoming[child]=merged;queue.append(child)
    assert root.returns and all(incoming[n]==frozenset({1}) for n in root.returns)
    trig_at=elf_slot_offset(image,0x8009a220,65*4);trig=image[trig_at:trig_at+65*4];(folder/'trig65.bin').write_bytes(trig)
    source=(B/'conker/src/game/generated_15F680.c').read_text();assert 'typedef s32 (*ActorLifetimeCallback15F680)(u8 *);' in source and 'D_80089988[actor[0x77]](actor)' in source
    q=dict(passed=True,function='func_151332DC',corrected_role='actor pulse scale/position and optional angular integration callback',anchor_task_label_was_provisional=True,
        API='s32(u8 *actor)',incoming_GP_arguments=[4],incoming_FP_arguments=[],return_word=1,return_V0_live_at_actual_parent=True,
        actual_parent='func_151321D0',parent_words=119,parent_frame=40,actual_JALR_index=23,actual_call_VA='0x1513222C',selector_byte_offset=0x77,valid_table_indices=[0],
        table='D_80089988',table_bytes=4,table_ROM='0x22E448',adjacent_matrix_callback_table_is_distinct=True,
        parent_post_GP_live=sorted(gl[post]),parent_post_FP_live=sorted(fl[post]),GP_liveness_passes=gpasses,FP_liveness_passes=fpasses,
        volatile_parent_live_GP=[2],other_volatile_GP_FP_outputs_dead=True,root_returns_one_all_CFG_paths=True,
        trig_words=27,trig_API='f32(u8)',trig_table_floats=65,trig_table_SHA256=hashlib.sha256(trig).hexdigest(),memcpy_words=11,reset_copy_bytes=12,
        actor_required_bytes=0x14b,angular_float_offsets=[0x20,0x24,0x28],scale_float_offsets=[0x2c,0x30,0x34],position_float_offsets=[0x38,0x3c,0x40],base_position_float_offsets=[0x134,0x138,0x13c],
        phase_float_to_int_requires_finite_representable_truncation=True,phase_integer_multiply_and_add_are_modulo32=True,complete_semantic_and_native_qualification_pending=True,
        captures=captures,source_installed=False,candidate_compiles=0,matching_credit=0,Claude_calls_attempted=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='captures'}),flush=True)
if __name__=='__main__':main()
