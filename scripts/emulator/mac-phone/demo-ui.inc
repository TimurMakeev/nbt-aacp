- (void)phoneAction:(NSString*)action {
    if(!ready || !demoReady || !task.running || usbStarted || pendingSince)return;
    NSString *command=nil;
    if([action isEqualToString:@"connect"]){
        command=(!phase||phase==7)?@"connect":@"disconnect";
    } else if([action isEqualToString:@"loss"] && (phase==4||phase==5)){
        command=phase==5?@"recover":@"loss";
    } else if([action isEqualToString:@"open"] && phase==4 && !showMap){
        command=@"open";
    } else if([action isEqualToString:@"cycle"]){
        command=cycle?@"disconnect":@"cycle";
    }
    if(!command)return;
    @try {
        NSString *line=[NSString stringWithFormat:@":demo %@\n",command];
        [input.fileHandleForWriting writeData:[line dataUsingEncoding:NSUTF8StringEncoding]];
        pendingSince=NSProcessInfo.processInfo.systemUptime;
        [self syncDemo];
    } @catch(NSException *e){ready=NO;}
}
- (void)syncDemo {
    BOOL active=phase>0&&phase!=7, can=ready&&demoReady&&!pendingSince&&!usbStarted;
    NSArray *statuses=@[@"Телефон не подключён",@"Проверка подключения…",@"Настройка экрана…",
       @"Ожидание изображения…",showMap?@"iPhone подключён":@"iPhone подключён · iDrive",
       @"Связь потеряна",@"Восстановление связи…",@"Телефон отключён"];
    stateLabel.stringValue=!demoReady?@"Загрузка интерфейса…":pendingSince?@"Команда отправлена…":statuses[phase];
    stateLabel.textColor=(phase==5)?NSColor.systemOrangeColor:(phase==4)?NSColor.systemGreenColor:NSColor.secondaryLabelColor;
    connectButton.title=active?@"Отключить":@"Подключить";
    lossButton.title=phase==5?@"Вернуть связь":@"Потерять связь";
    autoButton.title=cycle?@"Стоп":@"Автотест";
    projectionButton.title=phase==4?@"Открыть CarPlay":@"RU.26";
    projectionButton.enabled=ready && (phase!=4 || (can && !showMap));
    connectButton.enabled=can;
    lossButton.enabled=can&&(phase==4||phase==5);
    autoButton.enabled=can;
    usbButton.enabled=ready&&!pendingSince&&!usbStarted&&!active;
}
- (void)pollDemo {
    double now=NSProcessInfo.processInfo.systemUptime;
    if(!ready||now<nextDemoPoll)return;
    nextDemoPoll=now+.06;
    NSString *file=[run stringByAppendingPathComponent:@"vm/demo.txt"];
    NSString *s=[NSString stringWithContentsOfFile:file encoding:NSUTF8StringEncoding error:nil];
    int p,c,v;
    if(!s||sscanf(s.UTF8String,"%d %d %d",&p,&c,&v)!=3||p<0||p>7||c<0||c>2)return;
    BOOL layer=v==1&&p==4;
    if(demoReady&&phase==p&&cycle==c&&showMap==layer&&(!pendingSince||now-pendingSince<3))return;
    if(phase!=p||cycle!=c||now-pendingSince>=3)pendingSince=0;
    BOOL launchDemo=!demoReady && p==0 && [NSProcessInfo.processInfo.arguments containsObject:@"--demo-connect"];
    if(showMap!=layer)pendingSince=0;
    phase=p;cycle=c;demoReady=YES;
    video.hidden=phase==0;
    if(showMap!=layer){
        showMap=layer;
        image.accessibilityLabel=layer?@"Демо iPhone · Навигация":@"Экран BMW iDrive";
    }
    [self syncDemo];
    if(launchDemo)[self phoneAction:@"connect"];
}
