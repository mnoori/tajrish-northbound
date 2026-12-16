#include "Tehran.h"
#include "Engine/Engine.h"
#include "GameFramework/GameUserSettings.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "UnrealClient.h"
using namespace TJ;
using Page=EPage;
using B=EBeat;

void FTehran::Load(){
    ProfileName=bTesting?(Flag(TEXT("TJProfile"))?FPaths::Combine(ShotPath,TEXT("test-profile.ini")):FString()):
        FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Northbound.ini"));
    FString S;
    FString SourceProfile=ProfileName;
    if(!bTesting&&!IFileManager::Get().FileExists(*SourceProfile))
        SourceProfile=FPaths::Combine(FPaths::ProjectSavedDir(),TEXT("Driver.ini"));
    if(!SourceProfile.IsEmpty()&&FFileHelper::LoadFileToString(S,*SourceProfile)){
        auto Val=[&](const TCHAR* K,double V,double Lo,double Hi){
            FParse::Value(*S,K,V);
            return FMath::IsFinite(V)?FMath::Clamp(V,Lo,Hi):Lo;
        };
        auto& A=Pref;
        Rain.bSelected=Val(TEXT("Showers="),0.,0.,1.)>.5;
        A.Language=int(Val(TEXT("Language="),0,0,1));
        A.Done=int(Val(TEXT("Solved="),0,0,3));A.LastPath=int(Val(TEXT("Previous="),0,0,2));
        A.BookPath=int(Val(TEXT("Branch="),0,0,2));A.Bookmark=int(Val(TEXT("Chapter="),0,0,5));
        A.Music=Val(TEXT("Music="),.72,0.,1.);A.Voice=Val(TEXT("Voice="),1.,0.,1.);
        A.Effects=Val(TEXT("Effects="),.88,0.,1.);A.Sense=Val(TEXT("Speed="),1.,.35,2.4);
        A.Best=Val(TEXT("Best="),0.,0.,1.e5);
        A.Guide=Val(TEXT("Assist="),1,0,1)>.5;A.Mirror=Val(TEXT("Reflections="),1,0,1)>.5;
        A.Radio=Val(TEXT("Radio="),1,0,1)>.5;
        A.Clock=int(Val(TEXT("Wonder="),0,0,3));A.Motion=int(Val(TEXT("Motion="),1,0,1));
        A.Quality=int(Val(TEXT("Quality="),2,0,3));A.Lens=int(Val(TEXT("Camera="),0,0,2));
        A.Subtitles=int(Val(TEXT("Captions="),1,0,2));A.Photos=int(Val(TEXT("Album="),0,0,63));
    }
    if(Flag(TEXT("TJFA")))Pref.Language=1;
    Pref.Done=int32(Number(TEXT("TJDone="),Pref.Done));
    Pref.Quality=int32(FMath::Clamp(Number(TEXT("TJQuality="),Pref.Quality),0.,3.));
}
void FTehran::Save(int32 Chapter){
    auto& A=Pref;
    if(Chapter>=0){
        A.Bookmark=Chapter;
        A.BookPath=Chapter?Story.Path:0;
    }
    if(ProfileName.IsEmpty())return;
    const FString Text=FString::Printf(TEXT("[Tajrish]\nLanguage=%d\nSolved=%d\nPrevious=%d\nChapter=%d\nBranch=%d\n")
      TEXT("Music=%.2f\nEffects=%.2f\nVoice=%.2f\nSpeed=%.2f\nAssist=%d\nCamera=%d\nMotion=%d\n")
      TEXT("Reflections=%d\nWonder=%d\nQuality=%d\nCaptions=%d\nBest=%.6f\nAlbum=%d\nShowers=%d\nRadio=%d\n"),
        A.Language,A.Done,A.LastPath,A.Bookmark,A.BookPath,A.Music,A.Effects,A.Voice,A.Sense,int(A.Guide),A.Lens,A.Motion,
        int(A.Mirror),A.Clock,A.Quality,A.Subtitles,A.Best,A.Photos,int(Rain.bSelected),int(A.Radio));
    FString Temporary=ProfileName+TEXT(".tmp");
    if(FFileHelper::SaveStringToFile(Text,*Temporary,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM))
        IFileManager::Get().Move(*ProfileName,*Temporary,true);
}
void FTehran::SetViewBudget(bool Force){
    if(!PC||!FApp::CanEverRender())return;
    int32 X=0,Y=0;
    PC->GetViewportSize(X,Y);
    if(X<64||Y<64)return;
    if(!Force&&LastView==FIntPoint(X,Y))return;
    LastView=FIntPoint(X,Y);
    // Scale only the 3D scene. The canvas, type atlas and UMG remain at the
    // actual output resolution. Preserve the aspect ratio for 16:10 screens.
    const int32 Detail=Pref.Quality;
    double Pixels=1920.*1200.;
    if(Detail==0)Pixels=1792.*1120.;
    const double Ratio=Detail>=3?1.:FMath::Min(1.,FMath::Sqrt(Pixels/(double(X)*Y)));
    const double Pct=FMath::Clamp(Number(TEXT("TJOutputScale="),Ratio*100.),25.,100.);
    if(auto* Var=IConsoleManager::Get().FindConsoleVariable(TEXT("r.SecondaryScreenPercentage.GameViewport")))
        Var->Set(float(Pct),ECVF_SetByCode);
    if(bTesting)UE_LOG(LogTemp,Display,TEXT("TJ :: output %d x %d 3D scale %.2f detail %d"),X,Y,Pct,Detail);
}
void FTehran::Sync(){
    Player.Sensitivity=Pref.Sense;Player.bGuided=Pref.Guide;Player.bMirror=Pref.Mirror;
    Cast.MusicLevel=Pref.Music;Cast.VoiceLevel=Pref.Voice;Cast.FXLevel=Pref.Effects;
    auto Set=[](const TCHAR* Name,float X){
        if(auto* Var=IConsoleManager::Get().FindConsoleVariable(Name))Var->Set(X,ECVF_SetByCode);
    };
    int32 I=Pref.Quality;
    auto& Blend=View.PostProcessSettings.WeightedBlendables.Array;
    if(!Blend.IsEmpty())Blend[0].Weight=I>0?1.f:0.f;
    SetViewBudget(true);
    Set(TEXT("r.HairStrands.SkyLighting"),float(Number(TEXT("TJHairSky="),0.)));
    Set(TEXT("r.ScreenPercentage"),I==0?65.f:I==1?82.f:100.f);
    Set(TEXT("r.AntiAliasingMethod"),float(Number(TEXT("TJAA="),I>=2?4:2)));
    Set(TEXT("r.SSR.Quality"),I==0?0.f:I==1?2.f:3.f);
    Set(TEXT("r.Shadow.CSM.MaxCascades"),I==0?2.f:I==1?3.f:4.f);
    Set(TEXT("r.Shadow.MaxCSMResolution"),I==0?1024.f:2048.f);
}
void FTehran::SetMouse(bool Mouse){
    if(Menu.bMouse==Mouse)return;
    Menu.bMouse=Mouse;Menu.Hot=-1;Menu.Cursor=FVector2D(-1.);
    if(bTesting)return;
    PC->bShowMouseCursor=Mouse;
    if(Mouse){
        FInputModeGameAndUI Mode;
        Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock).SetHideCursorDuringCapture(false);
        PC->SetInputMode(Mode);
        PC->CurrentMouseCursor=EMouseCursor::Default;
    }else{
        PC->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
    }
}
void FTehran::Open(EPage Next){
    auto& U=Menu;
    if(Next==Page::Map||Next==Page::Options||Next==Page::Guide||Next==Page::Notes||Next==Page::Quit)U.From=U.Page;
    U.Page=Next;U.In=0.;U.Row=0;U.Hot=-1;U.Sub=0;U.Tween=0.;U.Prior=-1;U.After=.136;
    bPaused=(Next!=Page::Hidden&&Next!=Page::Home&&Next!=Page::Results&&!Story.Main());
    Cast.Hold(bPaused||bPhoto);
    SetMouse(Next!=Page::Hidden);
    UpdateMenu();
    if(Next==Page::Map&&Menu.Rows.Num()){
        Player.Bike.Choice=Player.Bike.Active;
        U.Row=NearestPlace();Region=Places[U.Row].Sheet;U.Moved=0.;
    }
}
void FTehran::UpdateMenu(){
    auto& A=Menu.Rows;A.Reset();
    switch(Menu.Page){
    case Page::Home:
        if(Pref.Bookmark)A.Add(TEXT("continue"));
        A.Append({TEXT("story"),TEXT("market"),TEXT("garden"),TEXT("explore"),TEXT("trial"),TEXT("options"),TEXT("guide"),TEXT("quit")});
        break;
    case Page::Pause:
        A.Add(TEXT("resume"));
        if(Story.Free()&&!Story.bMovie&&Places.Num())A.Add(TEXT("map"));
        if(Story.Free()&&!Story.bMovie)A.Add(Rain.bSelected?TEXT("clear"):TEXT("shower"));
        A.Append({TEXT("guide"),TEXT("options")});
        if(Story.Story()&&Pref.Bookmark>0)A.Add(TEXT("checkpoint"));
        if(Story.Sprint())A.Add(TEXT("retry"));
        A.Add(TEXT("menu"));break;
    case Page::Map:
        for(int I=0;I<Places.Num();++I)A.Add(FString::Printf(TEXT("stop%d"),I));
        break;
    case Page::Options:
        A.Append({TEXT("language"),TEXT("captions"),TEXT("music"),TEXT("voices"),TEXT("effects"),TEXT("sensitivity"),
            TEXT("assist"),TEXT("mirror"),TEXT("motion"),TEXT("detail"),TEXT("back")});break;
    case Page::Guide:A.Add(TEXT("back"));break;
    case Page::Results:
        A.Append({Story.Story()?TEXT("another"):TEXT("retry"),TEXT("explore"),TEXT("menu")});break;
    case Page::Quit:A.Append({TEXT("back"),TEXT("exit")});break;
    default:break;
    }
    Menu.Listed=A.Num();Menu.Row=FMath::Clamp(Menu.Row,0,FMath::Max(0,A.Num()-1));
}
void FTehran::Submit(int32 Row,int Adjust){
    if(!Menu.Rows.IsValidIndex(Row))return;
    const FString K=Menu.Rows[Row];
    Sound(TEXT("Open"),.73);
    if(Menu.Page==Page::Map){Travel(Row);return;}
    if(K==TEXT("back"))Open(Menu.From);
    else if(K==TEXT("map"))Open(Page::Map);
    else if(K==TEXT("shower")||K==TEXT("clear")){Rain.Switch(*this);Open(Page::Hidden);}
    else if(K==TEXT("story"))Begin(ERun::Story);
    else if(K==TEXT("another"))Begin(ERun::Story);
    else if(K==TEXT("continue")||K==TEXT("checkpoint"))Begin(ERun::Story,Pref.Bookmark);
    else if(K==TEXT("market"))Bazaar();
    else if(K==TEXT("garden"))WalkFerdows();
    else if(K==TEXT("explore"))Begin(ERun::Explore);
    else if(K==TEXT("trial")||K==TEXT("retry"))Begin(ERun::Sprint);
    else if(K==TEXT("options"))Open(Page::Options);
    else if(K==TEXT("guide"))Open(Page::Guide);
    else if(K==TEXT("resume"))Open(Page::Hidden);
    else if(K==TEXT("menu"))Begin(ERun::Title);
    else if(K==TEXT("quit"))Open(Page::Quit);
    else if(K==TEXT("exit"))Quit();
    else{
        int X=Adjust==0?1:Adjust;
        auto Scale=[&](double V,double Step,double A,double Z){
            double N=V+Step*X;
            if(Adjust==0&&N>Z+.001)N=A;
            return FMath::Clamp(N,A,Z);
        };
        if(K==TEXT("language"))Pref.Language=1-Pref.Language;
        else if(K==TEXT("captions"))Pref.Subtitles=(Pref.Subtitles+3+X)%3;
        else if(K==TEXT("music"))Pref.Music=Scale(Pref.Music,.1,0,1);
        else if(K==TEXT("voices"))Pref.Voice=Scale(Pref.Voice,.1,0,1);
        else if(K==TEXT("effects"))Pref.Effects=Scale(Pref.Effects,.1,0,1);
        else if(K==TEXT("sensitivity"))Pref.Sense=Scale(Pref.Sense,.15,.4,2.2);
        else if(K==TEXT("assist"))Pref.Guide=!Pref.Guide;
        else if(K==TEXT("mirror"))Pref.Mirror=!Pref.Mirror;
        else if(K==TEXT("motion"))Pref.Motion=1-Pref.Motion;
        else if(K==TEXT("detail"))Pref.Quality=(Pref.Quality+X+4)%4;
        Sync();Save();
    }
}
void FTehran::Quit(){
    Save();
    UKismetSystemLibrary::QuitGame(D,PC,EQuitPreference::Quit,false);
}
bool FTehran::Navigate(double Dt){
    if(Story.Test())return false;
    auto& U=Menu;
    U.In+=Dt;U.After-=Dt;U.Tween+=Dt;
    if(Hit(EKeys::Gamepad_Special_Right)||Hit(EKeys::Gamepad_FaceButton_Bottom)||Hit(EKeys::Gamepad_DPad_Down)
        ||Down(EKeys::Gamepad_RightTrigger)||FMath::Abs(PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY))>.22)
        U.bPad=true;
    if(Hit(EKeys::W)||Hit(EKeys::Up)||Hit(EKeys::Enter)||Hit(EKeys::LeftMouseButton))U.bPad=false;
    const bool Escape=Hit(EKeys::Escape)||Hit(EKeys::Gamepad_Special_Right);
    if(Hit(EKeys::L)||Hit(EKeys::Gamepad_Special_Left)){
        Pref.Language=1-Pref.Language;Save();Sound(TEXT("Tick"));
    }
    if(bPhoto&&Photo.bArmed&&!FScreenshotRequest::IsScreenshotRequested())Expose();
    const bool Snap=Hit(EKeys::P)||(Hit(EKeys::Gamepad_DPad_Down)&&!Market.Busy());
    const bool MapKey=Hit(EKeys::M)||Hit(EKeys::Gamepad_RightThumbstick);
    if(Hit(EKeys::Gamepad_RightThumbstick))U.bPad=true;
    if(MapKey&&U.After<=0.&&!bPhoto&&Places.Num()){
        if(U.Page==Page::Map){Open(U.From);return true;}
        if(U.Page==Page::Home||(Story.Free()&&!Story.bMovie&&(U.Page==Page::Pause||U.Page==Page::Hidden))){
            Sound(TEXT("Open"),.73);Open(Page::Map);return true;
        }
    }
    if(U.Page!=Page::Hidden){
        if(U.After>0)return true;
        if(Escape||Hit(EKeys::Gamepad_FaceButton_Right)){
            if(U.Page==Page::Home)Open(Page::Quit);
            else if(U.Page==Page::Pause)Open(Page::Hidden);
            else if(U.Page==Page::Results)Begin(ERun::Title);
            else Open(U.From);
            return true;
        }
        float MX=0,MY=0;
        if(PC->GetMousePosition(MX,MY)&&!bTesting){
            const FVector2D P(MX,MY);
            if(FVector2D::DistSquared(P,U.Cursor)>2.){
                if(U.Cursor.X>=0.)U.Moved=.10;
                U.Cursor=P;
            }
        }
        int32 Old=U.Row;
        if(U.Moved>0.&&U.Hot>=0&&U.Hot<U.Listed)U.Row=U.Hot;
        U.Moved-=Dt;
        bool Options=U.Page==Page::Options;
        const double Axis=PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
        int32 Step=!U.bStick&&FMath::Abs(Axis)>.65?(Axis>0.?-1:1):0;U.bStick=FMath::Abs(Axis)>.44;
        if(Hit(EKeys::W)||Hit(EKeys::Up)||Hit(EKeys::Gamepad_DPad_Up))Step=-1;
        if(Hit(EKeys::S)||Hit(EKeys::Down)||Hit(EKeys::Gamepad_DPad_Down))Step=1;
        int32 N=FMath::Max(1,U.Listed);
        if(Step){U.Row=(U.Row+Step+N)%N;U.Moved=0.;}
        if(Old!=U.Row&&U.Page==Page::Map&&Places.IsValidIndex(U.Row))Region=Places[U.Row].Sheet;
        if(Old!=U.Row){U.Prior=Old;U.Tween=0.;Sound(TEXT("Tick"),.55);}
        const bool Click=Hit(EKeys::LeftMouseButton);
        if(U.Page==Page::Map&&Places.IsValidIndex(U.Row)&&Places[U.Row].Drive&&
           (Hit(EKeys::X)||Hit(EKeys::Gamepad_FaceButton_Left)||(Click&&U.Hot>=138&&U.Hot<=140))){
            const bool Ride=Click&&U.Hot>=139?U.Hot==140:!Player.Bike.Choice;
            if(Player.Bike.Choice==Ride)return true;
            Player.Bike.Choice=Ride;
            Sound(TEXT("Tick"),.71,Player.Bike.Choice?1.21:.91);
            return true;
        }
        if(Click&&U.Hot>=0&&U.Hot<U.Listed){U.Row=U.Hot;Submit(U.Row,U.Sub);return true;}
        if(Click&&U.Hot==110){Open(Page::Map);Sound(TEXT("Open"),.73);return true;}
        if(Click&&U.Hot==111){Open(U.From);return true;}
        if(Click&&U.Hot>=120&&U.Hot<123){TurnPage(U.Hot-120);return true;}
        if(Click&&U.Hot==100){Pref.Language=1-Pref.Language;Save();Sound(TEXT("Tick"));}
        int Direction=0;
        if(Hit(EKeys::Left)||Hit(EKeys::A)||Hit(EKeys::Gamepad_DPad_Left))Direction=-1;
        if(Hit(EKeys::Right)||Hit(EKeys::D)||Hit(EKeys::Gamepad_DPad_Right))Direction=1;
        if(U.Page==Page::Map&&Direction){TurnPage((Region+3+Direction)%3);return true;}
        if(Select()||(Options&&Direction&&U.Row<U.Listed-1))Submit(U.Row,Direction);
        return true;
    }
    if(bPhoto&&(Escape||Snap||Hit(EKeys::Gamepad_FaceButton_Right))){
        bPhoto=false;Wonder=Photo.Base;Hour.Camera=-1;Hour.Notice=0.;
        View.PostProcessSettings.AutoExposureBias=0.;Cast.Hold(false);
        Player.bCameraSeed=true;EntryLock=.22;UpdateRide(.0);return true;
    }
    if(bPhoto){
        SetShot(Dt);return true;
    }
    if(Escape&&(Book.Busy()||Market.Busy()))return false;
    if(Escape){
        Open(Page::Pause);return true;
    }
    if(Snap&&!Story.Sprint()&&!Story.bChoice){
        Photo=FCameraWalk();Photo.Rot=Aim;Photo.Focal=Fov;Photo.Base=Wonder;
        Photo.Start=Photo.Pos=Eye;
        if(!Player.bOnFoot&&Player.Lens!=1&&!Story.bMovie)
            Photo.Start=Photo.Pos=Player.Motion.Center(Road)-Forward(Player.Motion.Heading(Road))*5.15+FVector(0,0,2.2);
        bPhoto=true;Cast.Hold(true);UpdateRide(0.);
        return true;
    }
    return false;
}
