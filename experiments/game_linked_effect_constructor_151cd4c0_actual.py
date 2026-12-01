from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Replay the real three-stage owner route; explicitly predict debug timestamps."""
import json,shlex,subprocess,shutil,re,struct,time
from tools.experiments import game_linked_effect_constructor_151cd4c0_compile as m
def main():
    target_packet.prepare()
    label='complete-effect-first-explicit'
    recipe=json.loads((m.O/(label+'-commands.json')).read_bytes());assert len(recipe)==3
    recipe=[[str(target_packet.TOOLROOT/x[9:])if x.startswith("../tools/")else x for x in row]for row in recipe]
    assert all(x in recipe[0]for x in('-O2','-g3','-mips2','-o32'))
    guards=(m.O/'replay-snapshot-proposed-guards.csv').relative_to(m.C).as_posix()
    recipe=[[guards if x=='retail_word_patches.us.csv'else x for x in row]for row in recipe]
    target=m.O/(label+'-make')/(m.SOURCE+'.o');raw=target.with_suffix('.o.compact')
    assert raw.stat().st_nlink==1
    for p in(raw,target,target.with_suffix('.o.padded.s')):
        assert p.resolve().is_relative_to(m.O.resolve());dst=m.O/('before-qualified-replay-'+p.name)
        if not dst.exists():shutil.copyfile(p,dst)
    mk=m.O/'replay-snapshot-qualified-actual.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join('>'if x=='>'else shlex.quote(x)for x in row)+'\n'for row in recipe))
    started=int(time.time());p=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=m.C,capture_output=True,text=True);finished=int(time.time())
    (m.O/'replay-snapshot-qualified-actual-Make.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
    old=(m.O/'selected-snapshot-owner.o').read_bytes();new=raw.read_bytes()
    def extent(data):
        h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]]
        hits=[s for s in ss if names[s[0]:].split(b'\0',1)[0]==b'.mdebug'];assert len(hits)==1
        return hits[0][4],hits[0][5]
    offset,size=extent(old);assert extent(new)==(offset,size) and len(old)==len(new)
    marker=(m.O/(label+'-source.c')).relative_to(m.C).as_posix().encode()+b'\0'
    od,nd=old[offset:offset+size],new[offset:offset+size]
    hits=[x.end()for x in re.finditer(re.escape(marker),od)if od[x.end():x.end()+10].isdigit()and od[x.end()+10:x.end()+11]==b'\0']
    assert len(hits)==1,hits
    at=hits[0];old_tag,new_tag=od[at:at+10],nd[at:at+10];assert old_tag.isdigit()and new_tag.isdigit() and started<=int(new_tag)<=finished
    positions=[x.start()+1 for x in re.finditer(b'\0'+old_tag+b'\0',od)]
    assert len(positions)==38 and at in positions,positions
    pred=bytearray(old);records=[]
    for pos in positions:
        assert nd[pos:pos+11]==new_tag+b'\0'
        start=od.rfind(b'\0',0,pos-1)+1;name=od[start:pos-1].decode();path=name.split(':',1)[1]
        assert path.startswith('/mnt/c/')and path.endswith(('.c','.h')),name
        count=od[pos+11:].split(b'\0',1)[0];assert count.isdigit()
        source=__import__('pathlib').Path(path);assert source.is_file()and source.stat().st_size==int(count),(name,count)
        records.append(dict(record_offset=pos,source_path=name,source_bytes=int(count),source_SHA256=__import__('hashlib').sha256(source.read_bytes()).hexdigest()))
        pred[offset+pos:offset+pos+10]=new_tag
    assert len({x['source_path']for x in records})==38
    assert bytes(pred)==new,'Every raw byte including typed debug metadata'
    assert m.same_functions(m.O/'selected-snapshot-owner.o',raw,set())==52
    assert target.read_bytes()==(m.O/'replay-snapshot-generated-snapshot-owner.o').read_bytes()
    shutil.copyfile(raw,m.O/'replay-actual-selected-snapshot-owner.o');shutil.copyfile(target,m.O/'replay-actual-proposed-snapshot-owner.o')
    q=dict(actual_Make_commands=3,actual_Make_exit=0,fresh_raw_owner_every_byte_equal_metadata_prediction=True,source_record_timestamp_fields=38,validated_source_records=records,old_timestamp=old_tag.decode(),new_timestamp=new_tag.decode(),fresh_process_epoch_bounds=[started,finished],fresh_padded_owner_every_byte_equal_both_padders=True,all52_raw_functions_and_bindings_equal=True,comparison_exclusions=0,unchanged_O2_g3_mips2_o32_profile=True,source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-snapshot-actual-recipe.json').write_text(json.dumps(q,indent=2)+'\n');(m.O/'replay-snapshot-qualified-actual-commands.json').write_text(json.dumps(recipe,indent=2)+'\n')
    report=dict(actual_Make_commands=3,actual_Make_exit=0,fresh_raw_owner_every_byte_equal_metadata_prediction=True,source_record_timestamp_fields=38,fresh_padded_owner_every_byte_equal_both_padders=True,all52_raw_functions_and_bindings_equal=True,comparison_exclusions=0,unchanged_O2_g3_mips2_o32_profile=True,source_installed=target_packet.installed(),matching_credit=0)
    print(json.dumps(report),flush=True)
    return report
