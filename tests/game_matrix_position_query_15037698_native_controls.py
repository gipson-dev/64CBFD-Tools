"""Effective errors against the selected addressable-index SDK32 body."""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
def main():
    label='selected';suffix='-public';report=json.loads((O/(label+'-native'+suffix+'.json')).read_bytes());work=O/('native-'+label+suffix);body=(work/'candidate.c').read_text();base=report['profiles'][1]['command'];assert base[base.index('-O2')]=='-O2';temp=Path(tempfile.mkdtemp(prefix='cbfd-n236-controls-'));rows=[]
    actor='actorIndexAddress'if 'actorIndexAddress'in body else'actorSlot'
    for name,old,new in [('upper-inclusive','work[0] < limit','work[0] <= limit'),('lower-inclusive','-limit < work[0]','-limit <= work[0]'),('wrong-matrix-flag','basis[3][3] = 1.0f;','basis[3][3] = 0.0f;'),('wrong-mode',', mode);',', mode ^ 1);'),('wrong-output','output[2] = z;','output[2] = y;'),('wrong-actor','[(u32)*'+actor+']','[0]')]:
        assert old in body;src=work/(name+'.c');assert not src.exists();src.write_text(body.replace(old,new));exe=work/name;cmd=[str(src)if x==str(work/'candidate.c')else str(exe)if x==str(work/'O2')else x for x in base]
        q=subprocess.run(cmd,capture_output=True,text=True);(work/(name+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=temp/name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(exe)==p.sha(dst);q=subprocess.run([str(dst)],capture_output=True,text=True);(work/(name+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==42,(name,q.returncode,q.stderr)
        rows.append(dict(control=name,rejected=True,observed_exit=q.returncode,command=cmd))
    out=dict(candidate=label,effective_controls=len(rows),controls=rows,source_installed=False,matching_credit=0);(O/(label+'-native-controls'+suffix+'.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(effective_controls=len(rows),all_rejected=True)),flush=True)

if __name__=='__main__':main()
