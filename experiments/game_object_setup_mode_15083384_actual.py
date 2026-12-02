"""Replay both actual owner recipes and account for every compact metadata byte."""
import json,os,re,shlex,shutil,struct,subprocess,time
from tools.experiments import game_object_setup_mode_15083384_compile as r
def extent(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];hit=[s for s in ss if names[s[0]:].split(b'\0',1)[0]==b'.mdebug'];assert len(hit)==1;return hit[0][4],hit[0][5]
def main():
 reports=[]
 for label,source in (('selected',r.SOURCE),('selected-caller',r.CALLER)):
  recipe=json.loads((r.O/(label+'-commands.json')).read_bytes());assert len(recipe)==(5 if label=='selected' else 3)
  recipe=[[(r.O/'proposed-guards.csv').relative_to(r.C).as_posix() if x=='retail_word_patches.us.csv' else x for x in row] for row in recipe]
  target=r.O/(label+'-make')/(source+'.o');raw=Path(str(target)+'.compact');assert raw.stat().st_nlink==1
  mk=r.O/(label+'-complete-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>' else shlex.quote(x) for x in row)+'\n' for row in recipe))
  started=int(time.time());q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=r.C,capture_output=True,text=True);finished=int(time.time());(r.O/(label+'-complete-actual-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
  old=(r.O/(label+'-owner.o')).read_bytes();new=raw.read_bytes();offset,size=extent(old);assert extent(new)==(offset,size) and len(old)==len(new)
  marker=(r.O/(label+'-source.c')).relative_to(r.C).as_posix().encode()+b'\0';od,nd=old[offset:offset+size],new[offset:offset+size]
  hits=[x.end() for x in re.finditer(re.escape(marker),od) if od[x.end():x.end()+10].isdigit() and od[x.end()+10:x.end()+11]==b'\0'];assert len(hits)==1,hits
  at=hits[0];oldtag,newtag=od[at:at+10],nd[at:at+10];assert oldtag.isdigit() and newtag.isdigit() and started<=int(newtag)<=finished
  positions=[x.start()+1 for x in re.finditer(b'\0'+oldtag+b'\0',od)];assert at in positions and len(positions)>1
  predicted=bytearray(old);records=[]
  for pos in positions:
   assert nd[pos:pos+11]==newtag+b'\0';start=od.rfind(b'\0',0,pos-1)+1;name=od[start:pos-1].decode();path=name.split(':',1)[1];assert path.startswith('/mnt/c/') and path.endswith(('.c','.h'))
   count=od[pos+11:].split(b'\0',1)[0];assert count.isdigit();p=Path(path);assert p.is_file() and p.stat().st_size==int(count)
   records.append(dict(record_offset=pos,source_path=name,source_bytes=int(count),source_SHA256=r.sha(p)));predicted[offset+pos:offset+pos+10]=newtag
  assert len({x['source_path'] for x in records})==len(records);assert bytes(predicted)==new,'Unaccounted compact object bytes'
  expected=r.O/('selected-generated-owner.o' if label=='selected' else 'before-caller-owner.o');assert target.read_bytes()==expected.read_bytes()
  assert r.same_functions(r.O/(label+'-owner.o'),raw,set())==(31 if label=='selected' else 60)
  shutil.copyfile(raw,r.O/('actual-'+label+'-owner.o'));shutil.copyfile(target,r.O/('actual-'+label+'-padded-owner.o'))
  reports.append(dict(owner=source,actual_Make_commands=len(recipe),exit=0,fresh_raw_owner_every_byte_equal_metadata_prediction=True,validated_source_records=records,old_timestamp=oldtag.decode(),new_timestamp=newtag.decode(),fresh_process_epoch_bounds=[started,finished],padded_object_equal_qualified=True,comparison_exclusions=0))
 report=dict(function=r.FN,owners=reports,total_actual_Make_commands=sum(x['actual_Make_commands'] for x in reports),raw_functions_preserved=91,comparison_exclusions=0,source_installed=False,matching_credit=0);(r.O/'snapshot-actual-recipe.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='owners'}),flush=True)
from pathlib import Path
if __name__=='__main__':main()
