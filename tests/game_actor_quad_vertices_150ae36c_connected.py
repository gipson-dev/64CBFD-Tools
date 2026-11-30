from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
import itertools,json
from tools.tests import game_actor_quad_vertices_150ae36c_guest as g
O=g.O
def main():
    target_packet.prepare()
    words=g.streams();count=0;seen=set()
    for rm,pattern,fresh,success,view,mode in itertools.product(range(4),range(2),(0,1),(0,1),(0,3),(2,3,6,7)):
        c=g.Case(rm=rm,pattern=pattern,fresh=fresh,success=success,view=view,connected=mode);machines=[g.check(w,c)for w in words];assert all(g.q.state(m)==g.q.state(machines[0])for m in machines);count+=1;seen.update(machines[0].visits)
    q=dict(cases=count,executions=count*4,original_transform_words=40,transform_words_reached=len({p for p in seen if g.TRANSFORM<=p<g.TRANSFORM+160}),all_four_rounding_modes=True,independent_binary32_transform_reference=True,original_backend_and_copy_combinations=True,matrix_builder_remains_typed_opaque=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
