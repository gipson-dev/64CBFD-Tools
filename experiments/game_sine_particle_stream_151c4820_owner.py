import csv,io,json,re,struct,sys
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
OWNER='generated_1EF500';ASM=p.B/'conker/asm/1EF500.s';GUARDS=p.B/'conker/retail_word_patches.us.csv'
def assemble(text,label):
 path=p.O/(label+'.s');obj=path.with_suffix('.o');assert not path.exists()and not obj.exists();path.write_text(text)
 q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
 (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr[-1200:];return obj

def retained():
 full=ASM.read_text();result={}
 for name in re.findall(r'#pragma GLOBAL_ASM\("[^\"]*/(\w+)\.s"\)',(p.O/'selected-source.c').read_text()):
  a=full.index('glabel '+name+'\n');b=full.index('endlabel '+name,a)+len('endlabel '+name)
  text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+full[a:b]+'\n';text=text.replace('endlabel '+name,'.size '+name+',.-'+name)
  obj=p.O/('retained-'+name+'.o')
  if not obj.exists():obj=assemble(text,'retained-'+name)
  result[name]=obj
 return result

def generic_layout():
 rows=list(csv.DictReader(io.StringIO((p.B/'conker/retail_layout.us.txt').read_text())));start,end,_,_=pg.parse_retail_slice(ASM)
 owned=[r for r in rows if r['filename']==OWNER];assert int(owned[0]['address'],0)==start
 path=p.O/'generic-original-owner-layout.csv';base=(p.B/'conker/retail_layout.us.txt').read_bytes();last=owned[-1]
 if int(last['end'],0)!=end:
  assert int(last['address'],0)<end<int(last['end'],0)
  old=','.join(last.values()).encode();assert base.count(old)==1;base=base.replace(old,old.rsplit(b',',1)[0]+f',0x{end:X}'.encode())
 if path.exists():assert path.read_bytes()==base
 else:path.write_bytes(base)
 return path

def emit(kind,obj,override=None):
 kwargs=dict(word_patches_path=GUARDS,function_objects=dict(retained(),**(override or{})))
 if kind=='generated':return pg.emit_padded_assembly(obj,ASM,filename=OWNER,**kwargs)
 return restore_labels(pc.emit_padded_assembly(obj,generic_layout(),OWNER,**kwargs),ASM)

def function_object(raw,refs,label):
 text='.include "macro.inc"\n.set noreorder\n.text\n.globl '+p.FN+'\n.type '+p.FN+', @function\n'+p.FN+':\n'
 for i,(word,)in enumerate(struct.iter_unpack('>I',raw)):
  for kind,name in refs.get(4*i,[]):text+=f'.reloc ., {kind}, {name}\n'
  text+=f'.word 0x{word:08X}\n'
 return assemble(text+'.size '+p.FN+',.-'+p.FN+'\n',label)
