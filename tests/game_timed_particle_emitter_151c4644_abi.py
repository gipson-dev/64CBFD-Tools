"""Canonical shared callback/factory declarations and actual RNG memory footprint."""
import json,re,struct
from tools.experiments import game_timed_particle_emitter_151c4644_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 base='#include <ultra64.h>\n#include "functions.h"\n#include "variables.h"\nvoid func_151C4644(struct260 *);\n'
 pins=['sizeof(void*)==4','sizeof(s16)==2','sizeof(u8)==1','sizeof(f32)==4','sizeof(s32)==4','sizeof(struct260)==36','(u32)&((struct260*)0)->unk11==17','(u32)&((struct260*)0)->unkD==13','(u32)&((struct260*)0)->unkE==14','sizeof(f32[17])==68']
 positive=base+'void (*volatile leaf)(struct260*)=func_151C4644;\nstruct260 *(*factory)(s16,s8,s8,s8,u8,u8,struct37*,u8,s32)=func_15149130;\nvoid checked(struct260*r){void(*table)(struct260*)=D_8008A4E8[42];leaf(r);table(r);}\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+s+')?1:0):break;}\n'for s in pins)+'}\n'
 cases={'positive':positive,'bad-layout':positive.replace('sizeof(struct260)==36','sizeof(struct260)==40'),'bad-return':base+'s32 func_151C4644(struct260*r){return 0;}\n','bad-parameter':base+'void func_151C4644(struct37*r){}\n','bad-arity':base+'void probe(struct260*r){func_151C4644(r,0);}\n'}
 C=p.R/'conker';cc=next(r for r in json.loads((p.O/'actual-before-commands.json').read_text())if r[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
 for compiler,cmd,cwd in [('ido',cc,C),('native',native_command('-O2')+['-c'],p.R)]:
  for name,source in cases.items():
   path=p.O/('ABI-'+compiler+'-'+name+'.c');obj=path.with_suffix('.o');assert not obj.exists();path.write_text(source)
   q=p.subprocess.run(cmd+['-o',str(obj.relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/('ABI-'+compiler+'-'+name+'.log')).write_text(q.stdout+q.stderr)
   assert (q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stderr[-1800:])
   if compiler=='native'and name=='positive':assert not q.stderr,q.stderr
   results.append(dict(compiler=compiler,case=name,exit=q.returncode))
 fp=json.loads((p.B/'fingerprints.json').read_text())['inputs'];rom=p.R/'conker/conker.us.bin';assert p.sha(rom)==fp['conker/conker.us.bin'];data=rom.read_bytes();helpers=[]
 for fn,offset in [('func_150ADA20',0xdaed0),('func_150ADA68',0xdaf18)]:
  name='conker/asm/nonmatchings/game_DAE50/'+fn+'.s';assert p.sha(p.R/name)==fp[name];text=(p.R/name).read_text();words=[int(w,16)for w in re.findall(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]+)\s+\*/',text)]
  assert struct.pack('>'+str(len(words))+'I',*words)==data[offset:offset+4*len(words)]
  writes=[w for w in words if w>>26 in (40,41,42,43,44,45,46,56,57,60,61,63)]
  assert writes==[0xfc2485b0]and '%lo(D_800885B0)($at)'in text and not any(w>>26==3 or w>>26==0 and w&63==9 for w in words)
  helpers.append(dict(function=fn,words=len(words),source_sha256=fp[name],only_memory_write='64-bit D_800885B0 seed',no_input_or_callback_pointer_reads=True,matching_credit=0))
 report=dict(function=p.FN,canonical_shared_headers_used=True,SDK_layout_pins=len(pins),IDO_and_native32_callback_and_factory_types_checked=True,effective_rejects=8,results=results,unchanged_handwritten_RNG_footprints=helpers,shared_headers_unchanged=True,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'ABI-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
