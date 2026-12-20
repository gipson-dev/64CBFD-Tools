
HudModelState D_800D24C8[1];
/* Link the asset output and player halfword to their real parent fields. */
asm(".globl D_800D2558\n.set D_800D2558,D_800D24C8+144");
u8 D_800CC2D0[256] __attribute__((aligned(4)));
asm(".globl D_800CC382\n.set D_800CC382,D_800CC2D0+178");
u8 D_800BE9C0;
s32 D_800BE9E4;
f32 D_8009DD28=.02f,D_8009DD2C=3.2f,D_8009DD30=.2f,D_8009DD34=.2f,D_8009DD38=.6f,D_8009DD3C=.2f;
u16 D_8009025A=0x791,D_80090262=0x79A,D_80090266=0x796,D_8009026E=0xE41,D_80090272=0xE49;
static Vtx mesh[256],copy[256];
static HudShape base[256],target[256];
static u8 trace[5000000];
static int n,len;
static void byte(u8 v) {trace[len++]=v;}
static void half(u16 v) {byte(v>>8);byte(v);}
static void word(u32 v) {half(v>>16);half(v);}
static void single(f32 v) {union {f32 f;u32 i;} t;t.f=v;word(t.i);}
static void zero(void *p,int size) {for(int k=0;k<size;k++) ((u8*)p)[k]=0;}
s32 func_150ADA20(void) {byte(0);return 0xD1;}
f32 fabsf(f32 x){return x<0?-x:x;}
s32 func_1502FE10(s32 id,u8 **records,u8 *count,u8 **src,u8 **transform,u8 **extra,u32 *size) {
    if(id!=185)__builtin_trap();
    byte(1);*records=(u8 *)&mesh[n];*count=1;*src=(u8 *)mesh;*transform=*extra=0;*size=0;
    return 1;
}
void *allocate_memory(s32 size,s32 a,s32 b,s32 c) {
    if(size!=n*(b?16:10)||a!=1||c||(b!=0&&b!=2))__builtin_trap();
    byte(2);return b?(void*)copy:(void*)base;
}
void bcopy(const void *src,void *dst,int size){
    if(src!=mesh||dst!=copy||size!=16*n)__builtin_trap();
    byte(3);for(int k=0;k<n;k++)copy[k]=mesh[k];
}
/* Keep the resource loader opaque to the caller across the link-time alias. */
__attribute__((noinline,noipa)) u32 func_1502B7F0(void **output,u32 depth,...) {
    if((void*)output!=(void*)&D_800D24C8[0].shape[1]||depth!=2)__builtin_trap();
    byte(4);*output=target;return 1;
}
static void emit(Vtx *v) {
    for(int j=0;j<256;j++){
        for(int k=0;k<3;k++)half(v[j].v.ob[k]);
        half(v[j].v.flag);half(v[j].v.tc[0]);half(v[j].v.tc[1]);
        for(int k=0;k<4;k++)byte(v[j].v.cn[k]);
    }
}
void _start(void) {
    for(unsigned row=0;row<sizeof(rows)/sizeof(rows[0]);row++){
        const f32 *p=rows[row];
        HudModelState *s=D_800D24C8;
        zero(s,sizeof(*s));zero(mesh,sizeof(mesh));zero(copy,sizeof(copy));zero(base,sizeof(base));
        D_800CC382=p[0];D_800CC2D0[173]=p[1];D_800BE9C0=p[2];D_800BE9E4=p[5];n=p[6];
        for(int k=0;k<255;k++){
            Vtx *v=&mesh[k];
            v->v.ob[0]=k-80;v->v.ob[1]=50-k;v->v.ob[2]=k*2;
            v->v.flag=1;v->v.tc[0]=0x203;v->v.tc[1]=0x405;
            v->v.cn[0]=k;v->v.cn[1]=255-k;v->v.cn[2]=k^91;v->v.cn[3]=255;
            target[k].x=27-k;target[k].y=k-90;target[k].z=-2*k;
            if(p[3]){
                copy[k]=*v;
                base[k]=(HudShape){k-80,50-k,k*2,k,255-k,k^91,255};
            }
        }
        mesh[n].v.ob[0]=0x5678;mesh[n].v.ob[1]=0x1234;
        if(p[3]){
            s->displayList=(Gfx *)0x12345678;s->buffers[0]=mesh;s->buffers[1]=copy;
            s->shape[0]=base;s->shape[1]=target;s->vertexCount=n;
        }
        s->alpha=p[4]*255;s->delay=p[7];s->morph=p[8];s->morphSpeed=-.02f;
        s->angleX=-21;s->speedX=1;s->angleY=p[9];s->speedY=p[10];
        asm volatile("" ::: "memory");
        func_1509093C();
        asm volatile("" ::: "memory");
        word((u32)s->displayList);
        word(s->buffers[0]==mesh?0x10000:0);word(s->buffers[1]==copy?0x12000:0);
        word(s->shape[0]==base?0x14000:0);word(s->shape[1]==target?0x16000:0);
        single(s->morph);single(s->morphSpeed);single(s->target);
        single(s->angleX);single(s->speedX);single(s->angleY);single(s->speedY);
        for(int k=0;k<4;k++)half(s->resources[k]);
        half(s->delay);byte(s->alpha);byte(s->vertexCount);
        mesh[n].v.ob[0]=0x1234;mesh[n].v.ob[1]=0x5678;
        emit(mesh);emit(copy);
        for(int k=0;k<256;k++){
            half(base[k].x);half(base[k].y);half(base[k].z);
            byte(base[k].r);byte(base[k].g);byte(base[k].b);byte(base[k].a);
        }
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(trace),"d"(len):"memory");
    asm volatile("int $0x80"::"a"(1),"b"(written!=len));
    __builtin_unreachable();
}
