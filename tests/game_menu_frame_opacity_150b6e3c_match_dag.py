"""Retained integer DAG canonicalizer; operation semantics are unchanged."""
U=lambda v:v&0xFFFFFFFF
signed=lambda v:((v&0xFFFFFFFF)^0x80000000)-0x80000000
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if op=='SLLV':
            value,amount=args;amount=self.node('AND',amount,31);args=(value,amount)
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return U(sum(args))
            if op=='SUB':return U(args[0]-args[1])
            if op=='AND':return U(args[0]&args[1])
            if op=='OR':return U(args[0]|args[1])
            if op=='XOR':return U(args[0]^args[1])
            if op=='SX':return U(((args[1]&((1<<args[0])-1))^(1<<(args[0]-1)))-(1<<(args[0]-1)))
            if op=='SLL':return U(args[1]<<args[0])
            if op=='SRA':return U(signed(args[1])>>args[0])
            if op=='SLLV':return U(args[0]<<(args[1]&31))
        if op in('ADD','AND','OR'):
            flat=[];constant=0xFFFFFFFF if op=='AND'else 0
            for a in args:
                parts=self.nodes[a[1]][1:]if isinstance(a,tuple)and a[0]=='E'and self.nodes[a[1]][0]==op else(a,)
                for p in parts:
                    if isinstance(p,int):constant=U(constant+p)if op=='ADD'else constant&p if op=='AND'else constant|p
                    else:flat.append(p)
            if op=='AND'and constant==0:return 0
            if op!='ADD':flat=list(set(flat))
            if constant!=(0xFFFFFFFF if op=='AND'else 0):flat.append(constant)
            args=tuple(sorted(flat,key=repr))
            if not args:return 0xFFFFFFFF if op=='AND'else 0
            if len(args)==1:return args[0]
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
