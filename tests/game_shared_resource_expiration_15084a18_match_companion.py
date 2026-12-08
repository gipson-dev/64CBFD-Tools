"""Qualify the caller's void declaration in its actual complete owner recipe."""
from tools.experiments.game_shared_resource_expiration_15084a18_match import *
def main():
    dest=O/'companion-v24.json';assert not dest.exists() and json.loads((O/'interfaces-v23.json').read_bytes())['passed']
    source='src/game_45B80.c';before=B/('conker/'+source);text=before.read_text();needle='s32 func_15084A18(void);';assert text.count(needle)==1
    selected=O/'companion-void-v24.c';assert not selected.exists();selected.write_text(text.replace(needle,'void func_15084A18(void);'))
    ns=dict(globals(),SOURCE=source,OWNER='game_45B80',FN='func_1501878C')
    for name in('commands','compile_actual'):
        node=next(n for n in ast.parse(accepted).body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.get_source_segment(accepted,node),'<qualified-companion-recipe-'+name+'>','exec'),ns)
    objects=[];stages=[]
    for label,path in(('companion-before-v24',before),('companion-void-v24',selected)):
        raw=ns['compile_actual'](path,label);copy=O/(label+'-owner.o');assert not copy.exists();copy.write_bytes(raw.read_bytes())
        rows=json.loads((O/(label+'-commands.json')).read_bytes())['expanded_frozen_recipe'];stages.append(len(rows))
        for row in rows[-2:]:
            q=subprocess.run(row,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
        padded=O/(label+'-padded.o');assert not padded.exists();padded.write_bytes((C/rows[-1][rows[-1].index('-o')+1]).read_bytes());objects.append((copy,padded))
    gold=B/('conker/build/'+source+'.o');assert objects[0][1].read_bytes()==objects[1][1].read_bytes()==gold.read_bytes()
    count=same_functions(objects[0][0],objects[1][0]);assert normalized_pools(objects[0][0])==normalized_pools(objects[1][0]) and normalized_pools(gold)==normalized_pools(objects[1][1])
    report=dict(passed=True,source='conker/'+source,void_prototype_repair_qualified=True,full_before_and_after_padded_objects_identical_to_frozen=True,all_raw_functions_identical=count,
        all_raw_and_padded_pools_fixed=True,actual_Make_stages=stages,compiler_invocations=2,one_before_and_one_after=True,padded_owner_SHA256=sha(gold),selected_source_SHA256=sha(selected),
        installed_source=False,matching_credit=0,whole_image_and_production_still_pending=True,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
