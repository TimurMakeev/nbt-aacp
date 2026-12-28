// Original static test card, 1280 x 480, drawn once at display resolution.
static NSColor *ink(unsigned n) {
    return [NSColor colorWithSRGBRed:((n>>16)&255)/255. green:((n>>8)&255)/255. blue:(n&255)/255. alpha:1];
}
static void block(CGFloat x,CGFloat y,CGFloat w,CGFloat h,CGFloat r,unsigned color) {
    [ink(color) setFill];
    [[NSBezierPath bezierPathWithRoundedRect:NSMakeRect(x,y,w,h) xRadius:r yRadius:r] fill];
}
static void caption(NSString *text,CGFloat x,CGFloat y,CGFloat sz,CGFloat weight,unsigned color) {
    [text drawAtPoint:NSMakePoint(x,y) withAttributes:@{NSFontAttributeName:[NSFont systemFontOfSize:sz weight:weight],NSForegroundColorAttributeName:ink(color)}];
}
static void pen(NSBezierPath *path,CGFloat w,unsigned color) {
    [ink(color) setStroke];path.lineWidth=w;path.lineJoinStyle=NSLineJoinStyleRound;path.lineCapStyle=NSLineCapStyleRound;[path stroke];
}
static NSBezierPath *poly(const NSPoint *points,int count){
    NSBezierPath *p=[NSBezierPath bezierPath];[p moveToPoint:points[0]];
    for(int i=1;i<count;i++)[p lineToPoint:points[i]];
    return p;
}
static void street(NSPoint a, NSPoint b, CGFloat w, unsigned color) {
    pen(poly((NSPoint[]){a,b},2),w,color);
}
static NSImage *demoNavigation(void) {
    NSImage *pic=[[NSImage alloc] initWithSize:NSMakeSize(1280,480)];
    [pic lockFocusFlipped:YES];
    block(0,0,1280,480,0,0x1e2736);
    [NSGraphicsContext saveGraphicsState];
    NSAffineTransform *t=[NSAffineTransform transform];[t translateXBy:676 yBy:241];[t rotateByDegrees:-17];[t concat];
    for(int x=-9;x<10;++x)for(int y=-9;y<10;++y){
        int w=55+((x*33+y*7)&15);
        block(x*88+6,y*59+6,w,44,5,0x232e3f);
        if((x+y)%3)block(x*88+12,y*59+13,w-15,13,3,0x293547);
    }
    block(185,65,247,162,28,0x1e4944);block(-348,-287,157,150,22,0x20463f);
    for(int i=-12;i<=12;++i){
        street(NSMakePoint(i*88,-530),NSMakePoint(i*88,530),i%4?4:11,i%4?0x374458:0x566273);
        street(NSMakePoint(-840,i*59),NSMakePoint(890,i*59),i%4?4:10,i%4?0x374458:0x566273);
    }
    [NSGraphicsContext restoreGraphicsState];
    NSBezierPath *water=[NSBezierPath bezierPath];[water moveToPoint:NSMakePoint(852,-80)];
    [water curveToPoint:NSMakePoint(1360,355) controlPoint1:NSMakePoint(1058,72) controlPoint2:NSMakePoint(924,323)];
    pen(water,131,0x465366);pen(water,113,0x21384b);pen(water,102,0x123756);pen(water,84,0x113252);
    NSBezierPath *road=poly((NSPoint[]){{180,528},{482,301},{669,205},{932,126},{1290,18}},5);
    pen(road,29,0x172233);pen(road,21,0x626e80);pen(road,2,0x364557);
    NSBezierPath *cross=poly((NSPoint[]){{520,-40},{659,173},{766,543}},3);
    pen(cross,25,0x192536);pen(cross,17,0x546274);
    NSBezierPath *route=poly((NSPoint[]){{719,373},{670,217},{672,205},{682,200},{933,126},{1088,79},{1115,166}},7);
    pen(route,23,0x0c2e69);pen(route,15,0x3695ff);pen(route,4,0x80e0ff);
    block(1099,150,32,32,16,0xffffff);block(1104,155,22,22,11,0xf65559);
    caption(@"Центр",537,60,24,NSFontWeightSemibold,0xc0cbd9);
    caption(@"Парк",921,293,20,NSFontWeightMedium,0x82c9a7);
    caption(@"Площадь Мира",409,179,17,NSFontWeightMedium,0xabb9cb);
    caption(@"Набережная",753,102,17,NSFontWeightMedium,0xbccadb);
    block(674,302,78,78,39,0x164699);block(677,305,72,72,36,0x337aff);
    NSBezierPath *arrow=poly((NSPoint[]){{702,313},{741,356},{715,349},{697,368}},4);
    [arrow closePath];[NSColor.whiteColor setFill];[arrow fill];
    block(28,26,365,119,24,0x087763);
    pen(poly((NSPoint[]){{62,105},{62,71},{67,63},{104,63}},4),8,0xffffff);
    pen(poly((NSPoint[]){{91,50},{105,63},{91,76}},3),8,0xffffff);
    caption(@"450 м",132,38,38,NSFontWeightBold,0xffffff);
    caption(@"Набережная",133,88,24,NSFontWeightMedium,0xe3fffb);
    block(28,352,365,101,24,0x101823);
    caption(@"12:48",52,365,28,NSFontWeightSemibold,0xffffff);
    caption(@"16 мин",166,365,28,NSFontWeightSemibold,0x69e2ac);
    caption(@"8 км",298,365,28,NSFontWeightSemibold,0xffffff);
    caption(@"прибытие",52,405,17,NSFontWeightRegular,0x9caabd);
    caption(@"в пути",167,405,17,NSFontWeightRegular,0x9caabd);
    caption(@"осталось",289,405,17,NSFontWeightRegular,0x9caabd);
    block(1040,400,212,54,18,0x101823); block(1061,421,12,12,6,0x60dcaa);
    caption(@"Демо iPhone",1086,412,23,NSFontWeightSemibold,0xf2f6ff);
    [pic unlockFocus];return pic;
}
