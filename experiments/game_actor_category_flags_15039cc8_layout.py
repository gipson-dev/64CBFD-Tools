"""Compare every preexisting actor field through IDO and native SDK32 constants."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_category_flags_15039cc8_compile import compile_actual
def names(source):
 source=re.sub(r'/\*[\s\S]*?\*/|//[^\n]*','',source);a=source.index('struct struct127 {')+len('struct struct127 {');depth=1;start=a;result=[]
 for i in range(a,len(source)):
  if source[i]=='{':depth+=1
  elif source[i]=='}':
   depth-=1
   if depth==0:break
  elif source[i]==';'and depth==1:
   decl=source[start:i].strip();m=re.search(r'([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*$',decl);assert m,decl;result.append(m[1]);start=i+1
 assert len(set(result))==len(result);return result
def array(obj):
 b=obj.read_bytes();assert b[:5]==b'\x7fELF\x01';e='>'if b[5]==2 else'<';h=struct.unpack_from(e+'16sHHIIIIIHHHHHH',b);ss=[struct.unpack_from(e+'10I',b,h[6]+i*h[11])for i in range(h[12])]
 for sh in ss:
  if sh[1]!=2:continue
  st=ss[sh[6]];strings=b[st[4]:st[4]+st[5]]
  for off in range(sh[4],sh[4]+sh[5],16):
   n,v,size,info,other,index=struct.unpack_from(e+'IIIBBH',b,off)
   if strings[n:].split(b'\0',1)[0]!=b'layout_values':continue
   section=ss[index];data=b[section[4]+v:section[4]+v+size];return list(struct.unpack(e+str(size//4)+'I',data))
 raise AssertionError('Missing layout witness')
def main():
 target_packet.prepare()
 old=(O/'baseline/conker/include/structs.h').read_text();fields=names(old);expr=['sizeof(struct127)']
 for name in fields:
  expr.append('(unsigned)&(((struct127*)0)->'+name+')')
  if name!='pad320':expr.append('sizeof(((struct127*)0)->'+name+')')
 body='#include <ultra64.h>\n#include "structs.h"\nconst unsigned layout_values[]={\n'+',\n'.join(expr)+'\n};\n';results={}
 for phase,header in [('before',O/'baseline/conker/include/structs.h'),('after',O/'proposed-structs.h')]:
  where=O/('witness-'+phase);where.mkdir(exist_ok=True);(where/'structs.h').write_bytes(header.read_bytes());source=where/'witness.c';source.write_text(body)
  obj=compile_actual(source,'witness-'+phase);results['IDO-'+phase]=array(obj)
  obj=where/'native.o';args=['gcc','-m32','-O0','-std=gnu11','-ffreestanding','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I',str(where),'-I','conker/include','-I','conker/include/2.0L','-c',str(source),'-o',str(obj)];q=subprocess.run(args,cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;results['native-'+phase]=array(obj)
 assert all(v==results['IDO-before']for v in results.values())and results['IDO-before'][0]==812
 q=dict(preexisting_fields=len(fields),all_preexisting_field_offsets_and_nonpadding_extents_preserved=True,actor_size=812,IDO_and_native_SDK32_witnesses_equal=True,constant_values_compared=len(expr),refined_padding_extent='pad320 12 to4; pointer at0x324 and four-byte tail at0x328',source_installed=target_packet.installed(),matching_credit=0)
 (O/'layout-witness.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
