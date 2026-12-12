"""Measure the actual complete actor object size/alignment for exact native wires."""
from tools.tests.game_script_query_1509e3dc_match_sdk import *
def main():
    dest=O/'actor-extent-v24.json';assert not dest.exists();text=preamble((O/'candidate-v13.c').read_text())+'\nstruct LeadingActor { u8 prefix; struct127 actor; };\nu8 actual_actor[sizeof(struct127)];\nu8 actual_alignment[sizeof(struct LeadingActor)-sizeof(struct127)];\n'
    cc=json.loads((O/'candidate-v13-commands.json').read_bytes())['executed_raw_stages'][0];out={}
    for label,flags,cwd in(('ido',cc[:cc.index('-o')],C),('native',native_command('-O2')+['-fno-builtin','-c'],R)):
        p=O/('extent-'+label+'-v24.c');obj=p.with_suffix('.o');p.write_text(text);rel=lambda p:Path(os.path.relpath(p,cwd)).as_posix();q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
        listing=subprocess.check_output(['nm','-S','--format=posix',str(obj)],text=True);rows={r[0]:int(r[3],16)for line in listing.splitlines()if len(r:=line.split())>=4 and r[0]in('actual_actor','actual_alignment')};assert len(rows)==2;out[label]=rows
    assert out['ido']==out['native'];row=dict(passed=True,actor_bytes=out['ido']['actual_actor'],actor_alignment=out['ido']['actual_alignment'],both_actual_ABIs_equal=True,source_installed=False,matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
