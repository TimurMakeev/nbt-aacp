// Emulator only. Supply receiver state on the HMI polling thread. No USB,
// pairing, streaming, or writes to the actual receiver's state files.
namespace demo {
enum Phase { Idle, Pairing, Setup, FirstFrame, Ready, Lost, Restoring, Detached };
enum Cycle { Manual, First, Second };
static Phase phase=Idle;
static Cycle cycle=Manual;
static long long since=0, shown=0;
// The Multimedia preview may already be visible without owning focus.
// Give it the first transition, then request the native projection when
// the simulated first frame is available. Stop retrying after first display.
static int attempts=0;
static long long nextOpen=0;
static void requestOpen(int delay){
    attempts=2;
    nextOpen=now_ms()+delay;
}
static const char *const command="/fs/ram3/demo-phone";
static const char *const step="/fs/ram3/demo-step";
static const char *const missing="/fs/ram3/demo-missing";
static const char *const realStep=kStepFile, *const realMissing=kNoPicture;
static void put(const char* path,const char* data){
    int fd=open(path,O_WRONLY|O_CREAT|O_TRUNC,0644);
    if(fd>=0){write(fd,data,strlen(data));close(fd);}
}
static void change(Phase next){
    phase=next;since=now_ms();shown=0;
    attempts=0;
    if(next==Ready)requestOpen(600);
    kStepFile=phase==Idle?realStep:step;
    kNoPicture=phase==Idle?realMissing:missing;
    if(next==Idle){unlink(missing);unlink(step);cycle=Manual;return;}
    if(next==Ready)unlink(missing);else touch(missing);
    const char* steps[]={"","CarPlay: identification and authentication",
        "CarPlay: setting up the screen","CarPlay: waiting for the picture",
        "ready","ready","CarPlay: connecting to the iPhone",""};
    put(step,steps[next]);
}
static unsigned status(bool *running){
    g_phoneKind=2;*running=false;
    const char* state=phase==Detached?"state=waiting_for_phone":
        (phase==Ready||phase==Lost)?"state=running":"state=connecting";
    return statusText(state,running);
}
static bool tick(){
    char cmd[24]={0};
    int fd=open(command,O_RDONLY);
    if(fd>=0){
        int n=read(fd,cmd,sizeof(cmd)-1);close(fd);
        if(n>0 && strchr(cmd,'\n')){
            unlink(command);
            cmd[strcspn(cmd,"\r\n")]=0;
            if(!strcmp(cmd,"connect")||!strcmp(cmd,"cycle")){
                cycle=!strcmp(cmd,"cycle")?First:Manual;
                change(Pairing);return true;
            }
            if(!strcmp(cmd,"open") && phase==Ready){
                unlink(kLeave);
                // Enter the native connection page first. A direct jump to
                // the last TerminalUI from MENU can be ignored by iDrive.
                change(Restoring);return true;
            }else if(!strcmp(cmd,"disconnect")){
                cycle=Manual;change(Detached);
            }else if(!strcmp(cmd,"loss") && phase==Ready){
                cycle=Manual;change(Lost);
            }else if(!strcmp(cmd,"recover") && phase==Lost){
                cycle=Manual;change(Restoring);return true;
            }
        }
    }
    const long long t=now_ms()-since;
    switch(phase){
    case Pairing:if(t>=1600)change(Setup);break;
    case Setup:if(t>=1250)change(FirstFrame);break;
    case FirstFrame:case Restoring:if(t>=1250)change(Ready);break;
    case Ready:
        if(!shown && t>=12500)cycle=Manual;  // leave the Open button available
        if(cycle!=Manual && shown && now_ms()-shown>=3500){
            if(cycle==First)change(Lost);else change(Detached);
        }
        break;
    case Lost:if(cycle==First && t>=3500){cycle=Second;change(Restoring);return true;}break;
    case Detached:if(t>=2400)change(Idle);break;
    default:break;
    }
    return false;
}
static void report(bool focused){
    const bool layer=phase==Ready && focused && access(kHidden,F_OK)!=0;
    if(layer){
        attempts=0;
        if(!shown)shown=now_ms();
    }
    int code=100*cycle+10*phase+layer;
    static int last=-1;
    static long long sent=0;
    if(code==last && now_ms()-sent<1500)return;
    char b[48];int n=snprintf(b,sizeof b,"\n@@PHONE:%d:%d:%d@@\n",phase,cycle,layer?1:0);
    // fd 3 is the simulator's console, passed separately from the HMI log.
    if(write(3,b,n)==n){last=code;sent=now_ms();}
}
}
