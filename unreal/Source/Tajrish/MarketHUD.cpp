#include "Tehran.h"
#include "Graphics.h"
using namespace TJ;

void FGraphics::Stall(){
    auto& B=World.Market;B.Panel=V2(Width,Height);
    if(!B.Trading||B.Lean<.87)return;
    const bool Moving=B.Swap>=0;
    const double Side=Fa?-1.:1.;
    const double Left=Fa?Width-48.:48.;
    const double Edge=Fa?1.:0.;
    const double Top=39.;
    auto Card=[&](double W,double H,double X,double Y,Color Mark){
        Quad(X-Edge*W,Y,W,H,A1(Ink,.864));
        Quad(X-Edge*5.,Y,5.,H,Mark);
    };
    auto Phrase=[&](const FString& K,double Offset,double Y,double Sz,Color Col,double W){
        return Label(K,Left+Offset*Side,Top+Y,Sz,Col,Edge,W);
    };
    const Color Leaf=Hex(TEXT("8ef1a0"));
    const Color Accent=B.Won?Leaf:Amber;
    Card(399.,154.,Left,Top,Accent);
    Phrase(TEXT("weigh.title"),24.,34.,32.,Paper,264.);
    for(int J0=0;J0<3;++J0){
        const double X=Left+Side*(311.+26.*J0);
        if(B.Orders&(1<<J0))Star(X,Top+34.,9.68,Leaf);
        else if(B.Round==J0)Dot(X,Top+34.,6.6,Amber);
        else Circle(X,Top+34.,5.7,A1(Paper,.481),1.7);
    }
    Line(Left+23.*Side,Top+61.,Left+376.*Side,Top+61.,A1(Fog,.41),1.26);
    const int32 Measured=FMath::Max(0,FMath::RoundToInt(B.Reading));
    const int32 Change=B.Goal()-B.Load;
    auto Weight=[&](int32 Value,double X,double Y,double Sz,Color Col){
        const auto Number=FString::FromInt(Value);
        const double W=Counter(Number,X,Y,Sz,Col,Edge);
        Label(TEXT("weigh.g"),X+Side*(W+7.),Y+.041*Sz,.659*Sz,Col,Edge,76.);
    };
    Phrase(TEXT("weigh.order"),24.,86.,21.,Fog,141.);
    Phrase(TEXT("weigh.pan"),204.,86.,21.,Fog,157.);
    Weight(B.Goal(),Left+24.*Side,Top+122.,40.,Amber);
    Weight(Measured,Left+204.*Side,Top+122.,40.,B.Load>B.Goal()?Peach:Leaf);
    if(!Moving&&!B.Won&&Change!=0){
        const Color Note=B.Load==0?Paper:(Change>0?Mint:Peach);
        const double Y=Top+184.;
        const FString Text=B.Load==0?TEXT("weigh.select"):(Change>0?TEXT("weigh.more"):TEXT("weigh.less"));
        const double W=FMath::Min(398.,WidthOf(Text,23.)+(B.Load==0?48.:179.));
        Quad(Left-W*Edge,Y-24.,W,49.,A1(Ink,.758));
        double End=Phrase(Text,25.,184.,23.,Note,W-41.);
        if(B.Load!=0)Weight(FMath::Abs(Change),Left+Side*(End+43.),Y,28.,Note);
    }
    if(B.Won){
        const auto Message=B.Orders==7?TEXT("weigh.win"):TEXT("weigh.solved");
        const double W=WidthOf(Message,39.)+151.;
        const double Y=Height-176.;
        Quad(CX-.5*W,Y-42.,W,83.,A1(Ink,.904));
        Star(CX-.5*W+35.,Y,13.,Amber);Star(CX+.5*W-35.,Y,13.,Amber);
        Label(Message,CX,Y,39.,Leaf,.5);
    }else{
        for(int32 I=0;I<8;++I){
            if(B.Swap==I)continue;
            V2 Screen=B.Spot(World,I);
            bool Queued=B.Queued==I;
            bool Selected=B.Choice==I&&!Moving;
            const Color Col=Queued?Mint:(Selected?Amber:(B.At(I)?Leaf:Paper));
            if(Selected||Queued){
                const double Radius=B.Goods[I].Radius*1046.+7.;
                Circle(Screen.X,Screen.Y,Radius,A1(Col,.901),2.7,12.,168.);
                Circle(Screen.X,Screen.Y,Radius,A1(Col,.901),2.7,192.,348.);
            }
            auto LabelAt=Screen+V2(I<4?-18.:18.,-42.);
            if(LabelAt.X<20.||LabelAt.X>Width-20.||LabelAt.Y<20.||LabelAt.Y>Height-95.)continue;
            const double R=Selected||Queued?19.:16.6;
            Dot(LabelAt.X,LabelAt.Y,R+1.7,A1(Ink,.866));
            if(Queued||Selected)Dot(LabelAt.X,LabelAt.Y,R,Col);
            else Circle(LabelAt.X,LabelAt.Y,R,A1(Col,.901),1.73);
            Counter(FString::FromInt(I+1),LabelAt.X,LabelAt.Y,Selected?28.:24.,Selected||Queued?Ink:Col,.5);
        }
        if(B.Aiming&&!U.bPad){
            const auto Pos=B.Pointer;
            Circle(Pos.X,Pos.Y,8.3,Ink,3.7);Circle(Pos.X,Pos.Y,8.3,Paper,1.85);
            Dot(Pos.X,Pos.Y,2.,B.Hover>=0?Amber:Paper);
        }
    }
    const auto Action=B.Won?(B.Orders==7?TEXT("moregame"):TEXT("morefruit")):
        Moving?TEXT("heldfruit"):(B.At(B.Choice)?TEXT("pullfruit"):TEXT("movefruit"));
    struct Pair{FString K,V;};
    TArray<Pair> H;
    if(!B.Won){
        if(!U.bPad)H.Add({TEXT("1 – 8"),TEXT("pickone")});
        H.Add({U.bPad?TEXT("D-PAD"):TEXT("A D"),TEXT("pluck")});
    }
    H.Add({U.bPad?TEXT("A"):TEXT("ENTER"),Action});
    H.Add({U.bPad?TEXT("B"):TEXT("F"),TEXT("passfruit")});
    double W=-31.;
    for(const auto& E:H)W+=Hint(E.K,E.V,0.,0.,25.,0.,false)+31.;
    double X=CX-W*.5;
    Quad(X-22.,Height-95.,W+44.,67.,A1(Ink,.889));
    for(int32 J0=0;J0<H.Num();++J0){
        const auto& E=H[Fa?H.Num()-1-J0:J0];
        X+=Hint(E.K,E.V,X,Height-61.,25.)+31.;
    }
}
