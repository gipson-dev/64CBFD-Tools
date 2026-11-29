"""Discover exact named serialization deltas before declaring a prediction."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import collections,hashlib,json,shutil,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
def link(label,owner):
 text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_3FC60.c.o';assert text.count(old)==1;text=text.replace(old,owner.relative_to(C).as_posix());script=O/(label+'.ld');elf=O/(label+'.elf');script.write_text(text)
 args=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
 q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-link.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return elf,args
def main():
 target_packet.prepare()
 assert json.loads((O/'replay-owner.json').read_bytes())['independent_original_ASM_reference_equal']
 p=O/'replay-independent-original-owner/src/game/generated_3FC60.c.o';p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(O/'replay-independent-original-owner.o',p)
 with ThreadPoolExecutor(max_workers=2)as pool:
  futures=[pool.submit(link,'replay-reference-image',p),pool.submit(link,'replay-proposed-image',O/'replay-qualified-make/src/game/generated_3FC60.c.o')];results=[f.result()for f in futures]
 assert results[0][0].read_bytes()==results[1][0].read_bytes()
 before=(B/'conker/build/conker.us.elf').read_bytes();after=results[1][0].read_bytes();assert len(before)==len(after)
 oldsec,newsec=sections(B/'conker/build/conker.us.elf'),sections(results[1][0]);changed=[n for n in oldsec if oldsec[n]!=newsec[n]];assert set(oldsec)==set(newsec)and set(changed)<={'.game','.symtab','.strtab'}
 old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]=='func_150127B0'
 a=symbol_rows(before);b=symbol_rows(after);assert len(a)==len(b)
 symbols=[dict(slot=i,old=x[1],new=y[1],old_fields=x[2],new_fields=y[2])for i,(x,y)in enumerate(zip(a,b))if x[1]!=y[1]]
 oldstrings=oldsec['.strtab'][1].split(b'\0');newstrings=newsec['.strtab'][1].split(b'\0');assert collections.Counter(oldstrings)==collections.Counter(newstrings)
 strings=[dict(slot=i,old=x.decode(),new=y.decode())for i,(x,y)in enumerate(zip(oldstrings,newstrings))if x!=y]
 q=dict(independent_original_ASM_link_equal=True,old_target=removed,new_target=added,changed_sections=changed,symbol_name_slots=symbols,string_name_slots=strings,strict_prediction_pending=True,links=[dict(path=str(p),command=args)for p,args in results],source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-image-serialization-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('links',)}),flush=True)
if __name__=='__main__':main()
