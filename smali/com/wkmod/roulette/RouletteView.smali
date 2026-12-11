.class public Lcom/wkmod/roulette/RouletteView;
.super Landroid/view/View;
.source "RouletteView.smali"

.implements Landroid/view/View$OnClickListener;
.implements Ljava/lang/Runnable;


# static fields
.field private static sAttached:Z


# instance fields
.field private mHandler:Landroid/os/Handler;
.field private mNames:[Ljava/lang/String;
.field private mColors:[I
.field private mTiles:[I
.field private mPaint:Landroid/graphics/Paint;
.field private mTilePaint:Landroid/graphics/Paint;
.field private mNamePaint:Landroid/graphics/Paint;
.field private mTitlePaint:Landroid/graphics/Paint;
.field private mWinPaint:Landroid/graphics/Paint;
.field private mSP:Landroid/media/SoundPool;
.field private mTicks:[I
.field private mWinSnd:I
.field private mTileW:F
.field private mTileH:F
.field private mStartX:F
.field private mDist:F
.field private mStartJ:J
.field private mDur:J
.field private mRunning:Z
.field private mRevealed:Z
.field private mShown:Z
.field private mGeomInit:Z
.field private mLastTick:I
.field private mWin:I


.method public constructor <init>(Landroid/content/Context;)V
    .locals 7

    invoke-super {p0, p1}, Landroid/view/View;-><init>(Landroid/content/Context;)V

    const/4 v0, 0x0
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRunning:Z
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mShown:Z
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mGeomInit:Z
    iput v0, p0, Lcom/wkmod/roulette/RouletteView;->mLastTick:I
    iput v0, p0, Lcom/wkmod/roulette/RouletteView;->mWinSnd:I

    # density
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getResources()Landroid/content/res/Resources;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v0
    iget v6, v0, Landroid/util/DisplayMetrics;->density:F

    # dim background paint
    new-instance v0, Landroid/graphics/Paint;
    invoke-direct {v0}, Landroid/graphics/Paint;-><init>()V
    const v1, 0xf6080a0c
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mPaint:Landroid/graphics/Paint;

    # tile paint (recolored per use)
    new-instance v0, Landroid/graphics/Paint;
    invoke-direct {v0}, Landroid/graphics/Paint;-><init>()V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;

    # name paint
    new-instance v0, Landroid/graphics/Paint;
    invoke-direct {v0}, Landroid/graphics/Paint;-><init>()V
    const/4 v1, 0x1
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setAntiAlias(Z)V
    const v1, 0x41500000    # 13.0f
    mul-float v1, v1, v6
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V
    const v1, 0xffebeef0
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V
    sget-object v1, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mNamePaint:Landroid/graphics/Paint;

    # title paint (gold, bold)
    new-instance v0, Landroid/graphics/Paint;
    invoke-direct {v0}, Landroid/graphics/Paint;-><init>()V
    const/4 v1, 0x1
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setAntiAlias(Z)V
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setFakeBoldText(Z)V
    const v1, 0x41880000    # 17.0f
    mul-float v1, v1, v6
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V
    const v1, 0xffd7b733
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V
    sget-object v1, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mTitlePaint:Landroid/graphics/Paint;

    # win paint (big gold)
    new-instance v0, Landroid/graphics/Paint;
    invoke-direct {v0}, Landroid/graphics/Paint;-><init>()V
    const/4 v1, 0x1
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setAntiAlias(Z)V
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setFakeBoldText(Z)V
    const v1, 0x41c00000    # 24.0f
    mul-float v1, v1, v6
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextSize(F)V
    const v1, 0xffffd700
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setColor(I)V
    sget-object v1, Landroid/graphics/Paint$Align;->CENTER:Landroid/graphics/Paint$Align;
    invoke-virtual {v0, v1}, Landroid/graphics/Paint;->setTextAlign(Landroid/graphics/Paint$Align;)V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mWinPaint:Landroid/graphics/Paint;

    # names[8]
    const/16 v0, 0x8
    new-array v5, v0, [Ljava/lang/String;
    const/4 v1, 0x0
    const-string v2, "Glock-18 | Sand Dune"
    aput-object v2, v5, v1
    const/4 v1, 0x1
    const-string v2, "Nova | Predator"
    aput-object v2, v5, v1
    const/4 v1, 0x2
    const-string v2, "M4A4 | Zirka"
    aput-object v2, v5, v1
    const/4 v1, 0x3
    const-string v2, "USP-S | Cortex"
    aput-object v2, v5, v1
    const/4 v1, 0x4
    const-string v2, "Desert Eagle | Conspiracy"
    aput-object v2, v5, v1
    const/4 v1, 0x5
    const-string v2, "AK-47 | Redline"
    aput-object v2, v5, v1
    const/4 v1, 0x6
    const-string v2, "AWP | Hyper Beast"
    aput-object v2, v5, v1
    const/4 v1, 0x7
    const-string v2, "\u2605 Karambit | Fade"
    aput-object v2, v5, v1
    iput-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mNames:[Ljava/lang/String;

    # colors[8] (CS:GO rarity)
    const/16 v0, 0x8
    new-array v5, v0, [I
    fill-array-data v5, :array_colors
    iput-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mColors:[I

    # tiles[60] random, tile 52 = Karambit
    const/16 v0, 0x3c
    new-array v5, v0, [I
    new-instance v3, Ljava/util/Random;
    invoke-direct {v3}, Ljava/util/Random;-><init>()V
    const/4 v1, 0x0
    :goto_tiles
    const/16 v2, 0x3c
    if-ge v1, v2, :done_tiles
    const/16 v2, 0x8
    invoke-virtual {v3, v2}, Ljava/util/Random;->nextInt(I)I
    move-result v2
    aput v2, v5, v1
    add-int/lit8 v1, v1, 0x1
    goto :goto_tiles
    :done_tiles
    const/16 v1, 0x34
    const/4 v2, 0x7
    aput v2, v5, v1
    iput-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTiles:[I
    const/16 v0, 0x34
    iput v0, p0, Lcom/wkmod/roulette/RouletteView;->mWin:I

    # duration 6000 ms
    const-wide/16 v0, 0x1770
    iput-wide v0, p0, Lcom/wkmod/roulette/RouletteView;->mDur:J

    # sounds (fully guarded)
    :try_start_snd
    new-instance v0, Landroid/media/AudioAttributes$Builder;
    invoke-direct {v0}, Landroid/media/AudioAttributes$Builder;-><init>()V
    const/16 v1, 0xe        # USAGE_GAME
    invoke-virtual {v0, v1}, Landroid/media/AudioAttributes$Builder;->setUsage(I)Landroid/media/AudioAttributes$Builder;
    move-result-object v0
    const/4 v1, 0x1         # CONTENT_TYPE_SONIFICATION
    invoke-virtual {v0, v1}, Landroid/media/AudioAttributes$Builder;->setContentType(I)Landroid/media/AudioAttributes$Builder;
    move-result-object v0
    invoke-virtual {v0}, Landroid/media/AudioAttributes$Builder;->build()Landroid/media/AudioAttributes;
    move-result-object v0
    new-instance v3, Landroid/media/SoundPool$Builder;
    invoke-direct {v3}, Landroid/media/SoundPool$Builder;-><init>()V
    const/4 v1, 0x4
    invoke-virtual {v3, v1}, Landroid/media/SoundPool$Builder;->setMaxStreams(I)Landroid/media/SoundPool$Builder;
    move-result-object v3
    invoke-virtual {v3, v0}, Landroid/media/SoundPool$Builder;->setAudioAttributes(Landroid/media/AudioAttributes;)Landroid/media/SoundPool$Builder;
    move-result-object v3
    invoke-virtual {v3}, Landroid/media/SoundPool$Builder;->build()Landroid/media/SoundPool;
    move-result-object v3
    iput-object v3, p0, Lcom/wkmod/roulette/RouletteView;->mSP:Landroid/media/SoundPool;

    const/16 v0, 0xd
    new-array v4, v0, [I
    iput-object v4, p0, Lcom/wkmod/roulette/RouletteView;->mTicks:[I

    const/16 v4, 0xd
    new-array v5, v4, [Ljava/lang/String;
    const/4 v1, 0x0
    const-string v2, "Media/Samples/7802707529689883.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x1
    const-string v2, "Media/Samples/7565167660964153.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x2
    const-string v2, "Media/Samples/7838190476080691.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x3
    const-string v2, "Media/Samples/2938225989775368.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x4
    const-string v2, "Media/Samples/9184681289421118.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x5
    const-string v2, "Media/Samples/3666308137144886.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x6
    const-string v2, "Media/Samples/6818170611089878.m4a"
    aput-object v2, v5, v1
    const/4 v1, 0x7
    const-string v2, "Media/Samples/5653569617444695.m4a"
    aput-object v2, v5, v1
    const/16 v1, 0x8
    const-string v2, "Media/Samples/1195994157906326.m4a"
    aput-object v2, v5, v1
    const/16 v1, 0x9
    const-string v2, "Media/Samples/8423661091086197.m4a"
    aput-object v2, v5, v1
    const/16 v1, 0xa
    const-string v2, "Media/Samples/8519000907691941.m4a"
    aput-object v2, v5, v1
    const/16 v1, 0xb
    const-string v2, "Media/Samples/8704517624995388.m4a"
    aput-object v2, v5, v1
    const/16 v1, 0xc
    const-string v2, "Media/Samples/7024786779657346.m4a"
    aput-object v2, v5, v1

    const/4 v1, 0x0
    :goto_load
    if-ge v1, v4, :done_load
    aget-object v2, v5, v1
    invoke-direct {p0, v3, v2}, Lcom/wkmod/roulette/RouletteView;->loadSnd(Landroid/media/SoundPool;Ljava/lang/String;)I
    move-result v2
    iget-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mTicks:[I
    aput v2, v0, v1
    add-int/lit8 v1, v1, 0x1
    goto :goto_load
    :done_load

    const-string v2, "Media/Samples/8869822025979216.m4a"
    invoke-direct {p0, v3, v2}, Lcom/wkmod/roulette/RouletteView;->loadSnd(Landroid/media/SoundPool;Ljava/lang/String;)I
    move-result v2
    iput v2, p0, Lcom/wkmod/roulette/RouletteView;->mWinSnd:I
    :try_end_snd
    .catch Ljava/lang/Throwable; {:try_start_snd .. :try_end_snd} :catch_snd
    goto :after_snd
    :catch_snd
    const/4 v2, 0x0
    iput v2, p0, Lcom/wkmod/roulette/RouletteView;->mWinSnd:I
    const/4 v0, 0x0
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mSP:Landroid/media/SoundPool;
    :after_snd

    new-instance v0, Landroid/os/Handler;
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;
    move-result-object v1
    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V
    iput-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mHandler:Landroid/os/Handler;

    # start hidden
    const/16 v0, 0x8
    invoke-virtual {p0, v0}, Lcom/wkmod/roulette/RouletteView;->setVisibility(I)V

    return-void

    :array_colors
    .array-data 4
        0xffb0c3d9
        0xff5e98d9
        0xff4b69ff
        0xff4b69ff
        0xff8847ff
        0xffd32ce6
        0xffeb4b4b
        0xffffd700
    .end array-data
.end method


.method private loadSnd(Landroid/media/SoundPool;Ljava/lang/String;)I
    .locals 2

    :try_start
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getContext()Landroid/content/Context;
    move-result-object v0
    invoke-virtual {v0}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;
    move-result-object v0
    invoke-virtual {v0, p2}, Landroid/content/res/AssetManager;->openFd(Ljava/lang/String;)Landroid/content/res/AssetFileDescriptor;
    move-result-object v0
    const/4 v1, 0x1
    invoke-virtual {p1, v0, v1}, Landroid/media/SoundPool;->load(Landroid/content/res/AssetFileDescriptor;I)I
    move-result v0
    :try_end
    .catch Ljava/lang/Throwable; {:try_start .. :try_end} :catch
    return v0
    :catch
    const/4 v0, 0x0
    return v0
.end method


.method private rerollTiles()V
    .locals 5

    iget-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mTiles:[I
    new-instance v1, Ljava/util/Random;
    invoke-direct {v1}, Ljava/util/Random;-><init>()V
    const/4 v2, 0x0
    :loop
    const/16 v3, 0x3c
    if-ge v2, v3, :done
    const/16 v3, 0x8
    invoke-virtual {v1, v3}, Ljava/util/Random;->nextInt(I)I
    move-result v3
    aput v3, v0, v2
    add-int/lit8 v2, v2, 0x1
    goto :loop
    :done
    const/16 v3, 0x34
    const/4 v4, 0x7
    aput v4, v0, v3
    return-void
.end method


.method public static attach(Landroid/app/Activity;)V
    .locals 7

    sget-boolean v0, Lcom/wkmod/roulette/RouletteView;->sAttached:Z
    if-eqz v0, :cond_attach
    return-void
    :cond_attach
    const/4 v0, 0x1
    sput-boolean v0, Lcom/wkmod/roulette/RouletteView;->sAttached:Z

    :try_start
    invoke-virtual {p0}, Landroid/app/Activity;->getWindow()Landroid/view/Window;
    move-result-object v0
    invoke-virtual {v0}, Landroid/view/Window;->getDecorView()Landroid/view/View;
    move-result-object v0
    check-cast v0, Landroid/widget/FrameLayout;

    # fullscreen overlay (hidden until first spin)
    new-instance v1, Lcom/wkmod/roulette/RouletteView;
    invoke-direct {v1, p0}, Lcom/wkmod/roulette/RouletteView;-><init>(Landroid/content/Context;)V

    new-instance v3, Landroid/widget/FrameLayout$LayoutParams;
    const/4 v4, -0x1
    const/4 v5, -0x1
    invoke-direct {v3, v4, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(II)V
    invoke-virtual {v0, v1, v3}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V

    # OPEN CASE button (added after overlay -> stays on top)
    new-instance v2, Landroid/widget/Button;
    invoke-direct {v2, p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V
    const-string v3, "OPEN CASE"
    invoke-virtual {v2, v3}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V
    const v3, 0x41800000    # 16.0f
    invoke-virtual {v2, v3}, Landroid/widget/Button;->setTextSize(F)V
    const v3, 0x3f400000    # 0.75f
    invoke-virtual {v2, v3}, Landroid/widget/Button;->setAlpha(F)V
    const/16 v3, 0x18
    const/16 v4, 0xc
    invoke-virtual {v2, v3, v4, v3, v4}, Landroid/widget/Button;->setPadding(IIII)V
    invoke-virtual {v2, v1}, Landroid/widget/Button;->setOnClickListener(Landroid/view/View$OnClickListener;)V

    new-instance v3, Landroid/widget/FrameLayout$LayoutParams;
    const/4 v4, -0x2
    const v5, 0x800055      # Gravity.BOTTOM | Gravity.END
    invoke-direct {v3, v4, v4, v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V
    const/16 v4, 0x10
    const/16 v6, 0xc8
    invoke-virtual {v3, v4, v4, v4, v6}, Landroid/widget/FrameLayout$LayoutParams;->setMargins(IIII)V
    invoke-virtual {v0, v2, v3}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    :try_end
    .catch Ljava/lang/Throwable; {:try_start .. :try_end} :catch
    return-void
    :catch
    return-void
.end method


.method public onClick(Landroid/view/View;)V
    .locals 4

    iget-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mShown:Z
    if-eqz v0, :cond_show
    iget-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    if-eqz v0, :cond_busy

    invoke-direct {p0}, Lcom/wkmod/roulette/RouletteView;->rerollTiles()V
    const/4 v0, 0x0
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    const/4 v0, 0x1
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRunning:Z
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mGeomInit:Z
    const/4 v0, -0x1
    iput v0, p0, Lcom/wkmod/roulette/RouletteView;->mLastTick:I
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J
    move-result-wide v0
    iput-wide v0, p0, Lcom/wkmod/roulette/RouletteView;->mStartJ:J
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->invalidate()V
    return-void

    :cond_busy
    return-void

    :cond_show
    const/4 v0, 0x1
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mShown:Z
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRunning:Z
    const/4 v0, 0x0
    invoke-virtual {p0, v0}, Lcom/wkmod/roulette/RouletteView;->setVisibility(I)V
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->bringToFront()V
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J
    move-result-wide v0
    iput-wide v0, p0, Lcom/wkmod/roulette/RouletteView;->mStartJ:J
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->invalidate()V
    return-void
.end method


.method public run()V
    .locals 2

    iget-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    if-eqz v0, :cond_run
    const/16 v0, 0x8
    invoke-virtual {p0, v0}, Lcom/wkmod/roulette/RouletteView;->setVisibility(I)V
    const/4 v0, 0x0
    iput-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mShown:Z
    :cond_run
    return-void
.end method


.method public onTouchEvent(Landroid/view/MotionEvent;)Z
    .locals 2

    invoke-virtual {p1}, Landroid/view/MotionEvent;->getAction()I
    move-result v0
    if-nez v0, :cond_touch
    iget-boolean v0, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    if-eqz v0, :cond_touch
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->run()V
    :cond_touch
    const/4 v0, 0x1
    return v0
.end method


.method private playTick(I)V
    .locals 7

    iget-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mSP:Landroid/media/SoundPool;
    if-eqz v0, :cond_pt
    if-ltz p1, :cond_pt
    const/16 v1, 0xd
    rem-int/2addr p1, v1
    iget-object v1, p0, Lcom/wkmod/roulette/RouletteView;->mTicks:[I
    aget v1, v1, p1
    if-gtz v1, :cond_play
    :cond_pt
    return-void
    :cond_play
    const v2, 0x3f59999a    # left 0.85f
    const v3, 0x3f59999a    # right 0.85f
    const/4 v4, 0x1         # priority
    const/4 v5, 0x0         # loop
    const/high16 v6, 0x3f800000  # rate
    invoke-virtual/range {v0 .. v6}, Landroid/media/SoundPool;->play(IFFII)I
    return-void
.end method


.method private playWin()V
    .locals 7

    iget-object v0, p0, Lcom/wkmod/roulette/RouletteView;->mSP:Landroid/media/SoundPool;
    if-eqz v0, :cond_pw
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mWinSnd:I
    if-gtz v1, :cond_pw2
    :cond_pw
    return-void
    :cond_pw2
    const v2, 0x3f8ccccd    # left 1.1f
    const v3, 0x3f8ccccd    # right 1.1f
    const/4 v4, 0x1
    const/4 v5, 0x0
    const/high16 v6, 0x3f800000
    invoke-virtual/range {v0 .. v6}, Landroid/media/SoundPool;->play(IFFII)I
    return-void
.end method


# Register map: v0 canvas | v1..v5 scratch / drawRect args | v6 w | v7 h
# v8 centerY | v9 x | v10 p | v11 i | v12 iEnd | v13 scratch2
# Wide pairs live ONLY in (v9,v10) and (v11,v12), always fully consumed.
.method protected onDraw(Landroid/graphics/Canvas;)V
    .locals 14

    move-object v0, p1

    # w -> v6, h -> v7
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getWidth()I
    move-result v1
    int-to-float v6, v1
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getHeight()I
    move-result v1
    int-to-float v7, v1

    # density -> v13
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    invoke-virtual {v1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v1
    iget v13, v1, Landroid/util/DisplayMetrics;->density:F

    # geometry once per run
    iget-boolean v1, p0, Lcom/wkmod/roulette/RouletteView;->mGeomInit:Z
    if-eqz v1, :geom_done
    const/4 v1, 0x0
    iput-boolean v1, p0, Lcom/wkmod/roulette/RouletteView;->mGeomInit:Z

    const v1, 0x3e99999a    # 0.30f
    mul-float v1, v7, v1
    const v2, 0x437a0000    # 250.0f
    mul-float v2, v2, v13
    invoke-static {v1, v2}, Ljava/lang/Math;->min(FF)F
    move-result v1
    iput v1, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F

    const v2, 0x3ff33333    # 1.9f
    mul-float v2, v1, v2
    iput v2, p0, Lcom/wkmod/roulette/RouletteView;->mTileW:F

    # finalX = w/2 - tw/2 - win*tw
    const v3, 0x3f000000    # 0.5f
    mul-float v3, v6, v3
    mul-float v4, v2, v3
    sub-float v3, v3, v4
    iget v4, p0, Lcom/wkmod/roulette/RouletteView;->mWin:I
    int-to-float v4, v4
    mul-float v4, v4, v2
    sub-float v3, v3, v4
    # startX = finalX - 4*tw ; dist = finalX - startX
    const v4, 0x40800000    # 4.0f
    mul-float v4, v4, v2
    sub-float v4, v3, v4
    iput v4, p0, Lcom/wkmod/roulette/RouletteView;->mStartX:F
    sub-float v4, v3, v4
    iput v4, p0, Lcom/wkmod/roulette/RouletteView;->mDist:F
    :geom_done

    # p -> v10 ; wide pairs (v9,v10) and (v11,v12), both consumed in place
    iget-wide v9, p0, Lcom/wkmod/roulette/RouletteView;->mStartJ:J
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J
    move-result-wide v11
    sub-long v11, v11, v9
    long-to-float v11, v11
    iget-wide v9, p0, Lcom/wkmod/roulette/RouletteView;->mDur:J
    long-to-float v9, v9
    div-float v9, v11, v9
    const/high16 v10, 0x3f800000
    invoke-static {v9, v10}, Ljava/lang/Math;->min(FF)F
    move-result v10

    # ease = 1-(1-p)^3 ; x -> v9
    const/high16 v3, 0x3f800000
    sub-float v4, v3, v10
    mul-float v4, v4, v4
    mul-float v4, v4, v4
    sub-float v4, v3, v4
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mStartX:F
    iget v2, p0, Lcom/wkmod/roulette/RouletteView;->mDist:F
    mul-float v2, v2, v4
    add-float v9, v1, v2

    # tick when the tile under the marker changes
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mTileW:F
    const/high16 v2, 0x40000000
    div-float v3, v1, v2
    div-float v4, v6, v2
    sub-float v4, v4, v3
    sub-float v4, v4, v9
    div-float v4, v4, v1
    float-to-int v4, v4
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mLastTick:I
    if-eq v4, v1, :after_tick
    iput v4, p0, Lcom/wkmod/roulette/RouletteView;->mLastTick:I
    invoke-direct {p0, v4}, Lcom/wkmod/roulette/RouletteView;->playTick(I)V
    :after_tick

    # dim background
    const/4 v1, 0x0
    const/4 v2, 0x0
    move v3, v6
    move v4, v7
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mPaint:Landroid/graphics/Paint;
    invoke-virtual/range {v0 .. v5}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    # centerY -> v8 ; density again -> v13
    const v1, 0x3ed70a3d    # 0.42f
    mul-float v8, v7, v1
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    invoke-virtual {v1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v1
    iget v13, v1, Landroid/util/DisplayMetrics;->density:F

    # title
    const v1, 0x42480000    # 50.0f
    mul-float v1, v1, v13
    iget v2, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const/high16 v3, 0x40000000
    div-float v2, v2, v3
    add-float v1, v8, v1
    add-float/2addr v1, v2
    const v2, 0x3f000000
    mul-float v2, v6, v2
    iget-object v3, p0, Lcom/wkmod/roulette/RouletteView;->mTitlePaint:Landroid/graphics/Paint;
    const-string v4, "CASE OPENING"
    invoke-virtual {v0, v4, v2, v1, v3}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    # loop bounds: iStart -> v11, iEnd -> v12
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mTileW:F
    neg-float v2, v9
    div-float v2, v2, v1
    float-to-int v2, v2
    const/4 v3, 0x1
    sub-int v11, v2, v3
    const/4 v3, 0x0
    invoke-static {v3, v11}, Ljava/lang/Math;->max(II)I
    move-result v11
    div-float v2, v6, v1
    float-to-int v2, v2
    add-int/lit8 v2, v2, 0x3
    add-int v12, v11, v2
    const/16 v3, 0x3c
    invoke-static {v12, v3}, Ljava/lang/Math;->min(II)I
    move-result v12

    :loop_tiles
    if-ge v11, v12, :loop_end

    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getWidth()I
    move-result v1
    int-to-float v6, v1

    # sx -> v1, right -> v3
    int-to-float v4, v11
    iget v5, p0, Lcom/wkmod/roulette/RouletteView;->mTileW:F
    mul-float v4, v4, v5
    add-float v1, v9, v4
    add-float v3, v1, v5

    const/4 v4, 0x0
    cmpg-float v13, v3, v4
    if-ltz v13, :next_tile
    cmpg-float v13, v6, v1
    if-ltz v13, :loop_end

    # top -> v2, bottom -> v4
    iget v4, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const/high16 v5, 0x40000000
    div-float v5, v4, v5
    sub-float v2, v8, v5
    add-float v4, v8, v5

    # idx -> v13, color -> v7
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTiles:[I
    aget v13, v5, v11
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mColors:[I
    aget v7, v5, v13

    # tile bg
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;
    const v6, 0xff222831
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual/range {v0 .. v5}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    # rarity bar (top = bottom - 0.16*th)
    iget v13, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const v6, 0x3e23d70a
    mul-float v6, v13, v6
    sub-float v2, v4, v6
    invoke-virtual {v5, v7}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual/range {v0 .. v5}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    # item name: fx -> v7, fy -> v3
    iget-object v6, p0, Lcom/wkmod/roulette/RouletteView;->mTiles:[I
    aget v6, v6, v11
    iget-object v13, p0, Lcom/wkmod/roulette/RouletteView;->mNames:[Ljava/lang/String;
    aget-object v13, v13, v6
    add-float v7, v1, v3
    const/high16 v6, 0x40000000
    div-float v7, v7, v6
    iget v6, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const v4, 0x3ee66666    # 0.45f
    mul-float v4, v6, v4
    add-float v3, v2, v4
    iget-object v4, p0, Lcom/wkmod/roulette/RouletteView;->mNamePaint:Landroid/graphics/Paint;
    invoke-virtual {v0, v13, v7, v3, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    :next_tile
    add-int/lit8 v11, v11, 0x1
    goto :loop_tiles
    :loop_end

    # ---- marker: red line + two triangles at w/2 ----
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;
    const v6, 0xffeb2d2d
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getWidth()I
    move-result v2
    int-to-float v2, v2
    const v3, 0x3f000000
    mul-float v2, v2, v3            # cx -> v2
    const v3, 0x40400000    # 3.0f
    mul-float v3, v3, v13           # 3d
    sub-float v1, v2, v3            # left
    add-float v3, v2, v3            # right
    iget v4, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const v7, 0x3f19999a    # 0.6f
    mul-float v4, v4, v7
    sub-float v2, v8, v4            # top
    add-float v4, v8, v4            # bottom
    invoke-virtual/range {v0 .. v5}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V

    # top triangle: cx -> v1, 12d -> v3, topY -> v2, baseY -> v7, tipY -> v6, path -> v9
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getWidth()I
    move-result v1
    int-to-float v1, v1
    const/high16 v3, 0x40000000
    div-float v1, v1, v3            # cx
    const v3, 0x41400000    # 12.0f
    mul-float v3, v3, v13           # 12d
    iget v4, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const/high16 v5, 0x40000000
    div-float v4, v4, v5
    sub-float v2, v8, v4            # topY
    const v5, 0x42380000    # 46.0f
    mul-float v5, v5, v13
    sub-float v7, v2, v5            # baseY
    const v5, 0x41200000    # 10.0f
    mul-float v5, v5, v13
    sub-float v6, v2, v5            # tipY
    new-instance v9, Landroid/graphics/Path;
    invoke-direct {v9}, Landroid/graphics/Path;-><init>()V
    sub-float v5, v1, v3
    invoke-virtual {v9, v5, v7}, Landroid/graphics/Path;->moveTo(FF)V
    add-float v5, v1, v3
    invoke-virtual {v9, v5, v7}, Landroid/graphics/Path;->lineTo(FF)V
    invoke-virtual {v9, v1, v6}, Landroid/graphics/Path;->lineTo(FF)V
    invoke-virtual {v9}, Landroid/graphics/Path;->close()V
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;
    const v6, 0xffeb2d2d
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual {v0, v9, v5}, Landroid/graphics/Canvas;->drawPath(Landroid/graphics/Path;Landroid/graphics/Paint;)V

    # bottom triangle
    const v7, 0x42380000
    mul-float v7, v7, v13
    add-float v7, v2, v7            # baseY2
    const v6, 0x41200000
    mul-float v6, v6, v13
    add-float v6, v2, v6            # tipY2
    new-instance v9, Landroid/graphics/Path;
    invoke-direct {v9}, Landroid/graphics/Path;-><init>()V
    sub-float v5, v1, v3
    invoke-virtual {v9, v5, v7}, Landroid/graphics/Path;->moveTo(FF)V
    add-float v5, v1, v3
    invoke-virtual {v9, v5, v7}, Landroid/graphics/Path;->lineTo(FF)V
    invoke-virtual {v9, v1, v6}, Landroid/graphics/Path;->lineTo(FF)V
    invoke-virtual {v9}, Landroid/graphics/Path;->close()V
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;
    const v6, 0xffeb2d2d
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual {v0, v9, v5}, Landroid/graphics/Canvas;->drawPath(Landroid/graphics/Path;Landroid/graphics/Paint;)V

    # ---- spin finished -> reveal + frame drive ----
    iget-boolean v1, p0, Lcom/wkmod/roulette/RouletteView;->mRunning:Z
    if-eqz v1, :skip_drive
    const/high16 v2, 0x3f800000
    cmpg-float v3, v10, v2
    if-gez v3, :do_finish
    goto :drive
    :do_finish
    const/4 v3, 0x0
    iput-boolean v3, p0, Lcom/wkmod/roulette/RouletteView;->mRunning:Z
    const/4 v3, 0x1
    iput-boolean v3, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    invoke-direct {p0}, Lcom/wkmod/roulette/RouletteView;->playWin()V
    iget-object v3, p0, Lcom/wkmod/roulette/RouletteView;->mHandler:Landroid/os/Handler;
    const-wide/16 v4, 0x12c0
    invoke-virtual {v3, p0, v4, v5}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    goto :skip_drive
    :drive
    const/16 v2, 0x10
    int-to-long v2, v2
    invoke-virtual {p0, v2, v3}, Lcom/wkmod/roulette/RouletteView;->postInvalidateDelayed(J)V
    :skip_drive

    # ---- reveal visuals ----
    iget-boolean v1, p0, Lcom/wkmod/roulette/RouletteView;->mRevealed:Z
    if-eqz v1, :no_reveal

    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getResources()Landroid/content/res/Resources;
    move-result-object v1
    invoke-virtual {v1}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v1
    iget v13, v1, Landroid/util/DisplayMetrics;->density:F

    # sxWin -> v1 (finalX + win*tw)
    iget v1, p0, Lcom/wkmod/roulette/RouletteView;->mStartX:F
    iget v2, p0, Lcom/wkmod/roulette/RouletteView;->mDist:F
    add-float v1, v1, v2
    iget v2, p0, Lcom/wkmod/roulette/RouletteView;->mTileW:F
    iget v3, p0, Lcom/wkmod/roulette/RouletteView;->mWin:I
    int-to-float v3, v3
    mul-float v3, v3, v2
    add-float v1, v1, v3
    add-float v3, v1, v2            # right

    # glow rect: left v1, top v2, right v3, bottom v4
    iget v4, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const/high16 v5, 0x40000000
    div-float v4, v4, v5
    sub-float v2, v8, v4
    add-float v4, v8, v4
    iget-object v5, p0, Lcom/wkmod/roulette/RouletteView;->mTilePaint:Landroid/graphics/Paint;
    sget-object v6, Landroid/graphics/Paint$Style;->STROKE:Landroid/graphics/Paint$Style;
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V
    const v6, 0x40c00000    # 6.0f
    mul-float v6, v6, v13
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setStrokeWidth(F)V
    const v6, 0xffffd700
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setColor(I)V
    invoke-virtual/range {v0 .. v5}, Landroid/graphics/Canvas;->drawRect(FFFFLandroid/graphics/Paint;)V
    sget-object v6, Landroid/graphics/Paint$Style;->FILL:Landroid/graphics/Paint$Style;
    invoke-virtual {v5, v6}, Landroid/graphics/Paint;->setStyle(Landroid/graphics/Paint$Style;)V

    # cx -> v2
    invoke-virtual {p0}, Lcom/wkmod/roulette/RouletteView;->getWidth()I
    move-result v2
    int-to-float v2, v2
    const/high16 v3, 0x40000000
    div-float v2, v2, v3

    # "YOU GOT" at y1 = centerY + th/2 + 50d
    iget v3, p0, Lcom/wkmod/roulette/RouletteView;->mTileH:F
    const/high16 v4, 0x40000000
    div-float v3, v3, v4
    add-float v3, v8, v3
    const v4, 0x42480000
    mul-float v4, v4, v13
    add-float v6, v3, v4            # y1
    const-string v3, "YOU GOT"
    iget-object v4, p0, Lcom/wkmod/roulette/RouletteView;->mTitlePaint:Landroid/graphics/Paint;
    invoke-virtual {v0, v3, v2, v6, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V

    # item name at y2 = y1 + 64d
    const v4, 0x42800000    # 64.0f
    mul-float v4, v4, v13
    add-float v6, v6, v4
    iget-object v3, p0, Lcom/wkmod/roulette/RouletteView;->mNames:[Ljava/lang/String;
    iget v7, p0, Lcom/wkmod/roulette/RouletteView;->mWin:I
    aget-object v3, v3, v7
    iget-object v4, p0, Lcom/wkmod/roulette/RouletteView;->mWinPaint:Landroid/graphics/Paint;
    invoke-virtual {v0, v3, v2, v6, v4}, Landroid/graphics/Canvas;->drawText(Ljava/lang/String;FFLandroid/graphics/Paint;)V
    :no_reveal

    return-void
.end method
