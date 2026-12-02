"""Qualify the complete real split-owner padder and original ASM substitution."""
import csv,io,json,struct,subprocess
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools import pad_c_object as pc
def assemble(text,label):
 p=r.O/(label+'.s');p.write_text(text);obj=p.with_suffix('.o')
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def emit(manifest,original=False):
 overrides={'func_15138BC0':r.O/'selected-effects.o'}
 if original:overrides[r.FN]=r.O/'original-target.o'
 return pc.emit_padded_assembly(r.O/'selected-owner.o',r.B/'conker/retail_layout.us.txt','game_161520',rodata_symbol='jtbl_800A4350_game',word_patches_path=manifest,function_objects=overrides)
def main():
 assert json.loads((r.O/'guard-proof.json').read_bytes())['normalization_proved']
 proposed=assemble(emit(r.O/'proposed-guards.csv'),'selected-generic-owner')
 reference=assemble(emit(r.B/'conker/retail_word_patches.us.csv',True),'independent-original-generic-owner')
 assert proposed.read_bytes()==reference.read_bytes()
 assert r.payload(proposed,r.FN)==r.payload(r.O/'original-target.o',r.FN)
 assert r.same_functions(r.O/'before-owner.o',proposed,{r.FN})==64
 assert r.same_functions(r.O/'baseline-recipe-owner.o',r.O/'selected-owner.o',{r.FN})==63
 assert r.same_functions(r.O/'baseline-recipe-effects.o',r.O/'selected-effects.o')==1
 assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(proposed)
 old=(r.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));rows=list(csv.DictReader(io.StringIO(','.join(fields)+'\n'+(r.O/'guard-additions.csv').read_text())))
 rows[0]['expected']=hex(int(rows[0]['expected'],0)^1);buffer=io.StringIO(newline='');csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n').writerows(rows)
 stale=r.O/'stale-expected-guards.csv';stale.write_bytes(old+buffer.getvalue().encode())
 try:emit(stale)
 except ValueError:pass
 else:raise AssertionError('Stale expected word accepted')
 report=dict(function=r.FN,body_words=112,slot_words=112,frame=136,direct_words=110,guard_rows=2,independent_original_ASM_substitution_every_owner_byte_equal=True,actual_split_owner_padder=True,raw_neighbors_unchanged=63,padded_neighbors_unchanged=64,GLOBAL_ASM_references_preserved=24,separate_effect_function_unchanged=True,rodata_symbol='jtbl_800A4350_game',literal_pools_unchanged=True,effective_controls=['stale-expected-word'],source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
