"""Qualify both complete padders, all neighbors and the register-only guards."""
import csv,io,json,re,sys
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
from tools.experiments.game_view_coefficient_commands_1515d6d0_registers import bound,prove
OWNER='generated_18A8F0';ASM=p.B/'conker/asm/18A8F0.s';BASE=p.B/'conker/retail_word_patches.us.csv';GUARDS=p.O/'retail_word_patches.us.csv'
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
 (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr[-1000:];return obj
def retained():
 full=ASM.read_text();result={}
 for name in re.findall(r'#pragma GLOBAL_ASM\("[^\"]*/(\w+)\.s"\)',(p.O/'selected-source.c').read_text()):
  a=full.index('glabel '+name+'\n');b=full.index('endlabel '+name,a)+len('endlabel '+name)
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+full[a:b]+'\n';text=text.replace('endlabel '+name,'.size '+name+',.-'+name)
  result[name]=assemble(text,'retained-'+name)
 return result
def emit(kind,obj,override=None,guards=GUARDS):
 args=dict(word_patches_path=guards,function_objects=dict(retained(),**(override or {})))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 # The global C layout's last slot extends 468 bytes beyond this ASM owner's
 # real end, into the following slice. Derive the generic comparison layout
 # from the immutable original owner boundary; never edit production layout
 # or trim emitted instructions/objects to make a comparison pass.
 base=(p.B/'conker/retail_layout.us.txt').read_bytes();rows=list(csv.DictReader(io.StringIO(base.decode())))
 start,end,_,_=pg.parse_retail_slice(ASM);last=[r for r in rows if r['filename']==OWNER][-1]
 assert last['function']=='func_1515FC60' and int(last['end'],0)==0x1515ff74 and end==0x1515fda0 and int(last['end'],0)-end==468
 old=','.join(last.values()).encode();replacement=old.rsplit(b',',1)[0]+b',0x1515FDA0';assert base.count(old)==1
 layout=p.O/'generic-original-owner-layout.csv';data=base.replace(old,replacement)
 if layout.exists():assert layout.read_bytes()==data
 else:layout.write_bytes(data)
 return restore_labels(pc.emit_padded_assembly(obj,layout,OWNER,**args),ASM)
def checked(raw,refs):
 truth,tr=p.payload(p.O/'original-target.o',p.FN)
 if len(raw)!=580 or refs!=tr or p.hashlib.sha256(raw).hexdigest()!='388ad71ec2a2fcefee636a97a697564859a2cfddeb3945e2564c8704ecf89aac':raise ValueError('Coefficient raw body or bindings changed')
 report=prove(bound(raw,refs),bound(truth,tr))
 if report['differing_words']!=45:raise ValueError('Coefficient register-only scope changed')
 return truth,tr
def make_guards():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=checked(raw,refs)
 before=BASE.read_bytes();assert not any(row['function']==p.FN for row in csv.DictReader(io.StringIO(before.decode())))
 out=io.StringIO(newline='');writer=csv.writer(out,lineterminator='\n');count=0
 for i,(a,b) in enumerate(zip(p.struct.iter_unpack('>I',raw),p.struct.iter_unpack('>I',truth))):
  if a==b:continue
  assert i*4 not in refs
  writer.writerow([OWNER,p.FN,hex(i*4),f'0x{a[0]:08X}',f'0x{b[0]:08X}','-','-','Normalize closed coefficient-packing temporary register allocation','','','false']);count+=1
 assert count==45;GUARDS.write_bytes(before+out.getvalue().encode());assert GUARDS.read_bytes().startswith(before)
def main():
 make_guards();raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=checked(raw,refs)
 neighbors=len(p.parse_object(p.O/p.BEFORE)[1])-1
 assert same_functions(p.O/p.BEFORE,p.O/'selected-owner.o',{p.FN})==neighbors
 assert p.normalized_pools(p.O/p.BEFORE)==p.normalized_pools(p.O/'selected-owner.o') and alloc_pools(p.O/p.BEFORE)==alloc_pools(p.O/'selected-owner.o')
 results=[]
 for kind in ('generated','generic'):
  before=assemble(emit(kind,p.O/p.BEFORE,guards=BASE),'before-labeled-'+kind)
  assert before.read_bytes()==(p.B/'conker/build/src/game/generated_18A8F0.c.o').read_bytes()
  selected=assemble(emit(kind,p.O/'selected-owner.o'),'selected-labeled-'+kind)
  reference=assemble(emit(kind,p.O/p.BEFORE,{p.FN:p.O/'original-target.o'},guards=BASE),'original-substitution-labeled-'+kind)
  assert selected.read_bytes()==reference.read_bytes() and p.payload(selected,p.FN)==(truth,tr)
  assert same_functions(before,selected,{p.FN})==neighbors and p.normalized_pools(before)==p.normalized_pools(selected) and alloc_pools(before)==alloc_pools(selected)
  results.append(selected);(p.O/('selected-'+kind+'.o')).write_bytes(selected.read_bytes())
 assert results[0].read_bytes()==results[1].read_bytes()
 # The only inherited warning whose location moves is outside the replaced
 # function. Normalize that exact filename and measured source line only.
 old=(p.O/p.DIAGNOSTICS).read_text();new=(p.O/'candidate13-final-readable-diagnostics.txt').read_text()
 old=old.replace('before-retail-profile.c, line 383:','OWNER.c, line UNCHANGED:')
 new=new.replace('candidate13-final-readable.c, line 407:','OWNER.c, line UNCHANGED:')
 assert old==new
 report=dict(function=p.FN,words=145,slot_words=145,frame=24,alignment_words=0,raw_direct_words=100,raw_byte_exact=False,register_only_guards=45,bindings=7,insertions=0,omissions=0,neighbors=neighbors,retained_GLOBAL_ASM=len(retained()),all_raw_and_padded_neighbors_fixed=True,pools_and_all_allocatable_sections_fixed=True,both_complete_padders_and_original_substitution_equal=True,generic_layout_derived_from_original_owner_boundary=True,global_C_layout_overhang_into_following_slice_bytes=468,production_layout_unchanged=True,only_exact_unchanged_neighbor_diagnostic_line_movement=True,raw_owner_sha256=p.sha(p.O/'selected-owner.o'),padded_owner_sha256=p.sha(results[0]),guard_ledger_sha256=p.sha(GUARDS),source_installed=False,matching_credit=0)
 report.update(source_sha256=p.sha(p.O/'selected-source.c'),raw_object_sha256=p.sha(p.O/'selected-owner.o'),padded_object_sha256=p.sha(results[0]),raw_words=145,guard_rows_added=45)
 (p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
