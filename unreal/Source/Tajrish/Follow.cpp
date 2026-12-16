#include "Tehran.h"
#include "Local.h"
using namespace TJ;
void FGraphics::Speak(){
    auto* S=World.StreetTalk.Get();
    if(!S||!S->Active())return;
    const auto& Q=S->Scene;
    if(!S->CanAnswer()){
        if(Q.Time>.52&&!Q.Answered)
            Hint(U.bPad?TEXT("B"):TEXT("F"),TEXT("leave"),Width-61.,Height-64.,22.,1.);
        return;
    }
    const int N=Q.Choices.Num();
    const double Target=Fa?33.:28.;
    const double Span=518.,Row=63.;
    const double X=Fa?53.:Width-Span-53.;
    const double Y=Height-107.-Row*N-65.+(A.Motion?(1.-Ease(Q.Wait/.264))*16.:0.);
    const double TextX=Fa?X+Span-87.:X+86.;
    Quad(X,Y,Span,62.+Row*N,A1(Shade,.915));
    Quad(X,Y,Span,2.7,Mint);
    const FString Name=TEXT("name.")+Q.Actor;
    Label(Name,Fa?X+Span-24:X+24,Y+31.,Fa?28.:23.,Mint,Fa?1.:0.,Span*.41);
    Label(Q.Who==World.Shop.Baker?TEXT("pastry.ask"):TEXT("street.ask"),Fa?X+24.:X+Span-24,Y+31.,Fa?23.:18.,Fog,Fa?0.:1.,Span*.52);
    const TCHAR* Keys[]={TEXT("1"),TEXT("2"),TEXT("3")};
    const TCHAR* Pad[]={TEXT("LB"),TEXT("RB"),TEXT("A")};
    for(int32 I=0;I<N;I++){
        const double LineY=Y+61.+Row*I;
        const int32 Id=Q.Choices[I];
        Line(X+19.,LineY,X+Span-19.,LineY,A1(Fog,.237),1.09);
        Button(U.bPad?Pad[I]:Keys[I],Fa?X+Span-58.:X+19.,LineY+Row*.5,34.,Id>=0?Amber:Paper);
        const auto Message=Id< -1?FString::Printf(TEXT("pastry.%d"),-Id-2):Id>=0?FString::Printf(TEXT("ask.%d"),Id):FString(TEXT("street.memory"));
        Label(Message,TextX,LineY+Row*.5,Target,Paper,Fa?1.:.0,Span-111.);
    }
    const auto K=U.bPad?TEXT("B"):TEXT("F");
    const double W=Hint(K,TEXT("leave"),0,0,23.,0.,false);
    const double StopX=Fa?X+Span-W-38.:X;
    Quad(StopX,Height-92.,W+38.,52.,A1(Ink,.84));
    Hint(K,TEXT("leave"),StopX+19.,Height-66.,23.);
}
void FGraphics::WalkGuide(){
    auto* S=World.StreetTalk.Get();
    if(!S||!World.Player.bOnFoot||!J.Free()||S->Active())return;
    if(World.Compass<0&&S->Found<=0.)return;
    const bool Done=S->Found>0.;
    const bool Lost=World.Trail.IsEmpty()&&!Done;
    const double Y=World.Hour.Notice>0.?176.:84.;
    const double X=Width-514.;
    const double W=459.;
    const Color Accent=Lost?Peach:Mint;
    Quad(X,Y-39.,W,88.,A1(Shade,.871));
    Quad(X,Y-39.,4.,88.,Accent);
    const FString Key=Lost?FString(TEXT("street.rejoin")):World.NextName;
    const double Left=Fa?X+W-19.:X+23.;
    Label(Key,Left,Y-11.,Fa?30.:25.,Paper,Fa?1.:0.,W-159.);
    if(Done){
        Label(TEXT("street.here"),Left,Y+26.,Fa?25.:20.,Mint,Fa?1.:0.,237.);
        Ray(X+(Fa?45.:W-43.),Y+5.,23.,Amber,19.*S->Found);
        return;
    }
    Hint(U.bPad?TEXT("LEFT"):TEXT("Q"),TEXT("clear"),Fa?X+W-19.:X+24.,Y+25.,18.,Fa?1.:0.);
    if(Lost)return;
    const FString Meters=FString::FromInt(FMath::CeilToInt32(World.Remaining));
    const double At=Fa?X+123.:X+W-22.;
    const double LS=WidthOf(TEXT("text.m"),20.);
    Label(TEXT("text.m"),At,Y-6.,20.,Accent,1.);
    Counter(Meters,At-LS-6.,Y-9.,35.,Accent,1.);
    const double Slope=CX/FMath::Tan(.5*Rad(World.Fov));
    const auto& Path=World.Trail;
    const auto From=World.Player.Foot;
    const double First=FVector::Dist2D(From,Path[0].P);
    auto Target=World.NextTurn;
    if(First>1.87)Target=Path[0].P;
    const auto To=World.Aim.UnrotateVector(Target-From);
    if(To.X<.57||FMath::Abs(To.Y)>To.X*.622){
        // The first turn may be behind the walker at the end of a conversation.
        const double Dir=To.Y>0.?1.:-1.;
        const double O=CX+Dir*Width*.414;
        const auto Z=CY+Height*.071;
        Dot(O,Z,34.,A1(Ink,.891));
        Line(O-16.*Dir,Z,O+15.*Dir,Z,Accent,3.9);
        for(auto A0:{-1.,1.})Line(O+15.*Dir,Z,O+2.*Dir,Z+13.*A0,Accent,4.);
    }
    // Short stepping stones stay on the actual stairs. They do not reveal the
    // next block through a wall. Rotate the route with the player's view.
    double Length=First,Spacing=.0;
    for(int I=0;I<Path.Num()&&Length<9.53;I++){
        if(I>0)Length+=FVector::Dist(Path[I].P,Path[I-1].P);
        if(Length<Spacing||Length<1.08)continue;
        Spacing=Length+(Path[I].Type?.464:.687);
        auto V=World.Aim.UnrotateVector(Path[I].P+FVector(0.,0.,.104)-World.Eye);
        if(V.X<=.34)continue;
        const double TX=CX+Slope*V.Y/V.X,TY=CY-Slope*V.Z/V.X;
        if(TX<98.||TX>Width-88.||TY<149.||TY>Height-115.)continue;
        const double Fade=Ease((9.53-Length)/2.5)*Ease((Length-1.04)/.824);
        const double R=FMath::Clamp(36./Length,4.,10.);
        const auto C=A.Motion?FMath::Pow(.5+.5*FMath::Cos(Length*1.675-World.Clock*3.41),3.):0.;
        Dot(TX,TY,R+2.5,A1(Ink,.72*Fade));
        Dot(TX,TY,R,A1(C>.612?Paper:Mint,(.742+.258*C)*Fade));
    }
}
