#include <ultra64.h>

/* Experimental title callback for mode 3. Kept outside the production build
 * while the two switch tables and compiler scheduling are being matched. */
extern s8 *D_8008FDD4, D_8008FE30, D_800E0C00[];
extern u8 D_8008FDA4, D_8008FD80, D_8008FD84, D_800E0B96, D_800C35EA;
extern u8 **D_800E0BD8;
extern s32 D_800BE9E4, D_800E0A90;
void func_1501D348(s32, s32, s32, s32, s32);
void func_151E530C(void);
extern s8 D_8008FDA8, D_8008FD70, D_8008FE44[], D_8008FDDC, D_8008FE40, D_8008FEF8;
extern s8 D_8008FE2C, D_800E0A96;
extern u8 D_800E0A94, D_800E0A95, D_8008FE34, D_8008FDE4;
extern s16 D_8008FEFC;
extern s32 *D_800DBFF0, D_800BE9F0, D_8008FE24;
extern f32 D_8008FE38, D_8008FE3C, D_8008FDE8;
extern OSContPad D_800BE918[];
extern u16 D_800BE930[];
void func_151EDF4C(void);
void func_15007778(void);
void func_151E7DC0(void);
void func_151E81EC(void);
void func_150076BC(s32);
void func_15007684(void);
void func_1500764C(void);
void func_1504332C(u8, u8, u8, u8);
void func_15042D94(s32, s32, u8, u8 *, ...);
void func_1000E7A0(u32, s32);
void func_151DF1BC(void);
s32 func_151DF574(void);
void func_151DFF38(void);
void func_151E0424(void);
void func_151E09DC(void);
void func_151E0B70(void);
s32 func_151E1744(void);
void func_151E2284(void);
void func_151E1214(void);

/* Partial view of the shared title state. Offsets are checked in the native test. */
typedef struct {
    s8 reserved00[8];
    f32 fade;
    s8 reserved0C[20];
    u16 actions[5];
    s8 reserved2A[2];
    s8 page, reserved2D;
    s8 stickX[4], stickY[4], repeatX[4], repeatY[4];
    s8 mode, submenu, previousSubmenu, field41;
} TitleInputView;

#define TITLE_MENU ((TitleInputView *)D_8008FDD4)
#define TITLE_ACTIONS(port) (TITLE_MENU->actions[port])

/* Convert stick crossings and button presses into per-port menu actions. */
void func_151DE8F0(void) {
    s32 i;
    s32 portMask;
    s32 alpha;
    s32 opacity;
    s32 rosterIndex;
    s16 countdown;

    if (D_8008FDA4 >= 5) goto ready;
    if (D_8008FDA4 == 0) {
        func_151EDF4C();
        func_15007778();
        func_151E7DC0();
        func_151E81EC();
    }
    if (D_8008FDA4 < 4) func_150076BC(D_8008FDA4);
    else func_15007684();
    D_8008FDA4++;
    goto checkExit;

ready:
    if (D_8008FE30 == 0) {
        func_1500764C();
    }

checkExit:
    if (!D_8008FD80) goto shiftRoster;
    D_800DBFF0[11] = 0x80000;
    func_1501D348(D_800BE9F0, 1, 0, 0, 0);
    D_8008FD80 = 0;
    return;

shiftRoster:
    if (D_8008FD70) {
        for (i = D_8008FD70; i < 16 - D_8008FD70; i++) {
            rosterIndex = i + D_8008FD70;
            D_8008FE44[i] = D_8008FE44[rosterIndex];
            D_800E0C00[i] = D_800E0C00[rosterIndex];
        }
        D_8008FD70 = 0;
    }
    if (D_8008FDA4 >= 5) func_151E530C();

    /* The first halfword holds the shared actions. The next four are
     * per-port actions. Horizontal repeat can be disabled per port. */
    for (i = 0; i != 4; i++) {
        TITLE_ACTIONS(i + 1) = 0;
        if (!D_800E0B96) {
            if (TITLE_MENU->stickY[i] > -50 && D_800BE918[i].stick_y <= -50) TITLE_ACTIONS(i + 1) |= 2;
            if (TITLE_MENU->stickY[i] < 50 && D_800BE918[i].stick_y >= 50) TITLE_ACTIONS(i + 1) |= 1;
            if (TITLE_MENU->stickX[i] > -50 && D_800BE918[i].stick_x <= -50) TITLE_ACTIONS(i + 1) |= 4;
            if (TITLE_MENU->stickX[i] < 50 && D_800BE918[i].stick_x >= 50) TITLE_ACTIONS(i + 1) |= 8;
            if (D_800BE930[i] & 0x1000) TITLE_ACTIONS(i + 1) |= 0x10;
            if (D_800BE930[i] & 0x8000) TITLE_ACTIONS(i + 1) |= 0x10;
            if (D_800BE930[i] & 0x4000) TITLE_ACTIONS(i + 1) |= 0x20;
            if (D_800BE930[i] & 2) TITLE_ACTIONS(i + 1) |= 0x40;
            if (D_800BE930[i] & 1) TITLE_ACTIONS(i + 1) |= 0x80;
            TITLE_MENU->stickY[i] = D_800BE918[i].stick_y;
            TITLE_MENU->stickX[i] = D_800BE918[i].stick_x;
        } else {
            TITLE_MENU->stickX[i] = 0;
            TITLE_MENU->stickY[i] = 0;
        }
        portMask = 1 << i;
        if (TITLE_MENU->stickX[i] > -50 && TITLE_MENU->stickX[i] < 50) {
            TITLE_MENU->repeatX[i] = 0;
            /* Clear only this port in the eight-bit horizontal inhibit mask. */
            D_8008FDDC &= ~portMask;
        } else if (!(portMask & D_8008FDDC)) {
            TITLE_MENU->repeatX[i] += D_800BE9E4;
            if (TITLE_MENU->repeatX[i] > 50) {
                TITLE_MENU->repeatX[i] = 40;
                TITLE_MENU->stickX[i] = 0;
            }
        }
        if (TITLE_MENU->stickY[i] > -50 && TITLE_MENU->stickY[i] < 50) {
            TITLE_MENU->repeatY[i] = 0;
        } else {
            TITLE_MENU->repeatY[i] += D_800BE9E4;
            if (TITLE_MENU->repeatY[i] > 50) {
                TITLE_MENU->repeatY[i] = 40;
                TITLE_MENU->stickY[i] = 0;
            }
        }
    }
    /* Player zero drives the common menu. A and Start both confirm. */
    TITLE_ACTIONS(0) = TITLE_ACTIONS(1);
    if (D_800C35EA != 1) goto timer;
    D_8008FE24 = 0;
    if (D_800E0A90 < 1350 && D_800BE930[0]) {
        D_8008FD84 = D_800C35EA;
    }
    return;

timer:
    /* Fade the timed message and shorten its hold on confirm. */
    countdown = D_8008FEFC;
    if (countdown > 0) {
        countdown -= D_800BE9E4;
        D_8008FEFC = countdown;
        if (countdown > 60) {
            if (countdown > 180) {
                alpha = 255 - ((D_8008FEFC - 180) << 3);
                if (alpha < 0) alpha = 0;
            } else {
                alpha = (s16)(D_8008FEFC - 60) << 3;
                if (alpha > 255) alpha = 255;
                if (alpha == 255 && countdown > 120) D_8008FEFC = 140;
                if (TITLE_ACTIONS(0) & 0x10) D_8008FEFC = 120;
            }
            func_1504332C(255, 50, 50, alpha - (alpha >> 2));
            func_15042D94(148, 192, 129, D_800E0BD8[143]);
        }
    }
    D_800DBFF0[11] = 0x80000;
    func_1000E7A0(4, TITLE_MENU->mode);
    if (D_8008FDD4 && D_8008FDA4 >= 5) {
        TITLE_MENU->previousSubmenu = TITLE_MENU->submenu;
        opacity = (TITLE_MENU->fade + (-0.5f)) * 512.0f;
        if (opacity < 0) opacity = 0;
        else if (opacity > 255) opacity = 255;
        D_800E0A94 = opacity;
        /* Allow navigation during the fade, but suppress confirmation. */
        if (TITLE_MENU->fade >= 0.5f) {
            if (TITLE_MENU->fade < 1.0f) TITLE_ACTIONS(0) &= ~0x10;
            switch (TITLE_MENU->mode) {
            case 0:
                if (TITLE_MENU->page != 1) D_8008FEF8 = 0;
                switch (TITLE_MENU->page) {
                case 1: func_151DF1BC(); break;
                case 2: func_151DF574(); break;
                case 3:
                case 4:
                case 5: func_151DFF38(); break;
                case 6: break;
                }
                break;
            case 1:
                D_8008FDA8 = -1;
                switch (TITLE_MENU->submenu) {
                case 0: func_151E0424(); break;
                case 2: func_151E09DC(); break;
                case 3: func_151E2284(); break;
                case 4: func_151E0B70(); break;
                case 1: func_151E1744(); break;
                case 5: func_151E1214(); break;
                }
            }
        } else {
            D_800E0A96 = -1;
            D_800E0A95 = 255;
            TITLE_MENU->submenu = 0;
            TITLE_MENU->field41 = 0;
            D_8008FE40 = 1;
            D_8008FE44[0] = 0;
            D_8008FE2C = 0;
            /* Keep the first roster slot active and clear all paired state. */
            for (rosterIndex = 1; rosterIndex < 16; rosterIndex++) {
                D_8008FE44[rosterIndex] = -1;
            }
            for (rosterIndex = 0; rosterIndex < 16; rosterIndex++) {
                D_800E0C00[rosterIndex] = 0;
            }
            D_8008FE34 = 0;
            D_8008FE38 = 0.0f;
            D_8008FE3C = 0.0f;
            D_8008FDE8 = 0.0f;
            D_8008FDE4 = 0;
        }
    }
}
#undef TITLE_MENU
#undef TITLE_ACTIONS
