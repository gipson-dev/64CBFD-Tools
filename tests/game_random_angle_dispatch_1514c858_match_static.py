"""Report complete original CFGs and exact formal homes before candidate work."""
from tools.tests.game_random_angle_dispatch_1514c858_match_interfaces import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import SAVED,rw
from tools.tests.game_mesh_centroid_rotation_151196d4_match_fp_support import fp_rw
VOLATILE={1,2,3,*range(4,16),24,25,31};CALLBACK=0x19010000;RNG=0x150ada20;SINE=0x151423d8
def fp_liveness(cfg,contracts):
    live={n:set()for n in cfg.edges};changed=True;passes=0
    while changed:
        changed=False;passes+=1;assert passes<1000
        for n,nexts in reversed(list(cfg.edges.items())):
            k,i,*_=n;use,defs=fp_rw(cfg.words[i])if k in('i','d')else contracts[cfg.calls[i]['target']]if k=='c'else(set(),set())
            new=use|(set().union(*(live[v]for v in nexts))-defs)
            if new!=live[n]:live[n]=new;changed=True
    return live,passes
def main():
    assert json.loads((O/'interfaces-v3.json').read_bytes())['passed']and not(O/'static-v4.json').exists()
    root=CFG(struct.unpack('>135I',(O/'original-target.bin').read_bytes()),ENTRY)
    assert set(root.calls)=={24,27,65,76,79,108};root.calls[108]['target']=CALLBACK
    gp={t:dict(reads=sorted(SAVED|a|{29,31}),writes=sorted(VOLATILE))for t,a in{SINE:{4},RNG:set(),CALLBACK:{4,5,6,7}}.items()}
    s=root.incoming_summary(gp);assert set(s['reads'])-set(SAVED)-{31}=={6,7},s
    fl,_=fp_liveness(root,{SINE:(set(),{0}),RNG:(set(),set()),CALLBACK:(set(),set())});assert fl[root.start]&set(range(20))=={12,14}
    parents=[]
    for name,entry,count,site in(('func_150B2740',0x150b2740,477,149),('func_150B3AB0',0x150b3ab0,87,58)):
        ws=struct.unpack('>'+str(count)+'I',(O/'interfaces-v3'/(name+'.bin')).read_bytes());cfg=CFG(ws,entry)
        assert cfg.calls[site]['target']==ENTRY
        parents.append(dict(function=name,entry=hex(entry),words=count,frame=65536-(ws[0]&65535),root_site_index=site,
                            calls=[dict(index=i,target=hex(v['target'])if v['target']is not None else None)for i,v in cfg.calls.items()],
                            immediately_after_root=[hex(w)for w in ws[site+2:site+7]],states=len(cfg.edges)))
    q=dict(passed=True,inventory_only=True,root_GP_formals=[6,7],root_FP_formals=[12,14],root_stack_words=9,root_argument_words=13,
           incoming_parameter_homes=json.loads((O/'interfaces-v3.json').read_bytes())['original_incoming_stack_reads'],
           root_saved_FP_registers_restored=True,parents=parents,full_parent_liveness_still_pending=True,callback_angle_word_width_still_pending=True,
           source_installed=False,next_candidate_compiled=False,matching_credit=0)
    (O/'static-v4.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
