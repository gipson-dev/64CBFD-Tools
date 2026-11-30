from tools.experiments import game_surface_effect_spawn_151cf898_packet as target_packet
"""Actual mixed-ASM caller recipe, before/typed proposal, every object byte."""
import json,re,shlex,subprocess
from tools.experiments import game_surface_effect_spawn_151cf898_compile as m
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R;C=m.C
def main():
 target_packet.prepare()
 logs={};objects={};commands={}
 for label,source in(('before',O/'before-caller.c'),('typed',O/'qualified-caller.c')):
  where=O/('caller-'+label+'-make');target=where/'src/game/generated_DC6B0.c.o';target.parent.mkdir(parents=True,exist_ok=True)
  p=subprocess.run(['make','-f',str(O/'qualified-Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
  recipe=[shlex.split(s)for s in p.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(recipe)==5,recipe
  recipe=[[str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in row]for row in recipe]
  recipe=[[source.relative_to(C).as_posix()if x=='src/game/generated_DC6B0.c'else x for x in step]for step in recipe];mk=O/('caller-'+label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join('>'if x=='>'else shlex.quote(x)for x in step)+'\n'for step in recipe))
  p=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/('caller-'+label+'-Make.log')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr;objects[label]=target;logs[label]=p.stderr;commands[label]=recipe
  assert target.read_bytes()==(O/'before-caller.o').read_bytes(),('Caller padded object changed',label)
 assert objects['before'].read_bytes()==objects['typed'].read_bytes()
 a,b=[p.with_suffix('.o.compact')for p in objects.values()];assert m.parse_object(a)==m.parse_object(b)and m.normalized_pools(a)==m.normalized_pools(b)
 sa,sb=sections(a),sections(b);assert sa.keys()==sb.keys()and{n for n in sa if sa[n]!=sb[n]}=={'.mdebug'}
 assert len(sa['.mdebug'][1])==len(sb['.mdebug'][1])>0
 debug=dict(section='.mdebug',bytes=len(sa['.mdebug'][1]),changed_bytes=sum(x!=y for x,y in zip(sa['.mdebug'][1],sb['.mdebug'][1])),before_SHA256=m.hashlib.sha256(sa['.mdebug'][1]).hexdigest(),after_SHA256=m.hashlib.sha256(sb['.mdebug'][1]).hexdigest(),temporary_debug_only=True,not_linked=True)
 (O/'replay-caller-debug-observation.json').write_text(json.dumps(debug,indent=2)+'\n')
 debug=dict(section='.mdebug',bytes=len(sa['.mdebug'][1]),temporary_debug_only=True,not_linked=True,per_run_fingerprints_recorded='replay-caller-debug-observation.json')
 normalize=lambda s:re.sub(r'(cfe: Warning [0-9]+: )[^,\n]+, line [0-9]+:',r'\1<source>:',s)
 assert normalize(logs['before'])==normalize(logs['typed'])
 q=dict(actual_Make_commands_per_stream=5,typed_declaration_and_one_cast=True,raw_all_non_debug_sections_equal=True,raw_debug_section_audit=debug,all_raw_functions_bindings_pools_equal=True,padded_every_byte_equal_baseline=True,padded_SHA256=m.sha(objects['typed']),original_diagnostics_retained=True,commands=commands,source_installed=target_packet.installed(),matching_credit=0);(O/'replay-caller-build.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='commands'}),flush=True);return q
if __name__=='__main__':main()
