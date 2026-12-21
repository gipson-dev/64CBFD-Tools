/* Draw the reflected corners of a viewport overlay, compensating for subpixel offsets. */
Gfx *func_1517FB9C(Gfx *commands, s32 size, s32 textureSize, f32 gapX, f32 gapY, s32 view) {
    f32 cx, cy, x, y, right, bottom;
    s32 s, t;
    s32 step;

    cx = D_800DDDE8[view][0] + OVERLAY_VIEWS_1AC2F0[view].extentX;
    cy = D_800DDDE8[view][1] + OVERLAY_VIEWS_1AC2F0[view].extentY;

    x = cx + gapX;
    right = x + size;
    y = cy + gapY;
    bottom = y + size;
    s = (s32)(x * 32.0f) & 31;
    t = (s32)(y * 32.0f) & 31;
    step = (u32)(((f32)textureSize / size) * 1024.0f) & 0xFFFF;
    gSPScisTextureRectangle(commands++, (s32)x * 4, (s32)y * 4, (s32)right * 4, (s32)bottom * 4,
                            G_TX_RENDERTILE, s + textureSize * 32, t + textureSize * 32, -step, -step);

    right = cx - gapX;
    x = right - size;
    bottom = cy - gapY;
    y = bottom - size;
    s = (s32)(x * 32.0f) & 31;
    t = (s32)(y * 32.0f) & 31;
    gSPScisTextureRectangle(commands++, (s32)x * 4, (s32)y * 4, (s32)right * 4, (s32)bottom * 4,
                            G_TX_RENDERTILE, 31 - s, 31 - t, step, step);

    x = cx + gapX;
    right = x + size;
    bottom = cy - gapY;
    y = bottom - size;
    s = (s32)(x * 32.0f) & 31;
    t = (s32)(y * 32.0f) & 31;
    gSPScisTextureRectangle(commands++, (s32)x * 4, (s32)y * 4, (s32)right * 4, (s32)bottom * 4,
                            G_TX_RENDERTILE, s + textureSize * 32, 31 - t, -step, step);

    right = cx - gapX;
    x = right - size;
    y = cy + gapY;
    bottom = y + size;
    s = (s32)(x * 32.0f) & 31;
    t = (s32)(y * 32.0f) & 31;
    gSPScisTextureRectangle(commands++, (s32)x * 4, (s32)y * 4, (s32)right * 4, (s32)bottom * 4,
                            G_TX_RENDERTILE, 31 - s, t + textureSize * 32, step, -step);
    return commands;
}
