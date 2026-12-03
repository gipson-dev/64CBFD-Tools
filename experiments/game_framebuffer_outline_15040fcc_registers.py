"""Retained register read/write decoder; no inherited packet bindings."""
def effects(w):
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63;fd=w>>6&31
    gr=set();gw=set();fr=set();fw=set();fcc_read=False;fcc_write=False
    if not w:return gr,gw,fr,fw,fcc_read,fcc_write
    if op==0:
        if fn in (0,2,3):gr={rt};gw={rd}
        elif fn in (16,18):gw={rd}
        elif fn in (17,19):gr={rs}
        elif fn in (8,9):gr={rs};gw={rd} if fn==9 else set()
        elif fn in (24,25,26,27):gr={rs,rt}
        else:gr={rs,rt};gw={rd}
    elif op in (2,3):gw={31} if op==3 else set()
    elif op in (1,4,5,6,7,20,21,22,23):gr={rs,rt} if op in (4,5,20,21) else {rs}
    elif op==15:gw={rt}
    elif op==17:
        if rs==0:fr={rd};gw={rt}
        elif rs==2:gw={rt};fcc_read=rd==31
        elif rs==4:gr={rt};fw={rd}
        elif rs==6:gr={rt};fcc_write=rd==31
        elif rs==8:fcc_read=True
        else:
            assert rs in (16,17,20,21),(hex(w),rs)
            fr={rd,rt} if fn in (0,1,2,3) or fn>=48 else {rd}
            if fn>=48:fcc_write=True
            else:fw={fd}
    elif op in (49,53):gr={rs};fw={rt}
    elif op in (57,61):gr={rs};fr={rt}
    elif op in (40,41,42,43,46):gr={rs,rt}
    elif op in (32,33,34,35,36,37,38):gr={rs};gw={rt}
    else:assert op in (8,9,10,11,12,13,14),(hex(w),op);gr={rs};gw={rt}
    return gr,gw,fr,fw,fcc_read,fcc_write
