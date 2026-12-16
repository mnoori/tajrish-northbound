#include "Tehran.h"
#include "HAL/FileManager.h"
#include "UnrealClient.h"
using namespace TJ;

void FTehran::LoadCinema(){
    Garden=FCinema();
    const auto Stage=Rows(TEXT("FilmStage.tsv"));
    TArray<FString> W;
    auto V=[&](int I){return FCString::Atod(*W[I]);};
    if(Stage.Num()==0||Stage[0].ParseIntoArrayWS(W)!=4)return;
    Garden.Base=FVector(V(0),V(1),V(2));
    Garden.Heading=V(3);
    Garden.E1=Forward(V(3));Garden.E2=Right(V(3));
    for(auto& Row:Rows(TEXT("SixFilms.tsv"))){
        if(Row.ParseIntoArrayWS(W)!=5||V(0)!=Garden.Prints.Num())continue;
        Garden.Prints.Add({FVector(V(1),V(2),V(3)),V(4)});
    }
    if(bTesting&&Flag(TEXT("TJSix")))Pref.Photos=FMath::Clamp(int(Number(TEXT("TJAlbum="),0.)),0,63);
}
void FTehran::WalkFerdows(){
    Begin(ERun::Explore);
    if(!Road.Long()||OrchardWalk.Num()<3||Garden.Prints.Num()!=6)return;
    auto& P=Player;
    const double S=Road.Museum-62.67;
    P.Motion.Place(S,3.014);
    ClearTraffic();TrafficInit();
    P.bOnFoot=true;P.bCameraSeed=true;P.Foot=OrchardWalk[2];
    P.SD=GroundNear(P.Foot,Road.Museum);
    P.FootVel=FVector::ZeroVector;P.Bob=P.Bounce=0.;
    P.Yaw=Garden.Heading;P.Pitch=4.86;
    TrafficPause=.42;EntryLock=.23;
    UpdateRide(.0);TrafficDraw(.0);Viewpoint(.0);
    if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: garden %s walkable %d frames %d"),*P.Foot.ToString(),int(Walkable(P.Foot,P.SD.X)),Garden.Prints.Num());
}
double FTehran::ScreenRatio()const{
    int32 W=0,H=0;PC->GetViewportSize(W,H);
    return (W>0&&H>0)?double(W)/H:16./9.;
}
int32 FTehran::InView(bool Close)const{
    if(!Story.Free()||!Road.Long()||!Garden.Contains(Eye))return -1;
    double Best=5.;
    int32 Pick=-1;
    // Framing is measured in camera space. Both faces are original prints.
    const double Horizontal=FMath::Tan(.5*Rad(Fov)),Vertical=Horizontal/ScreenRatio();
    for(int I=0;I<Garden.Prints.Num();++I){
        const auto& A=Garden.Prints[I];
        const auto Delta=A.Center-Eye;
        double R=Delta.Size();
        if(R<.4||R>(Close?9.7:18.))continue;
        const auto Normal=Forward(A.Yaw);
        double Facing=Delta|Normal;
        if(FMath::Abs(Facing)<R*(Close?.136:.412))continue;
        const FVector Local=Aim.UnrotateVector(Delta);
        if(Local.X<.2)continue;
        const double K=Local.X,Radius=FMath::Sqrt(Local.Y*Local.Y+Local.Z*Local.Z)/K;
        if(Close){
            if(Radius>.307+.127/FMath::Max(1.,R))continue;
        }else{
            if(K*Vertical>4.976)continue;
            bool Framed=true;
            for(double X:{-.498,.498})for(double Z:{-.736,.736}){
                const auto Corner=Aim.UnrotateVector(Delta-.122*FMath::Sign(Facing)*Normal+X*Right(A.Yaw)+Z*FVector::UpVector);
                if(Corner.X<=0.||FMath::Abs(Corner.Y)>1.013*Horizontal*Corner.X||
                   FMath::Abs(Corner.Z)>1.013*Vertical*Corner.X)Framed=false;
            }
            if(!Framed)continue;
        }
        const double Score=Radius+.016*R;
        if(Score<Best){Pick=I;Best=Score;}
    }
    return Pick;
}
void FTehran::FramePrint(int Index){
    if(!Garden.Prints.IsValidIndex(Index))return;
    auto& A=Garden.Prints[Index];
    auto& C=Photo;C=FCameraWalk();
    C.Base=Wonder;C.Start=Eye;
    // Work from the path, clear of the flower boxes. A physical 35 mm lens
    // gate is matched to the screen so tall and wide monitors see the title.
    const double Distance=3.122;
    const FVector Target=A.Center-FVector(0,0,.139);
    C.Pos=Target+Forward(A.Yaw)*Distance;
    C.Rot=(Target-C.Pos).Rotation();
    C.Focal=FMath::Clamp(2.*Deg(FMath::Atan(1.47*ScreenRatio()/(Distance-.131))),35.,108.);
    C.Subject=Index;Eye=C.Pos;Aim=C.Rot;Fov=C.Focal;
    bPhoto=true;Cast.Hold(true);Player.Input={};Player.FootVel=FVector::ZeroVector;
    Sound(TEXT("Open"),.54);UpdateRide(.0);
}
void FTehran::Expose(){
    auto& C=Photo;
    C.bArmed=false;C.Message=2.14;
    C.bFiled=IFileManager::Get().FileSize(*C.File)>0;
    if(C.bFiled)Mail.Photograph(C.File);
    if(Garden.Prints.IsValidIndex(C.Exposed)&&C.bFiled){
        const int Bit=1<<C.Exposed;
        C.bNovel=(Pref.Photos&Bit)==0;
        if(C.bNovel){
            Pref.Photos|=Bit;
            Save();
            Sound(Pref.Photos==63?TEXT("Resolve"):TEXT("Proof"),.78,1.+.041*C.Exposed);
        }
    }
    if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: print %d written %d album %d"),C.Exposed,int(C.bFiled),Pref.Photos);
}
void FTehran::PhotoWalk(double Dt){
    auto& G=Garden;auto& P=Player;auto& J=Story;
    G.Hover=G.Guide=-1;J.Goal.Empty();
    G.Inside=Road.Long()&&P.bOnFoot&&G.Contains(P.Foot);
    if(!G.Inside)return;
    const FVector Site=G.Local(P.Foot);
    if(G.Showing()){
        G.ShowTime+=Dt;
        Wonder=FMath::Lerp(G.Before,1.,Ease((G.ShowTime-.82)/4.74));
        const bool Skip=G.ShowTime>.62&&(Hit(EKeys::SpaceBar)||Select());
        if(G.ShowTime>22.77||Skip){
            G.ShowTime=-1.;G.Seen=true;J.bMovie=false;
            J.SunTime=-1.;Wonder=G.Before;
            J.Fade=.967;EntryLock=.569;
            P.Yaw=G.Heading+180.;P.Pitch=-7.1;
        }
        return;
    }
    const bool Up=Site.X>191.4&&FMath::Abs(Site.Y)<5.6&&Site.Z>4.055;
    if(Pref.Photos!=63){
        J.Goal=TEXT("prints");
        double Range=1.e6;
        for(int I=0;I<G.Prints.Num();I++){
            if(Pref.Photos&(1<<I))continue;
            const double D2=FVector::DistSquared2D(G.Prints[I].Center,P.Foot);
            if(D2<Range){Range=D2;G.Guide=I;}
        }
        if(G.Guide>=0)Mark(G.Prints[G.Guide].Center+FVector(0,0,1.333),nullptr,7);
    }else if(!G.Seen){
        J.Goal=Up?TEXT("project"):TEXT("terrace");
        if(!Up){
            const double S=Site.Y<0.?-1.:1.;
            const auto Step=Site.X<187.3&&Site.Z<.5?G.At(186.6,S*8.08,1.39):G.At(194.,0.,5.794);
            Mark(Step,nullptr,7);
        }
    }
    if(EntryLock>0.||Cast.Talking())return;
    if(Pref.Photos==63&&Up){
        J.Action=TEXT("project");
        if(Interact()){
            G.ShowTime=0.;G.Before=Wonder;
            J.bMovie=true;J.Action.Empty();J.bPoint=false;
            P.Input={};P.FootVel=FVector::ZeroVector;
            Sound(TEXT("Paper"),.96);
        }
        return;
    }
    G.Hover=InView(true);
    if(G.Hover<0)return;
    J.Action=TEXT("compose");
    if(G.Hover==G.Guide)J.bPoint=false;
    if(Interact())FramePrint(G.Hover);
}

void FTehran::SeventhFrame(){
    // Four camera tracks on the same axis as the building and its reflection.
    const auto& G=Garden;
    const double T=G.ShowTime;
    auto Move=[&](FVector From,FVector To,double Field,double Roll=.0){
        Eye=G.At(From.X,From.Y,From.Z);
        Aim=(G.At(To.X,To.Y,To.Z)-Eye).Rotation();
        Aim.Roll=Pref.Motion?Roll:0.;
        Fov=Field;
    };
    if(T<4.98){
        const double S=Ease(T/5.35);
        Move({194.8-4.93*S,.37+.61*S,6.074+2.41*S},{173.82,0.,1.522+.44*S},61.34-8.15*S);
    }else if(T<11.85){
        const double S=Ease((T-4.98)/7.65);
        const double A=.47-.95*S;
        const double X=11.627+3.286*S;
        Move({173.87-X*FMath::Cos(A),X*FMath::Sin(A),1.196+1.579*S},{174.,.12,2.76+4.49*S},65.2-4.34*S,-1.398*FMath::Sin(UE_DOUBLE_PI*S));
    }else if(T<16.966){
        const double S=Ease((T-11.85)/5.15);
        Move({190.263,-2.382+4.176*S,6.653+.831*S},{175.034,.0,6.54+1.784*S},61.53+7.253*S);
    }else{
        const double S=Ease((T-16.966)/5.804);
        Move({155.274-6.05*S,1.344,2.09+1.514*S},{174.6,0.,8.444+1.816*S},59.4+12.896*S);
    }
}

void FTehran::SixTest(){
    // Gameplay actions use the same pressed-key path on mouse, keyboard and pad.
    // Stations are set by the test harness. The continuous path has separate tests.
    if(Garden.Prints.Num()!=6||!Story.Free())return;
    auto Tap=[&](FKey Key){Menu.Pressed.Add(Key);};
    auto Teleport=[&](FVector Where,FVector Sight){
        double Z=Where.Z;
        const bool OnWalk=Orchard.Query(FVector2D(Where),Z);
        Where.Z=Z;
        Player.Foot=Where;Player.SD=GroundNear(Where,Road.Museum);
        Player.FootVel=FVector::ZeroVector;Player.bOnFoot=true;
        const auto Rot=(Sight-(Where+FVector::UpVector*Player.FootHeight)).Rotation();
        Player.Yaw=Rot.Yaw;Player.Pitch=Rot.Pitch;
        UE_LOG(LogTemp,Display,TEXT("TJ :: frame station %d %s on pavement %d"),Frame,*Where.ToString(),int(OnWalk));
    };
    const int Lead=int(Number(TEXT("TJGo="),105));
    int K=Frame-Lead;
    if(K<0)return;
    const int Stride=99;
    if(!Flag(TEXT("TJProject"))&&K<6*Stride){
        const int Index=K/Stride;
        const int U=K%Stride;
        const auto& A=Garden.Prints[Index];
        if(U==0)Teleport(A.Center+Forward(A.Yaw)*3.502,A.Center);
        if(U==21)Tap(Index%2?EKeys::Gamepad_FaceButton_Right:EKeys::F);
        if(U==54)Tap(Index%2?EKeys::Gamepad_FaceButton_Bottom:EKeys::Enter);
        if(U==85)Tap(Index%2?EKeys::Gamepad_FaceButton_Right:EKeys::P);
        return;
    }
    if(!Flag(TEXT("TJProject")))K-=6*Stride;
    if(K==0)Teleport(Garden.At(195.28,.0,4.355),Garden.At(174.,0.,1.));
    if(K==32){
        UE_LOG(LogTemp,Display,TEXT("TJ :: six collected mask %d action %s"),Pref.Photos,*Story.Action);
        Tap(EKeys::F);
    }
    if(K==64)UE_LOG(LogTemp,Display,TEXT("TJ :: seventh frame reached %d"),int(Garden.Showing()));
    if(K==764)UE_LOG(LogTemp,Display,TEXT("TJ :: seventh frame complete %d walk again %d"),int(Garden.Seen),int(!Story.bMovie));
}
