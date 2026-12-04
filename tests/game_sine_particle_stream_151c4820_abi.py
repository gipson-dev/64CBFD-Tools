"""Canonical callback/layout checks and original 27-word callee ABI projection."""
import json,re,struct
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 base='#include <ultra64.h>\n#include "functions.h"\n#include "variables.h"\n'+p.DECLS+'void func_151C4820(struct260*);\n'
 pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(struct260)==36','sizeof(vertex)==12','(u32)&((vertex*)0)->x==0','(u32)&((vertex*)0)->y==4','(u32)&((vertex*)0)->z==8','(u32)&((struct260*)0)->unk11==17','sizeof(f32[17])==68']
 positive=base+'void(*volatile callback)(struct260*)=func_151C4820;\nvoid checked(struct260*r){void(*table)(struct260*)=D_8008A4E8[43];callback(r);table(r);}\nvoid pins(void){'+''.join('switch(0){case 0:case (('+s+')?1:0):break;}\n'for s in pins)+'}\n'
 cases={'positive':positive,'bad-layout':positive.replace('sizeof(struct260)==36','sizeof(struct260)==40'),'bad-return':base+'s32 func_151C4820(struct260*r){return 0;}','bad-parameter':base+'void func_151C4820(struct37*r){}','bad-arity':base+'void test(struct260*r){func_151C4820(r,0);}'}
 cc=next(v for v in json.loads((p.O/'actual-before-commands.json').read_bytes())if v[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
 for compiler,cmd,cwd in [('ido',cc,p.R/'conker'),('native',native_command('-O2')+['-c'],p.R)]:
  for name,source in cases.items():
   path=p.O/('ABI2-'+compiler+'-'+name+'.c');obj=path.with_suffix('.o');assert not obj.exists();path.write_bytes(source.encode());q=p.subprocess.run(cmd+['-o',str(obj.relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/('ABI2-'+compiler+'-'+name+'.log')).write_bytes((q.stdout+q.stderr).encode());assert (q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr[-1000:]);results.append(dict(compiler=compiler,case=name,exit=q.returncode))
 rom=p.R/'conker/conker.us.bin';fp=json.loads((p.B/'fingerprints.json').read_bytes())['inputs'];assert p.sha(rom)==fp['conker/conker.us.bin'];data=rom.read_bytes();full=(p.B/'conker/asm/1EF500.s').read_text();a=full.index('glabel func_151C229C\n');b=full.index('endlabel func_151C229C',a);text=full[a:b];words=[int(w,16)for w in re.findall(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]+)\s+\*/',text)];assert len(words)==294 and struct.pack('>294I',*words)==data[0x1EF74C:0x1EF74C+1176]
 expected={0:{(35,0)},1:{(35,0)},2:{(35,0)},3:{(35,0)},4:{(36,3)},5:{(35,0)},6:{(49,0)},7:{(49,0)},8:{(49,0)},9:{(49,0)},10:{(49,0)},11:{(36,3)},12:{(35,0)},13:{(36,3)},14:{(36,3)},15:{(36,3)},16:{(36,3)},17:{(36,3)},18:{(36,3)},19:{(32,3)},20:{(35,0)},21:{(49,0),(35,0)},22:{(36,3)},23:{(32,3)},24:{(35,0)},25:{(36,3)},26:{(35,0)}};loads={}
 for w in words:
  op=w>>26;rs=(w>>21)&31;at=w&65535
  if rs==29 and op in(32,35,36,49)and 0x1A0<=at<0x20C:loads.setdefault((at-0x1A0)//4,set()).add((op,at%4))
 assert loads==expected,(loads,expected)
 # The pointer-valued shared allocator interface and ignored caller return are
 # the supported projection. No recovered full C body for this factory is claimed.
 assert 'void *func_1513D2F0('in(p.B/'conker/include/functions.h').read_text()
 rng=[]
 for fn,offset,count in [('func_150ADA20',0xdaed0,18),('func_150ADA68',0xdaf18,25)]:
  path='conker/asm/nonmatchings/game_DAE50/'+fn+'.s';assert p.sha(p.R/path)==fp[path];text=(p.R/path).read_text();ws=[int(w,16)for w in re.findall(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]+)\s+\*/',text)];assert len(ws)==count and struct.pack('>'+str(count)+'I',*ws)==data[offset:offset+4*count];writes=[w for w in ws if w>>26 in(40,41,42,43,44,45,46,56,57,60,61,63)];assert writes==[0xfc2485b0]and'%lo(D_800885B0)($at)'in text and not any(w>>26==3 or w>>26==0 and w&63==9 for w in ws);rng.append(dict(function=fn,words=count,source_sha256=fp[path],only_memory_write='64-bit D_800885B0 seed',no_input_or_callback_pointer_reads=True,matching_credit=0))
 report=dict(function=p.FN,canonical_shared_callback_headers_used=True,SDK_layout_pins=len(pins),IDO_and_native32_checks=True,effective_rejects=8,results=results,original_factory_words_verified=294,all27_parameter_load_widths_and_stack_lanes_verified=True,factory_pointer_return_ignored=True,complete_factory_C_reconstruction_not_claimed=True,unchanged_handwritten_RNG_footprints_freshly_verified=rng,shared_headers_unchanged=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'ABI-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
