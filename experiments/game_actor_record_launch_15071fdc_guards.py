"""Every new word/binding expectation must reject drift in the actual padder."""
import csv,io,hashlib,json
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
def main():
 prior=(q.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader((q.O/'guard-additions.csv').open(),fieldnames=fields));assert len(rows)==45
 assert(q.O/'proposed-guards.csv').read_bytes()==prior+(q.O/'guard-additions.csv').read_bytes()
 controls=[];bad=q.O/'guard-control-scratch.csv'
 for i,row in enumerate(rows):
  for field,value in [('expected',hex(int(row['expected'],0)^1)),('expected_relocations','R_MIPS_HI16:deliberately_wrong_symbol')]:
   changed=[dict(r)for r in rows];changed[i][field]=value;buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(changed);data=prior+buf.getvalue().encode();bad.write_bytes(data)
   try:q.emit('generic',q.O/'selected-owner.o',bad)
   except ValueError as e:
    assert 'stale'in str(e).lower(),str(e);controls.append(dict(offset=row['offset'],field=field,mutant_sha256=hashlib.sha256(data).hexdigest(),rejection=str(e)))
   else:raise AssertionError(('Guard failed open',i,field))
 return q.report('all-guard-controls',dict(function=q.FN,guard_rows=45,effective_rejections=len(controls),all_existing_guard_bytes_preserved=True,controls=controls,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
