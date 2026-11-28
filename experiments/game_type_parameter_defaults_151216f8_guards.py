"""Both scheduling guards must be effective and reject stale raw words."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import csv,io,json,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_type_parameter_defaults_151216f8_match as objects
from tools.experiments.game_paired_ground_constructor_match import payload
def main():
 target_packet.prepare()
 source=O/'selected-owner.o';truth=payload(O/'original-target.o',objects.FN);text=(O/'selected-guards.csv').read_text();rows=list(csv.DictReader(io.StringIO(text)));fields=text.splitlines()[0].split(',');target=[i for i,r in enumerate(rows)if r['filename']==objects.OWNER and r['function']==objects.FN];assert len(target)==2
 where=O/'guard-controls';where.mkdir(exist_ok=True);removed=[];stale=[]
 def write(label,values):
  path=where/(label+'.csv');out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(values);path.write_text(out.getvalue());return path
 def emit(kind,csvpath):
  if kind=='generic':return objects.pc.emit_padded_assembly(source,B/'conker/retail_layout.us.txt',objects.OWNER,word_patches_path=csvpath)
  return objects.pg.emit_padded_assembly(source,B/'conker/asm/14D110.s',filename=objects.OWNER,word_patches_path=csvpath)
 for kind in('generic','generated'):
  for i in target:
   label=kind+'-'+rows[i]['offset'];path=write('remove-'+label,[r for j,r in enumerate(rows)if i!=j]);assembly=emit(kind,path);out=where/('remove-'+label+'.o');objects.assemble(assembly,out);assert payload(out,objects.FN)!=truth;removed.append(label)
   values=[dict(r)for r in rows];values[i]['expected']=f"0x{int(values[i]['expected'],0)^1:08X}";path=write('stale-'+label,values)
   try:emit(kind,path)
   except ValueError as error:
    assert 'expected'in str(error).lower()or'word'in str(error).lower(),str(error);stale.append(label)
   else:raise AssertionError(('stale expected word accepted',label))
 q=dict(guard_removals_visible=removed,stale_expected_words_rejected=stale,guards_per_padder=2,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guard-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
