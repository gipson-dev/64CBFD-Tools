from tools.experiments import game_huffman_parents_151f8994_packet as target_packet
target_packet.prepare()
"""Private authentic assembly restoration: whole owner, both padders and rebases."""
from pathlib import Path
import hashlib,json,os,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.WORK;C=R/'conker';A=json.loads((O/'anchor.json').read_bytes());B=R/A['accepted_bank'];NAMES=tuple(t['function']for t in A['targets']);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
from tools.experiments import game_sequence_direction_1501fe68_match as make
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc

def pin():
 for n,d in A['inputs'].items():assert sha(R/n)==d,('Live input',n)
 assert sha(B/'fingerprints.json')==A['accepted_bank_fingerprint_SHA256']
 for n,d in A['commits'].items():assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R if n=='consumer'else R/'tools',text=True).strip()==d
 for t in A['targets']:assert sha(O/(t['function']+'.s'))==t['assembly_sha256']and sha(O/(t['function']+'.bin'))==t['body_sha256']

def asm(source,obj):
 p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);assert p.returncode==0,(p.stdout,p.stderr)


def main():
 target_packet.prepare()
 pin();anchors={n:v[1]for _,n,v,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};make.root=make.p.root=R
 import inspect
 source=inspect.getsource(make.actual_make)
 needle="parts=[replacements.get(a,a)for a in parts];"
 assert source.count(needle)==1
 source=source.replace(needle,needle+"parts=[str(target_packet.TOOLROOT/a[9:])if a.startswith('../tools/')else a for a in parts];")
 namespace=dict(make.actual_make.__globals__);namespace['target_packet']=target_packet
 exec(source,namespace);actual_make=namespace['actual_make']
 objects={};recipes={}
 for label,name in [('before','source-before.c'),('selected','source-private.c')]:
  d=O/(label+'-actual-Make');d.mkdir(exist_ok=True);(d/'proposed-guards.csv').write_bytes((O/'proposed-guards.csv').read_bytes());make.out=make.p.out=d
  targets,commands=actual_make({'game/generated_225D20':O/name});assert len(commands)==5
  objects[label]=targets['game/generated_225D20'];recipes[label]=commands
 raw=Path(str(objects['selected'])+'.compact');oldraw=Path(str(objects['before'])+'.compact');assert same_functions(oldraw,raw,NAMES)==4
 assert same_functions(objects['before'],objects['selected'],NAMES)==4
 assert objects['before'].read_bytes()==(R/'conker/build/src/game/generated_225D20.c.o').read_bytes(),'Original actual Make must reproduce the banked owner'
 assert normalized_pools(oldraw)==normalized_pools(raw)
 assert normalized_pools(objects['before'])==normalized_pools(objects['selected'])
 assert normalized_pools(raw)=={'.rodata':None,'.data':None}
 assert normalized_pools(objects['selected'])=={'.rodata':None,'.data':(b'',())}
 for t in A['targets']:
  data,refs=payload(raw,t['function']);assert len(data)==t['body_words']*4;assert struct.pack('>%dI'%(len(data)//4),*bound_blob(data,refs,anchors))==(O/(t['function']+'.bin')).read_bytes()
 texts={'generated':pg.emit_padded_assembly(raw,C/'asm/225D20.s',filename='generated_225D20',word_patches_path=O/'proposed-guards.csv'),'generic':pc.emit_padded_assembly(raw,C/'retail_layout.us.txt','generated_225D20',word_patches_path=O/'proposed-guards.csv')}
 programs={'actual-Make':objects['selected']}
 for label,text in texts.items():
  src=O/(label+'-padded.s');obj=O/(label+'-padded.o');src.write_text(text);asm(src,obj);assert same_functions(objects['selected'],obj)==6;programs[label]=obj
 original=O/'independent-original.s';original.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+''.join((O/(fn+'.s')).read_text()+'\n.size '+fn+',.-'+fn+'\n'for fn in NAMES));asm(original,O/'independent-original.o');programs['original-assembly']=O/'independent-original.o'
 links=0
 for i,(region,data)in enumerate([(0x15000000,0x800E0E20),(0x25000000,0x800E7FFC),(0x65000000,0x900E8000),(0x95000000,0xA00EFFF8)]):
  addresses={n:(v-0x15000000+region if 0x15000000<=v<0x15250000 else v)for n,v in anchors.items()};addresses.update(D_800E0E20=data,D_800E0E24=(data+4)&0xFFFFFFFF)
  reference={}
  for label,obj in programs.items():
   _,fs,_=pg.parse_object(obj);first=min(fs,key=lambda n:fs[n]['value']);base=addresses[first]-fs[first]['value'];ld=O/(f'rebase-{i}-{label}.ld');elf=ld.with_suffix('.elf');binpath=ld.with_suffix('.bin');ld.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%base)
   undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(obj)],text=True);names=[line.split()[-1]for line in undefined.splitlines()if line.strip()];assert all(n in addresses for n in names),names
   command=['mips-linux-gnu-ld','-m','elf32btsmip','-T',str(ld),'-e',first,*['--defsym=%s=0x%X'%(n,addresses[n])for n in names],'-o',str(elf),str(obj)]
   q=subprocess.run(command,capture_output=True,text=True);assert q.returncode==0,q.stderr;subprocess.run(['mips-linux-gnu-objcopy','-O','binary','-j','.text',str(elf),str(binpath)],check=True,capture_output=True);binary=binpath.read_bytes();linked={fn:binary[fs[fn]['value']:fs[fn]['value']+fs[fn]['size']]for fn in NAMES};links+=1
   if label=='original-assembly':
    assert linked==reference
    if i==0:assert linked=={fn:(O/(fn+'.bin')).read_bytes()for fn in NAMES}
   elif not reference:reference=linked
   else:assert reference==linked
 pin();report=dict(targets=A['targets'],actual_Make_stages_per_owner=5,actual_before_owner_identical=True,neighbors=4,owner_functions=6,padders=2,normal_and_generic_owners_equal=True,unchanged_pools=True,normal_profile_unchanged=True,guards_added=0,relocation_layouts=4,independent_GNU_links=links,source_installed=target_packet.installed(),matching_credit=0,qualification='Private object and rebase qualification only; no production or whole-image credit')
 (O/'owner.json').write_text(json.dumps(report,indent=2)+'\n');(O/'objects.json').write_text(json.dumps({k:str(v.relative_to(R))for k,v in objects.items()},indent=2)+'\n');print(json.dumps(report),flush=True)
 return report
if __name__=='__main__':main()
