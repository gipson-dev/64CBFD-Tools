"""Whole-Make dry audit: only this owner's existing pool-binding option changes."""
from collections import Counter
import json,shlex
from tools.experiments import game_vertical_motion_1505a770_compile as q
def recipes(makefile,label):
    text=q.run(['make','-f',str(makefile),'-n','-B','-o','Makefile','build/conker.us.elf'],q.C,label+'-full-Make-plan.log')
    return [shlex.split(line) for line in text.replace('\\\n','').splitlines() if line and not line.startswith(('make:',"make["))]
def check(old,new):
    assert len(old)==len(new);changes=[]
    for a,b in zip(old,new):
        if a==b:continue
        assert a[:2]==['python3','../tools/pad_c_object.py'] and a[2]=='build/src/game_83300.c.o.compact'
        assert b==a+['--rodata-symbol','D_800994E0'];changes.append(a[2])
    assert changes==['build/src/game_83300.c.o.compact']
    compilers=lambda rows:Counter(tuple(r) for r in rows if r[0]=='../ido/ido5.3_recomp/cc')
    assert compilers(old)==compilers(new)
    return len(list(compilers(old).elements()))
def main():
    q.prepare();old=recipes(q.B/'conker/Makefile','before');new=recipes(q.O/'proposed-Makefile','proposed');count=check(old,new);controls=[]
    for label,index,mutate in [('unrelated-profile',next(i for i,r in enumerate(new) if r[0]=='../ido/ido5.3_recomp/cc'),lambda row:row+['-O1']),('wrong-literal-parent',next(i for i,r in enumerate(new) if '--rodata-symbol' in r and 'build/src/game_83300.c.o.compact' in r),lambda row:row[:-1]+['D_800994E4'])]:
        changed=[r[:] for r in new];changed[index]=mutate(changed[index])
        try:check(old,changed)
        except AssertionError:controls.append(label)
        else:raise AssertionError('Ineffective Make scope control')
    return q.report('Make-scope',dict(all_recipe_lines=len(old),all_compiler_invocations_unchanged=count,changed_padding_recipes=1,other_recipes_byte_equivalent=True,guards_unchanged=True,layout_unchanged=True,effective_controls=controls,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
