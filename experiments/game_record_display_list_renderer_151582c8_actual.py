"""Replay all six actual recipe stages and predict every compact metadata byte."""
import hashlib,json,os,re,shlex,shutil,struct,subprocess,time
from pathlib import Path
from tools.experiments import game_record_display_list_renderer_151582c8_compile as m
from tools.experiments import game_record_display_list_renderer_151582c8_packet as target_packet
def main():
    target_packet.prepare()
    recipe=json.loads((m.O/'selected-commands.json').read_bytes());assert len(recipe)==6
    recipe=[[str(target_packet.TOOLROOT/x[9:])if x.startswith("../tools/")else x for x in row]for row in recipe]
    assert all(x in recipe[1] for x in ('-O2','-g3','-mips2','-o32'))
    recipe=[[ (m.O/'replay-proposed-guards.csv').relative_to(m.C).as_posix() if x=='retail_word_patches.us.csv' else x for x in row] for row in recipe]
    # Identical stock recipe, with a fail-closed gate immediately before padding.
    recipe[3]=['python3',str(target_packet.TOOLROOT/'check_record_display_list_renderer_151582c8_pool.py'),str(m.O/'selected-make'/(m.SOURCE+'.o.compact')),'--manifest',str(target_packet.TOOLROOT/'experiments/game_record_display_list_renderer_151582c8_manifest.json')]
    target=m.O/'selected-make'/(m.SOURCE+'.o');raw=Path(str(target)+'.compact')
    assert raw.stat().st_nlink==1
    mk=m.O/'replay-snapshot-qualified-actual.mk'
    mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join((x if x=='>'else shlex.quote(x)) for x in row)+'\n' for row in recipe))
    env=dict(os.environ,PYTHONPATH=str(target_packet.TOOLROOT))
    started=int(time.time());q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=m.C,capture_output=True,text=True,env=env);finished=int(time.time())
    (m.O/'replay-snapshot-qualified-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    old=(m.O/'selected-owner.o').read_bytes();new=raw.read_bytes()
    def extent(data):
        h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])]
        st=ss[h[13]];names=data[st[4]:st[4]+st[5]]
        hit=[s for s in ss if names[s[0]:].split(b'\0',1)[0]==b'.mdebug'];assert len(hit)==1
        return hit[0][4],hit[0][5]
    offset,size=extent(old);assert extent(new)==(offset,size) and len(old)==len(new)
    marker=(m.O/'selected-source.c').relative_to(m.C).as_posix().encode()+b'\0'
    od,nd=old[offset:offset+size],new[offset:offset+size]
    hits=[x.end() for x in re.finditer(re.escape(marker),od) if od[x.end():x.end()+10].isdigit() and od[x.end()+10:x.end()+11]==b'\0']
    assert len(hits)==1,hits
    at=hits[0];old_tag,new_tag=od[at:at+10],nd[at:at+10]
    assert old_tag.isdigit() and new_tag.isdigit() and started<=int(new_tag)<=finished
    positions=[x.start()+1 for x in re.finditer(b'\0'+old_tag+b'\0',od)]
    assert at in positions and len(positions)>1
    predicted=bytearray(old);records=[]
    for pos in positions:
        assert nd[pos:pos+11]==new_tag+b'\0'
        start=od.rfind(b'\0',0,pos-1)+1;name=od[start:pos-1].decode();path=name.split(':',1)[1]
        assert path.startswith('/mnt/c/') and path.endswith(('.c','.h')),name
        count=od[pos+11:].split(b'\0',1)[0];assert count.isdigit()
        p=Path(path);assert p.is_file() and p.stat().st_size==int(count)
        records.append(dict(record_offset=pos,source_path=name,source_bytes=int(count),source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest()))
        predicted[offset+pos:offset+pos+10]=new_tag
    assert len({x['source_path'] for x in records})==len(records)
    assert bytes(predicted)==new,'Every compact owner byte must be explained'
    assert m.same_functions(m.O/'selected-owner.o',raw,set())==37
    assert target.read_bytes()==(m.O/'replay-selected-generated-owner.o').read_bytes()==(m.O/'replay-selected-generic-owner.o').read_bytes()
    shutil.copyfile(raw,m.O/'replay-actual-selected-owner.o');shutil.copyfile(target,m.O/'replay-actual-proposed-owner.o')
    report=dict(actual_Make_commands=6,actual_Make_exit=0,fresh_raw_owner_every_byte_equal_metadata_prediction=True,
        source_record_timestamp_fields=len(records),validated_source_records=records,old_timestamp=old_tag.decode(),
        new_timestamp=new_tag.decode(),fresh_process_epoch_bounds=[started,finished],
        fresh_padded_owner_every_byte_equal_both_padders=True,all37_raw_functions_and_bindings_equal=True,
        comparison_exclusions=0,
        actual_proposed_owner_O2_g3_mips2_o32_stock_profile=True,source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-snapshot-actual-recipe.json').write_text(json.dumps(report,indent=2)+'\n')
    (m.O/'replay-snapshot-qualified-actual-commands.json').write_text(json.dumps(recipe,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items()if k not in('validated_source_records','old_timestamp','new_timestamp','fresh_process_epoch_bounds')}),flush=True)

    stable={k:v for k,v in report.items()if k not in("validated_source_records","old_timestamp","new_timestamp","fresh_process_epoch_bounds")}
    return stable
