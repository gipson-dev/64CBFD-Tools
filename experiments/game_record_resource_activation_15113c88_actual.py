"""Predict every fresh compact byte for target and repaired caller, then pad both."""
import hashlib,json,os,re,shlex,shutil,struct,subprocess,time
from pathlib import Path
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
def extent(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];s=ss[h[13]];names=data[s[4]:s[4]+s[5]];hit=[s for s in ss if names[s[0]:].split(b'\0',1)[0]==b'.mdebug'];assert len(hit)==1;return hit[0][4],hit[0][5]
def repeat(label,source_name,stages,expected_functions,expected_padded,raw_saved,padded_saved):
 recipe=json.loads((r.O/(label+'-commands.json')).read_bytes());assert len(recipe)==stages
 toolroot=getattr(r,'TOOLROOT',r.R/'tools')
 recipe=[[str(toolroot/x[9:])if x.startswith('../tools/')else(r.O/'replay-proposed-guards.csv').relative_to(r.C).as_posix()if x=='retail_word_patches.us.csv'else x for x in row]for row in recipe]
 cc=next(row for row in recipe if row[0]=='../ido/ido5.3_recomp/cc');assert all(x in cc for x in('-O2','-g3','-mips2','-o32'))
 raw=r.C/cc[cc.index('-o')+1];target=r.C/recipe[-1][recipe[-1].index('-o')+1];assert raw.stat().st_nlink==1
 mk=r.O/('replay-snapshot-'+label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n'for row in recipe))
 old=(r.O/(label+'-owner.o')).read_bytes();started=int(time.time());q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=r.C,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH=str(toolroot)));finished=int(time.time());(r.O/('replay-snapshot-'+label+'-actual-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 new=raw.read_bytes();offset,size=extent(old);assert extent(new)==(offset,size)and len(old)==len(new)
 marker=(r.O/source_name).relative_to(r.C).as_posix().encode()+b'\0';od,nd=old[offset:offset+size],new[offset:offset+size];hits=[m.end()for m in re.finditer(re.escape(marker),od)if od[m.end():m.end()+10].isdigit()and od[m.end()+10:m.end()+11]==b'\0'];assert len(hits)==1,hits
 at=hits[0];old_tag,new_tag=od[at:at+10],nd[at:at+10];assert old_tag.isdigit()and new_tag.isdigit()and started<=int(new_tag)<=finished
 positions=[m.start()+1 for m in re.finditer(b'\0'+old_tag+b'\0',od)];assert at in positions and len(positions)>1;predicted=bytearray(old);records=[]
 for pos in positions:
  assert nd[pos:pos+11]==new_tag+b'\0';start=od.rfind(b'\0',0,pos-1)+1;name=od[start:pos-1].decode();path=name.split(':',1)[1];assert path.startswith('/mnt/c/')and path.endswith(('.c','.h'));count=od[pos+11:].split(b'\0',1)[0];assert count.isdigit();p=Path(path);assert p.is_file()and p.stat().st_size==int(count)
  records.append(dict(record_offset=pos,source_path=name,source_bytes=int(count),source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest()));predicted[offset+pos:offset+pos+10]=new_tag
 assert len({x['source_path']for x in records})==len(records)and bytes(predicted)==new,'Every compact byte must be explained'
 assert r.same_functions(r.O/(label+'-owner.o'),raw,())==expected_functions
 for name in expected_padded:assert target.read_bytes()==(r.O/name).read_bytes(),(label,name)
 shutil.copyfile(raw,r.O/raw_saved);shutil.copyfile(target,r.O/padded_saved)
 result=dict(owner=label,actual_Make_commands=stages,source_record_timestamp_fields=len(records),validated_source_records=records,old_timestamp=old_tag.decode(),new_timestamp=new_tag.decode(),fresh_process_epoch_bounds=[started,finished],every_compact_byte_equal_metadata_prediction=True,all_raw_functions_and_bindings_equal=expected_functions,padded_owner_every_byte_equal_qualified=True,comparison_exclusions=0)
 (r.O/('replay-snapshot-'+label+'-actual-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');return result
def main():
 target_packet.prepare()
 target=repeat('selected','selected-source.c',5,34,['selected-generic-owner.o','selected-generated-owner.o'],'replay-actual-selected-owner.o','replay-actual-proposed-owner.o')
 caller=repeat('caller-selected','caller-selected-source.c',3,16,['caller-selected-padded-owner.o','caller-baseline-padded-owner.o'],'replay-actual-caller-selected-owner.o','replay-actual-caller-proposed-owner.o')
 assert(r.O/'replay-actual-caller-proposed-owner.o').read_bytes()==(r.B/'conker/build/src/game_45B80.c.o').read_bytes()
 q=dict(actual_Make_commands=8,target_stages=5,caller_stages=3,actual_Make_exit=0,owners=[target,caller],fresh_raw_owners_every_byte_equal_metadata_prediction=True,fresh_padded_target_every_byte_equal_both_padders=True,fresh_padded_caller_every_byte_equal_original_production=True,source_record_timestamp_fields=target['source_record_timestamp_fields']+caller['source_record_timestamp_fields'],comparison_exclusions=0,stock_O2_g3_mips2_o32_profiles=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-snapshot-actual-recipe.json').write_text(json.dumps(q,indent=2)+'\n');stable={k:v for k,v in q.items()if k!='owners'};print(json.dumps(stable),flush=True);return stable
