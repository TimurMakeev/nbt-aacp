from pathlib import Path
src=Path('Demo.m').read_text().replace('NSApplicationActivationPolicyRegular','NSApplicationActivationPolicyAccessory').replace('[win makeKeyAndOrderFront:nil];[NSApp activateIgnoringOtherApps:YES];','[win orderOut:nil];')
src=src.replace('NSString *root=NSBundle.mainBundle.resourcePath;', 'NSString *root=@"'+str(Path.cwd()/'NBT RU.26 Демо телефона 1.5.9.app'/'Contents/Resources')+'";').replace('    [self pollDemo];', '''    [self pollDemo];
    [self testScreen];''')
src=src.replace('- (void)showError:', '''
- (void)capture:(NSString*)name {
    NSView *base=win.contentView;
    [base layoutSubtreeIfNeeded];[win displayIfNeeded];
    NSBitmapImageRep *r=[base bitmapImageRepForCachingDisplayInRect:base.bounds];
    [base cacheDisplayInRect:base.bounds toBitmapImageRep:r];
    [[r representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[name stringByAppendingString:@".png"] atomically:YES];
}
- (void)testScreen {
    static int step=0;
    static double after=0,deadline=0;
    double now=NSProcessInfo.processInfo.systemUptime;
    if(!demoReady || now<after)return;
    static double logtime=0;
    if(now>logtime){
        [input.fileHandleForWriting writeData:[@"/bin/tail -14 /fs/ram3/nbt-aa-plugin.log\\n" dataUsingEncoding:NSUTF8StringEncoding]];
        logtime=now+3;
    }
    if(deadline && now>deadline){ [self capture:@"timeout"];NSLog(@"TIMEOUT %d %d %d %d",step,phase,cycle,showMap);[NSApp terminate:nil];return;}
    const unsigned char *pix=(const unsigned char*)display+64+(lastSeq&1)*bytes;
    int clear=0;
    for(int y=40;y<480;y+=40)for(int x=40;x<1280;x+=80)
        clear+=pix[y*stride+x*4+3]<128;
    BOOL videoVisible=clear>145;
    static double captureTime=0;
    if((step==5||step==6||step==7||step==8||step==9||step==12||step==13||step==14||step==15) && now>captureTime){
        captureTime=now+.16;
        [self capture:[NSString stringWithFormat:@"frame-%02d-%04u-%03d",step,lastSeq,clear]];
    }
    switch(step){
    case 0: NSLog(@"VM %@",run);after=now+3;break;
    case 1: [autoButton performClick:nil];after=now+1;break;
    case 2: [self send:@"menu"];after=now+1.15;break;
    case 3: [self send:@"enter"];after=now+1.25;break;
    case 4: [self capture:@"multimedia"];break;
    case 5: if(!videoVisible||!showMap||cycle!=1)return;[self capture:@"first"];break;
    case 6: if(phase!=5||showMap||clear)return;after=now+1;break;
    case 7: [self capture:@"lost"];break;
    case 8: if(!videoVisible||!showMap||cycle!=2)return;[self capture:@"restored"];break;
    case 9: if(phase!=0||showMap)return;[self send:@"menu"];after=now+1.2;break;
    case 10:[self send:@"enter"];after=now+1.5;break;
    case 11:[self capture:@"startMenu"];[connectButton performClick:nil];break;
    case 12:if(!videoVisible||!showMap)return;[self capture:@"manual"];[self send:@"menu"];after=now+1.5;break;
    case 13:if(showMap||clear)return;[self capture:@"back"];[projectionButton performClick:nil];break;
    case 14:if(!videoVisible||!showMap)return;[self capture:@"reopened"];after=now+1;break;
    case 15:
        for(NSButton *key in keys)if([key.identifier isEqualToString:@"option"])[key performClick:nil];
        after=now+2.5;break;
    case 16:if(showMap||clear)return;[self capture:@"options"];[self send:@"enter"];after=now+2;break;
    case 17:[self capture:@"connections"];[self send:@"back"];after=now+2;break;
    case 18:[self capture:@"settings"];[self send:@"back"];after=now+2;break;
    case 19:if(!videoVisible||!showMap)return;[self capture:@"after-settings"];[self send:@"option"];after=now+2.5;break;
    case 20:if(showMap||clear)return;[self capture:@"options-repeat"];[self send:@"back"];after=now+2;break;
    case 21:
        if(!videoVisible||!showMap)return;
        after=now+1;break;
    case 22:
        for(NSButton *key in keys)if([key.identifier isEqualToString:@"back"])[key performClick:nil];
        after=now+4;break;
    case 23:
        [self capture:@"back-from-map"];
        if(showMap||clear||phase!=4||!projectionButton.enabled){
            NSLog(@"FAIL: BACK did not stay in iDrive");[NSApp terminate:nil];return;
        }
        [projectionButton performClick:nil];break;
    case 24:if(!videoVisible||!showMap)return;after=now+1;break;
    case 25:[self send:@"back"];after=now+4;break;
    case 26:
        [self capture:@"back-again"];
        if(showMap||clear||phase!=4){NSLog(@"FAIL: BACK after reopening");[NSApp terminate:nil];return;}
        [self send:@"back"];after=now+2.5;break;
    case 27:
        [self capture:@"back-to-list"];
        if(showMap||phase!=4){NSLog(@"FAIL: BACK from native page");[NSApp terminate:nil];return;}
        [connectButton performClick:nil];break;
    case 28:if(phase||showMap||clear)return;NSLog(@"PASS");[NSApp terminate:nil];return;
    }
    NSLog(@"TEST %d: phase %d cycle %d map %d", step,phase,cycle,showMap);
    step++;deadline=now+20;
}
- (void)showError:''').replace('[self showError:@"Подробности запуска сохранены в startup.log."];','NSLog(@"Failed %@",run);[NSApp terminate:nil];')
Path('Check.m').write_text(src)
