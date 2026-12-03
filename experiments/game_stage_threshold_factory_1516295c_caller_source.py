"""Qualify the sole C caller's typed factory interface without changing its code."""
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
from tools.experiments import game_stage_threshold_factory_1516295c_objects as q
import json,shlex,shutil,struct
SOURCE='conker/src/game_36680.c';OWNER='game_36680';OBJ='conker/build/src/game_36680.c.o';FN='func_15009990'
def actual(source,phase):
    copy=p.O/('caller-'+phase+'-source.c');copy.write_bytes(source.encode());build=p.O/('caller-'+phase+'-make');target=build/'src/game_36680.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    dry=q.run(['make','--no-print-directory','-f',p.B/'conker/Makefile','-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()]);commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')];assert len(commands)==5
    commands=[[(copy.relative_to(p.C).as_posix() if v=='src/game_36680.c' else (p.B/'conker/retail_word_patches.us.csv').relative_to(p.C).as_posix() if v=='retail_word_patches.us.csv' else v) for v in row] for row in commands]
    (p.O/('caller-'+phase+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode());mk=p.O/('caller-'+phase+'.mk');mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands)).encode());q.run(['make','--no-print-directory','-f',mk,'all'],log='caller-'+phase+'-Make.log');raw=p.O/('caller-'+phase+'-raw.o');shutil.copyfile(p.Path(str(target)+'.compact'),raw);return raw,target
def main():
    before=(p.B/SOURCE).read_text();assert 'func_1516295C(' not in before[:before.index('void '+FN+'(')]
    lo,hi=p.function_span(before,FN);body=before[lo:hi]
    body=body.replace('struct132 * temp_v0;','struct225 *record;').replace('temp_v0','record')
    body=body.replace('func_1516295C(arg0,','func_1516295C((struct226 *)arg0,').replace('memcpy(&record->unk48, &sp40, 1);','/* extraSize=1 reserves this byte after the 0x30-byte payload. */\n        memcpy((u8 *)record + 0x48, &sp40, 1);')
    assert body!=before[lo:hi] and 'struct132' not in body
    source=before[:lo]+body+before[hi:];marker='struct225 *func_151623F4(struct226 *, u8, u8, u8, s8, s16, u8, s32);';assert source.count(marker)==1
    source=source.replace(marker,marker+'\n'+p.SIGNATURE+';',1);path=p.O/'selected-caller-source.c';path.write_bytes(source.encode())
    a,old=actual(before,'before');b,after=actual(source,'selected');count=p.same_functions(a,b,set());assert p.normalized_pools(a)==p.normalized_pools(b)
    assert old.read_bytes()==after.read_bytes()==(p.B/OBJ).read_bytes()
    generic=q.assemble(q.pc.emit_padded_assembly(b,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv'),'caller-selected-generic');assert generic.read_bytes()==old.read_bytes()
    rows=q.pc.load_layout(p.B/'conker/retail_layout.us.txt',OWNER);rom=(p.R/'conker/conker.us.bin').read_bytes();lines=[]
    for row in rows:
        lines.append('glabel '+row['name'])
        for va in range(row['address'],row['end'],4):
            at=va-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {va:08X} {w:08X} */ .word 0x{w:08X}')
    inventory=p.O/'caller-owner-layout.s';inventory.write_bytes(('\n'.join(lines)+'\n').encode());generated=q.assemble(q.pg.emit_padded_assembly(b,inventory,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv'),'caller-selected-generated');assert generated.read_bytes()==generic.read_bytes()
    report=dict(function=FN,target=p.FN,source=SOURCE,object=OBJ,prototype_parameters=13,typed_owner_pointer=True,typed_record_pointer_return=True,legacy_struct132_result_view_removed=True,caller_extra_byte_offset=72,allocated_bytes_for_this_call=73,all_raw_function_bodies_and_bindings_fixed=count,pools_fixed=True,both_padded_objects_literal_equal_baseline=True,actual_Make_stages=10,selected_source_sha256=p.sha(path),padded_sha256=p.sha(after),target_only_matching_credit=0,source_installed=False)
    (p.O/'caller-source.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
