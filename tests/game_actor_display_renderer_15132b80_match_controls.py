"""Reject meaningful semantic changes in the signed selector and late render reads."""
from tools.tests.game_actor_display_renderer_15132b80_match_model import *
def main():
    dest=O/'controls-v19.json';assert not dest.exists()and json.loads((O/'model-v18.json').read_bytes())['passed'];original=programs()[1]
    signed=next(i for i,w in enumerate(original)if w>>26==32 and w&65535==0x79)
    alpha=next(i for i,w in enumerate(original)if w>>26==36 and w&65535==0x70 and i>50)
    page=next(i for i,w in enumerate(original)if w>>26==36 and w&65535==0xE9C0)
    extra=next(i for i,w in enumerate(original)if w>>26==35 and w&65535==0x128)
    mutations={'wrong_visibility_gate':(9,original[9]^0x10000),'unsigned_callback_index':(signed,original[signed]^(4<<26)),'wrong_late_alpha':(alpha,original[alpha]+1),'omit_late_flags_reload':(68,0),'wrong_lighting_extra':(extra,original[extra]+4),'wrong_matrix_page_byte':(page,original[page]+1),'missing_resource_indirection':(144,0)}
    vectors=(Case(seed=7,selector=-128,page=255),Case(seed=8,alpha=255,selector=2,page=1,mode=15),Case(seed=9,selector=0,mode=4,flags=0x251000))
    rows=[]
    for name,(i,w)in mutations.items():
        body=list(original);body[i]=w;failed=[]
        for n,c in enumerate(vectors):
            try:check(body,c)
            except (AssertionError,KeyError)as e:failed.append(n)
        assert failed,('Ineffective semantic control',name);rows.append(dict(name=name,index=i,effective_vectors=failed))
    row=dict(passed=True,semantic_controls=len(rows),effective_failures=sum(len(r['effective_vectors'])for r in rows),rows=rows,source_changed=False,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
