"""Close the leaf return packet and explicitly audit the shared getter pool."""
import csv,io,json,shutil,struct,sys
from tools.experiments import game_player_status_setter_15085710_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_actor_state_tick_integration import same_functions
OWNER='generated_B21B0';GETTER='func_150859AC';ASM=p.B/'conker/asm/B21B0.s'
BASE_GUARDS=p.B/'conker/retail_word_patches.us.csv';GUARDS=p.O/'proposed-guards.csv'
SETTER_CASES=(64,92,120,168,244,304,332,408,476,504,532,604)
GETTER_CASES=(76,100,128,156,184,212,240)

def wordmap(i):return i+(i>=150)
def words(raw):return [w[0] for w in struct.iter_unpack('>I',raw)]

def prove(raw,refs,truth,tr):
 assert len(raw)==664 and len(truth)==668
 source,target=words(raw),words(truth)
 expected=[(7,0x1020009c,0x1020009d),(9,0x1020009a,0x1020009b),(66,0x15600061,0x15600062),(140,0x15800017,0x15800018),(148,0x03e00008,0xac59000c),(149,0xac59000c,0x03e00008)]
 diffs=[(i,a,target[wordmap(i)]) for i,a in enumerate(source) if a!=target[wordmap(i)]];assert diffs==expected
 assert source[148:150]==[0x03e00008,0xac59000c] and target[148:151]==[0xac59000c,0x03e00008,0]
 canonical={wordmap(at//4)*4:[(kind,'jtbl_8009D970' if symbol=='.rodata' else symbol) for kind,symbol in rows] for at,rows in refs.items()}
 assert canonical==tr
 branches=[]
 for i,w in enumerate(source):
  op=w>>26
  if op in (1,4,5,6,7,20,21,22,23):
   j=wordmap(i);v=target[j];assert w>>16==v>>16
   a=i+1+struct.unpack('>h',struct.pack('>H',w&65535))[0];b=j+1+struct.unpack('>h',struct.pack('>H',v&65535))[0]
   assert 0<=a<len(source) and wordmap(a)==b and source[i+1]==target[j+1]
   branches.append(dict(source=i,target=j,source_destination=a,retail_destination=b))
  elif op in (2,3):raise AssertionError('Unexpected direct transfer')
  elif op==0 and w&63 in (8,9):
   assert w&63==8
   assert w>>21&31 in (8,31)
 assert all(b['retail_destination']!=150 for b in branches)
 return dict(raw_words=166,retail_words=167,replacements=6,insertions=1,omissions=0,branch_edges=branches,unchanged_words=160,all_bindings_mapped=True,closed_return_packet=dict(raw_indices=[148,149],retail_indices=[148,149,150],stored_register=25,base_register=2,offset=12,return_register=31,store_preserves_return_register=True),scope='Immutable instructions, no PC observation, quiet mapped RAM; raw access/fault state parity is not claimed')

def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists() or obj.exists():assert path.read_bytes()==text.encode() and obj.is_file();return obj
 path.write_bytes(text.encode());q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
 (p.O/(label+'-as.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr[-2000:];return obj

def emit(kind,obj,override=None,guards=None,rodata='jtbl_8009D970'):
 args=dict(word_patches_path=guards or GUARDS,function_objects=dict(override or {}),rodata_symbol=rodata)
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**args)
 text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,**args)
 # Retain the original jump exports, including names inside stub zero gaps.
 start,end,functions,original=pg.parse_retail_slice(ASM);labels={at-start:names for at,names in original.items()};seen=set();offset=0;lines=[]
 for line in text.splitlines():
  if offset in labels and offset not in seen and line.startswith(('.word ','.reloc ','.space ')):
   for name in labels[offset]:lines.extend(('.globl '+name,name+':'))
   seen.add(offset)
  if line.startswith('.space '):
   end=offset+int(line.split()[1].rstrip(','),0)
   for at in sorted(i for i in labels if offset<i<end):
    lines.append('.space 0x%X, 0'%(at-offset));offset=at
    for name in labels[at]:lines.extend(('.globl '+name,name+':'))
    seen.add(at)
   if offset!=end:lines.append('.space 0x%X, 0'%(end-offset))
   offset=end;continue
  lines.append(line)
  if line.startswith('.word '):offset+=4
 assert seen==set(labels)
 return '\n'.join(lines)+'\n'

def rebase_reference_getter(text):
 # D9A0 == D970 + 0x30: canonicalize exactly this already matched accessor.
 start=text.index(GETTER+':');end=text.index('.size '+GETTER,start);part=text[start:end];lines=part.splitlines();changes=[]
 for i,line in enumerate(lines):
  if line.startswith('.reloc ') and 'jtbl_8009D9A0' in line:
   assert line.endswith('jtbl_8009D9A0')
   lines[i]=line.replace('jtbl_8009D9A0','jtbl_8009D970');changes.append(line)
   if 'R_MIPS_LO16' in line:
    assert lines[i+1].startswith('.word ');old=int(lines[i+1].split()[1],0);assert old&65535==0
    lines[i+1]='.word 0x%08X'%(old+48)
 assert len(changes)==2 and sum('R_MIPS_HI16' in x for x in changes)==1 and sum('R_MIPS_LO16' in x for x in changes)==1
 return text[:start]+'\n'.join(lines)+'\n'+text[end:]

def main():
 source=p.O/'candidate11-explicit-modular-updates-source.c';selected=p.O/'candidate11-explicit-modular-updates.o'
 assert p.sha(source)=='6e5af8e10a22ee0ba4704b3f3a7d0507c877fe30fdd7ca8964b61a37f612abb8'
 shutil.copyfile(source,p.O/'selected-source.c');shutil.copyfile(selected,p.O/'selected-owner.o')
 raw,refs=p.payload(selected,p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);relation=prove(raw,refs,truth,tr)
 old,new=p.normalized_pools(p.O/'before.o'),p.normalized_pools(selected)
 assert old=={'.rodata':(bytes(32),tuple((4*i,GETTER,off) for i,off in enumerate(GETTER_CASES))),'.data':None}
 assert new=={'.rodata':(bytes(80),tuple([(4*i,p.FN,off-(off>=604)*4) for i,off in enumerate(SETTER_CASES)]+[(48+4*i,GETTER,off) for i,off in enumerate(GETTER_CASES)])),'.data':None}
 a,ar=p.payload(p.O/'before.o',GETTER);b,br=p.payload(selected,GETTER);assert ar==br and len(a)==len(b)==272
 want=bytearray(a);w=struct.unpack_from('>I',want,64)[0];assert w&65535==0;struct.pack_into('>I',want,64,w+48);assert bytes(want)==b
 assert same_functions(p.O/'before.o',selected,{p.FN,GETTER})==6
 aa,bb=alloc_pools(p.O/'before.o'),alloc_pools(selected)
 assert {k:v for k,v in aa.items() if k!='.rodata'}=={k:v for k,v in bb.items() if k!='.rodata'}
 before=BASE_GUARDS.read_bytes();reader=csv.DictReader(io.StringIO(before.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
 rows=[]
 for item in [(7,0x1020009c,0x1020009d),(9,0x1020009a,0x1020009b),(66,0x15600061,0x15600062),(140,0x15800017,0x15800018),(148,0x03e00008,0xac59000c),(149,0xac59000c,0x03e00008)]:
  i,a,b=item;rows.append(dict(filename=OWNER,function=p.FN,offset=hex(i*4),expected=hex(a),replacement=hex(b),expected_relocations='-',replacement_relocations='-',note='Restore proved return store/JR/NOP packet and mapped branch targets',insert_after='0x00000000' if i==149 else '',insert_after_relocations='',omit='false'))
 stream=io.StringIO(newline='');csv.DictWriter(stream,fields,lineterminator='\r\n' if b'\r\n' in before else '\n').writerows(rows);GUARDS.write_bytes(before+stream.getvalue().encode())
 results=[]
 for kind in ('generated','generic'):
  base=assemble(emit(kind,p.O/'before.o',guards=BASE_GUARDS,rodata='jtbl_8009D9A0'),'before-'+kind);assert base.read_bytes()==(p.B/'conker/build/src/game/generated_B21B0.c.o').read_bytes()
  reftext=emit(kind,p.O/'before.o',{p.FN:p.O/'original-target.o'},guards=BASE_GUARDS,rodata='jtbl_8009D9A0');reference=assemble(rebase_reference_getter(reftext),'original-substitution-'+kind)
  candidate=assemble(emit(kind,selected),'selected-'+kind);assert candidate.read_bytes()==reference.read_bytes()
  assert p.payload(candidate,p.FN)==(truth,tr) and p.normalized_pools(base)==p.normalized_pools(candidate)
  assert same_functions(base,candidate,{p.FN,GETTER})==6 and p.payload(candidate,GETTER)==p.payload(reference,GETTER)
  results.append(candidate)
 assert results[0].read_bytes()==results[1].read_bytes()
 report=dict(function=p.FN,source_sha256=p.sha(source),raw_object_sha256=p.sha(selected),padded_object_sha256=p.sha(results[0]),guards_SHA256=p.sha(GUARDS),relation=relation,raw_byte_exact=False,guard_rows_added=6,insertions=1,omissions=0,whole_owner_functions=8,six_other_raw_neighbors_fixed=True,matched_getter_rebase_explicitly_audited=True,shared_pool_before_bytes=32,shared_pool_after_bytes=80,getter_pool_delta=48,all19_R32_targets_validated=True,non_rodata_allocatable_sections_fixed=True,both_complete_padders_equal=True,independent_original_reference_with_exact_getter_rebase_equal=True,source_installed=False,matching_credit=0)
 (p.O/'objects-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
