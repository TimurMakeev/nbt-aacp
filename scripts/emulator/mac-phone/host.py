import re
from pathlib import Path
src=Path('USB.m').read_text()
# Keep the USB template's keyboard shortcut while relabelling the projection button.
label, key = re.search(r'control:@"([^"]+)" code:@"([^"]+)" tooltip:@"CarPlay / Android Auto · R"', src).groups()
src = src.replace('@"'+label+'"','@"AACP"').replace('@"'+key+'"','@"projection"')
src = src.replace('NBT '+label+' USB', 'NBT AACP USB')
def sub(a,b):
 global src
 assert src.count(a)==1,a
 src=src.replace(a,b)
sub('@interface NBT', '#include "PhoneMap.inc"\n@interface NBT')
sub('    BOOL ready,closing;', '''    BOOL ready,closing,demoReady,showMap;
    NSImageView *video;
    NSButton *connectButton,*lossButton,*autoButton,*projectionButton;
    NSTextField *stateLabel;
    int phase,cycle;
    double pendingSince,nextDemoPoll;''')
sub('- (void)send:', '#include "demo-ui.inc"\n- (void)send:')
sub('    if(!ready || !task.running) return;', '''    if(!ready || !task.running) return;
    if([key isEqualToString:@"projection"] && phase==4){[self phoneAction:@"open"];return;}''')
sub('    if(![sender.identifier isEqualToString:@"usb"])','''    if(sender==connectButton||sender==lossButton||sender==autoButton){[self phoneAction:sender.identifier];return;}
    if(![sender.identifier isEqualToString:@"usb"])''')
sub('    win.subtitle=@"Проверяю USB', '    [self syncDemo];\n    win.subtitle=@"Проверяю USB')
sub('width*0.375+62','width*0.375+106')
sub('win.title=@"NBT AACP USB"','win.title=@"NBT AACP · Демо телефона 1.5.9"')
sub('NSMakeSize(910,403)','NSMakeSize(940,460)')
sub('    NSStackView *controls=', '''    // TerminalUI supplies the animated HMI and video aperture over this still.
    video=[NSImageView new];
    video.imageScaling=image.imageScaling;
    video.image=demoNavigation();
    video.hidden=YES;
    connectButton=[self control:@"Подключить" code:@"connect" tooltip:@"Подключить или отключить виртуальный iPhone · P"];
    lossButton=[self control:@"Потерять связь" code:@"loss" tooltip:@"Потерять или восстановить связь без отключения телефона · L"];
    autoButton=[self control:@"Автотест" code:@"cycle" tooltip:@"Подключение → потеря связи → восстановление → отключение · A"];
    stateLabel=[NSTextField labelWithString:@"Загрузка интерфейса…"];
    stateLabel.font=[NSFont systemFontOfSize:13 weight:NSFontWeightMedium];
    stateLabel.textColor=NSColor.secondaryLabelColor;
    NSTextField *demoTitle=[NSTextField labelWithString:@"Демо iPhone"];
    demoTitle.font=[NSFont systemFontOfSize:13 weight:NSFontWeightSemibold];
    NSStackView *phone=[NSStackView stackViewWithViews:@[demoTitle,connectButton,lossButton,autoButton,stateLabel]];
    phone.spacing=12;
    [connectButton.widthAnchor constraintEqualToConstant:127].active=YES;
    [lossButton.widthAnchor constraintEqualToConstant:155].active=YES;
    [autoButton.widthAnchor constraintEqualToConstant:102].active=YES;
    [stateLabel.widthAnchor constraintEqualToConstant:225].active=YES;
    NSBox *rule=[NSBox new];rule.boxType=NSBoxSeparator;
    NSStackView *controls=''')
sub('    controls.spacing=9;', '''    for(NSButton *key in keys)if([key.identifier isEqualToString:@"usb"])usbButton=key;
    for(NSButton *key in keys)if([key.identifier isEqualToString:@"projection"])projectionButton=key;
    controls.spacing=7;''')
sub('@[image,panel,hint,spinner,controls]', '@[image,panel,hint,spinner,controls,phone,rule]')
sub('[panel.heightAnchor constraintEqualToConstant:62],','''[panel.heightAnchor constraintEqualToConstant:106],
        [phone.centerXAnchor constraintEqualToAnchor:panel.centerXAnchor],[phone.centerYAnchor constraintEqualToAnchor:panel.topAnchor constant:26],
        [rule.leadingAnchor constraintEqualToAnchor:panel.leadingAnchor constant:20],[rule.trailingAnchor constraintEqualToAnchor:panel.trailingAnchor constant:-20],
        [rule.centerYAnchor constraintEqualToAnchor:panel.topAnchor constant:52],''')
sub('[controls.centerYAnchor constraintEqualToAnchor:panel.centerYAnchor]', '[controls.centerYAnchor constraintEqualToAnchor:panel.bottomAnchor constant:-27]')
sub('        BOOL shift=', '''        NSString *demoKey=@{@35:@"connect",@37:@"loss",@0:@"cycle"}[@(e.keyCode)];
        if(demoKey){if(!e.isARepeat)[self phoneAction:demoKey];return nil;}
        BOOL shift=''')
sub('ready=YES;for(NSButton *b in keys)b.enabled=YES;','ready=YES;for(NSButton *b in keys)b.enabled=YES;[self syncDemo];')
sub('usbStarted=0;usbButton.enabled=YES;', 'usbStarted=0;[self syncDemo];')
sub('    uint32_t seq=__atomic_load_n', '''    [self pollDemo];
    uint32_t seq=__atomic_load_n''')
sub('@[image,panel,hint,spinner,controls,phone,rule]', '@[video,image,panel,hint,spinner,controls,phone,rule]')
sub('        [image.leadingAnchor', '''        [video.leadingAnchor constraintEqualToAnchor:image.leadingAnchor],
        [video.trailingAnchor constraintEqualToAnchor:image.trailingAnchor],
        [video.topAnchor constraintEqualToAnchor:image.topAnchor],
        [video.bottomAnchor constraintEqualToAnchor:image.bottomAnchor],
        [image.leadingAnchor''')
sub('kCGImageAlphaNoneSkipLast|kCGBitmapByteOrder32Big','kCGImageAlphaLast|kCGBitmapByteOrder32Big')
Path('Demo.m').write_text(src)
