"""Fresh bounded replay of the sealed qualification script."""
def main():
    """Verify the frozen owner through its actual focused production Make recipe."""
    import json,shlex,shutil
    from tools.experiments import game_directional_menu_records_150b7220_match as p
    O=p.O;R=p.R;C=p.C;B=p.B
    build=O/'actual-before-make';target=build/'src/game/generated_E4070.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    copy=O/'actual-before-source.c';copy.write_bytes((B/p.SRC).read_bytes())
    q=p.subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True,check=True)
    commands=[shlex.split(s) for s in q.stdout.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    cc=next(c for c in commands if c[0]=='../ido/ido5.3_recomp/cc');assert all(f in cc for f in ('-O2','-g3','-Wo,-loopunroll,0','-mips2','-o32'))
    assert any('jtbl_8009FD00_game' in v for row in commands for v in row)
    commands=[[(copy.relative_to(C).as_posix() if v=='src/game/generated_E4070.c' else (B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else v) for v in row] for row in commands]
    (O/'actual-before-commands.json').write_bytes((json.dumps(commands,indent=2)+'\n').encode())
    mk=O/'actual-before.mk';mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands)).encode())
    q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True)
    (O/'actual-before-Make.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(q.stdout+q.stderr)[-3000:]
    frozen=B/'conker/build/src/game/generated_E4070.c.o';assert target.read_bytes()==frozen.read_bytes()
    raw=p.Path(str(target)+'.compact');assert p.same_functions(O/'before.o',raw,set())==21 and p.normalized_pools(O/'before.o')==p.normalized_pools(raw)
    shutil.copyfile(raw,O/'actual-before-raw.o')
    out=dict(function=p.FN,actual_Make_stages=len(commands),profile=['-O2','-g3','-Wo,-loopunroll,0','-mips2','-o32'],retained_pool='jtbl_8009FD00_game',all21_raw_functions_and_pools_equal_helper=True,complete_padded_object_equal_baseline=True,padded_sha256=p.sha(target),source_installed=False,matching_credit=0)
    (O/'baseline-Make.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)

if __name__=="__main__":main()
