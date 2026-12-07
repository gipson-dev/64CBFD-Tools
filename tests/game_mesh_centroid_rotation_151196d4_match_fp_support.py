"""Explicit COP1 register-use decoder for the bounded ABI proof."""
def fp_rw(w):
    op,rs,rt,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
    reads=set();writes=set()
    if op in(49,53):writes={rt}|({rt+1}if op==53 else set())
    elif op in(57,61):reads={rt}|({rt+1}if op==61 else set())
    elif op==17:
        if rs==0:reads={fs}
        elif rs==4:writes={fs}
        elif rs in(2,6,8):pass
        else:
            assert rs in(16,17,20,21),hex(w);wide=rs in(17,21);source={fs}|({fs+1}if wide else set())
            if fn>=48:reads=source|{rt}|({rt+1}if wide else set())
            elif fn in(0,1,2,3):reads=source|{rt}|({rt+1}if wide else set());writes={fd}|({fd+1}if wide else set())
            else:
                assert fn in(4,5,6,7,8,9,10,11,12,13,14,15,32,33,36,37),hex(w)
                reads=source;destwide=fn in(8,9,10,11,33,37)or wide and fn in(4,5,6,7);writes={fd}|({fd+1}if destwide else set())
    return reads,writes
