#include "Tehran.h"
#include "Engine/Canvas.h"
#include "UnrealClient.h"
using namespace TJ;
using B=EBeat;
void FTehran::Paint(ATajrishHUD* Hud,UCanvas* Canvas){
    if(bLab||bNoHUD||!Canvas||Canvas->SizeY<1||Canvas->SizeX<1)return;
    FGraphics Page(Canvas,*this);
    Page.Show();
}
void FGraphics::Show(){
    if(U.Page!=EPage::Hidden)MainMenu();
    else if(World.bPhoto){if(!World.Photo.bArmed&&World.Photo.bHUD)Photograph();}
    else if(!J.Test()&&U.bShow){
        if(J.bMovie){
            const double H=Height*.073;
            Quad(0,0,Width,H,Color::Black);Quad(0,Height-H,Width,H,Color::Black);
            if(World.Garden.Showing())
                Label(TEXT("text.screening"),57.,H*.53,Fa?31.:23.,Amber);
            if(J.Beat!=B::Confirm&&J.Beat!=B::Record)
                Hint(U.bPad?TEXT("A"):TEXT("SPACE"),TEXT("skip"),Width-57,H*.53,20.,1.);
        }
        Stage();
        World.Mail.Draw(*this);
        Dialogue();
        Captions();
    }
    if(U.Page==EPage::Hidden&&((World.bPhoto&&World.Photo.bHUD&&!World.Photo.bArmed)||(!World.bPhoto&&U.bShow&&!J.bMovie)))LampClock();
    if(J.Fade>0)Quad(0,0,Width,Height,A1(Ink,J.Fade));
    if(World.Frame<33&&J.Main())Quad(0,0,Width,Height,A1(Shade,1.-Ease((World.Frame-9.)/23.)));
}
void FGraphics::Captions(){
    auto& V=World.Cast;
    if(!V.Current||A.Subtitles==0)return;
    bool Dual=A.Subtitles==2;
    double X=CX,Y=Height-(J.bMovie?169.:J.Beat==B::Chime?159.:147.);
    if(J.Beat==B::Scan||J.Beat==B::Download)Y-=33.;
    if(J.Beat==B::Chime)Y=Height-105.;
    const FString Name=TEXT("name.")+V.Current->Actor,Text=TEXT("vo.")+V.Active.Key;
    Color Accent=Amber;
    if(V.Current->Actor==TEXT("R")||V.Current->Actor==TEXT("D"))Accent=Mint;
    if(V.Current->Actor==TEXT("P")||V.Current->Actor==TEXT("X"))Accent=Paper;
    const double S=Fa?38.:34.;
    const double W=FMath::Min(1140.,WidthOf(Text,S));
    const double W2=Dual?FMath::Min(1140.,WidthOf(Text,Fa?28.:32.,1-A.Language)):0.;
    double Wmax=FMath::Max(154.,FMath::Max(W,W2));
    if(Dual)Y-=38.;
    const double Left=X-Wmax*.5-29,Top=Y-67.;
    Quad(Left,Top,Wmax+58.,Dual?135.:99.,A1(Shade,.83));
    Quad(X-18.,Top-1.,36.,2.5,Accent);
    Label(Name,X,Y-40.,Fa?26.:20.,Accent,.5,387.);
    Label(Text,X,Y,S,Paper,.5,W);
    if(Dual)Label(Text,X,Y+43.,Fa?28.:32.,Fog,.5,W2,1-A.Language);
}

