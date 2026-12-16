#include "Graphics.h"
#include "Tehran.h"
#include "Engine/Canvas.h"
using namespace TJ;

void FTehran::Atlas(){
    TMap<int32,UTexture2D*> Sheets;
    for(auto& Row:Rows(TEXT("type.tsv"))){
        TArray<FString> V;
        if(Row.ParseIntoArray(V,TEXT("\t"))!=8)continue;
        auto N=[&](int32 I){return FCString::Atod(*V[I]);};
        int32 Sheet=N(1);
        auto*& T=Sheets.FindOrAdd(Sheet);
        if(!T){
            FString File=FString::Printf(TEXT("/Game/Tehran/Textures/T_Atlas%d.T_Atlas%d"),Sheet,Sheet);
            T=LoadObject<UTexture2D>(nullptr,*File);
            if(!T){UE_LOG(LogTemp,Error,TEXT("TJ :: No lettering %s"),*File);return;}
            D->Keep.Add(T);
        }
        Type.Items.Add(V[0],FLetter{T,V2(N(2),N(3)),V2(N(4),N(5)),float(N(6)),float(N(7))});
    }
    UE_LOG(LogTemp,Display,TEXT("TJ :: %d captions, %d sheets"),Type.Items.Num(),Sheets.Num());
}
FGraphics::FGraphics(UCanvas* C,FTehran& Host):Canvas(C),World(Host),J(Host.Story),U(Host.Menu),A(Host.Pref){
    Scale=FMath::Min(C->SizeX/1920.,C->SizeY/1080.);
    Width=C->SizeX/Scale;Height=C->SizeY/Scale;
    CX=Width*.5;CY=Height*.5;
    X0=CX-960.;Y0=CY-540.;
    Fa=A.Language==1;
    Mouse=U.Cursor/Scale;
    Paper=Hex(TEXT("fffbef"));Amber=Hex(TEXT("ffbf38"));Mint=Hex(TEXT("81f8e3"));
    Ink=Hex(TEXT("09171e"));Shade=Hex(TEXT("050e19"));Fog=Hex(TEXT("c2d5d9"));Peach=Hex(TEXT("ff9062"));
}
const FLetter* FGraphics::Glyph(const FString& Key,int Lang){
    const auto& Items=World.Type.Items;
    if(const auto* G=Items.Find(Key))return G;
    const bool F=Lang<0?Fa:Lang==1;
    auto* T=Items.Find(Key+(F?TEXT(".f"):TEXT(".e")));
    if(!T&&!World.Type.Warnings.Contains(Key)){
        World.Type.Warnings.Add(Key);
        UE_LOG(LogTemp,Warning,TEXT("TJ :: type missing %s"),*Key);
    }
    return T;
}
void FGraphics::Quad(double X,double Y,double W,double H,Color C,double Rotation){
    if(C.A<=.0009||W<=0.||H<=0.)return;
    Canvas->K2_DrawTexture(nullptr,V2(X,Y)*Scale,V2(W,H)*Scale,V2(0.,0.),V2(1.,1.),C,BLEND_Translucent,float(Rotation));
}
void FGraphics::Mask(const FString& Key,double X,double Y,double W,double H,Color C,double Angle){
    if(C.A<=.0009)return;
    if(auto* G=Glyph(Key))Canvas->K2_DrawTexture(G->Sheet,V2(X,Y)*Scale,V2(W,H)*Scale,
        (G->Pos+V2(.53,.53))/4096.,(G->Size-V2(1.06,1.06))/4096.,C,BLEND_Translucent,float(Angle));
}
void FGraphics::Dot(double X,double Y,double R,Color C){Mask(TEXT("disc"),X-R,Y-R,2.*R,2.*R,C);}
void FGraphics::Line(double X,double Y,double X2,double Y2,Color C,double T){
    if(C.A<=.0009)return;
    V2 Delta(X2-X,Y2-Y);
    const double L=Delta.Size();
    if(L<=.01)return;
    Quad((X+X2-L)*.5,(Y+Y2-T)*.5,L+.48,T,C,Deg(FMath::Atan2(Delta.Y,Delta.X)));
}
void FGraphics::Outline(double X,double Y,double W,double H,Color C,double T){
    Quad(X,Y,W,T,C);Quad(X,Y+H-T,W,T,C);Quad(X,Y+T,T,H-2*T,C);Quad(X+W-T,Y+T,T,H-2*T,C);
}
void FGraphics::Circle(double X,double Y,double R,Color C,double T,double From,double To,int32 N){
    V2 Base(X,Y),A0=Base+V2(Forward(From))*R;
    for(int32 I=1;I<=N;I++){
        const V2 Next=Base+V2(Forward(FMath::Lerp(From,To,double(I)/N)))*R;
        Line(A0.X,A0.Y,Next.X,Next.Y,C,T);A0=Next;
    }
}
void FGraphics::Ray(double X,double Y,double R,Color C,double Tilt){
    // Two nested discs and paired sun rays, repeated at the fountain and the wings.
    const V2 Center(X,Y);
    for(int32 I=0;I<24;I++){
        V2 Dir(Forward(I*15.+Tilt));
        V2 V=Center+Dir*(R*.64),End=Center+Dir*R*(I%2?.856:1.);
        Line(V.X,V.Y,End.X,End.Y,C,R*.055);
    }
    Circle(X,Y,R*.481,C,R*.069,0,360,36);
    Dot(X+.126*R,Y-.088*R,R*.231,C);
}
void FGraphics::Star(double X,double Y,double R,Color C){
    Line(X-R,Y,X+R,Y,C,1.6);Line(X,Y-R,X,Y+R,C,1.6);
    Quad(X-R*.287,Y-R*.287,.574*R,.574*R,C,45.);
}
void FGraphics::Feather(double X,double Y,double R,Color C){
    for(double Dir:{-1.,1.})for(int32 I=0;I<3;I++){
        double Y1=Y+R*(I*.18+.20);
        Line(X+Dir*R*.06,Y1,X+Dir*R*(.95-.19*I),Y1-R*(.85-.18*I),C,R*.127);
    }
    Quad(X-R*.124,Y-.375*R,R*.248,R*.248,C,45.);
}
double FGraphics::Label(const FString& K,double X,double Y,double Size,Color C,double Align,double MaxW,int Lang,bool Draw,bool Shadow){
    auto* G=Glyph(K,Lang);if(!G)return 0.;
    const double S=FMath::Min(Size/G->Em,MaxW/G->Size.X);
    const double W=G->Size.X*S;
    if(!Draw||C.A<=.001)return W;
    auto Dest=V2(X-W*Align-S,Y-(G->Mid+1.)*S)*Scale;
    Dest=V2(FMath::RoundToDouble(Dest.X),FMath::RoundToDouble(Dest.Y));
    const auto Dim=(G->Size+V2(2.,2.))*S*Scale;
    V2 Source=(G->Pos-V2(1.,1.))/4096.,Total=(G->Size+V2(2.,2.))/4096.;
    if(Shadow)Canvas->K2_DrawTexture(G->Sheet,Dest+V2(0.,2.)*Scale,Dim,Source,Total,A1(Shade,.81*C.A),BLEND_Translucent);
    Canvas->K2_DrawTexture(G->Sheet,Dest,Dim,Source,Total,C,BLEND_Translucent);
    return W;
}
double FGraphics::WidthOf(const FString& Key,double Size,int Lang){
    return Label(Key,0.,0.,Size,Paper,0.,3800.,Lang,false);
}
double FGraphics::Counter(const FString& String,double X,double Y,double Size,Color C,double Align,bool Draw){
    const double Em=Fa?.606:.475;
    auto W=[&](TCHAR Ch){return Size*(Ch=='.'||Ch==':'?.238:Ch==' '?Em*.59:Ch=='%'?.711:Em);};
    double Total=0.;
    for(int32 I=0;I<String.Len();I++)Total+=W(String[I]);
    X-=Align*Total;
    if(Draw)for(int32 I=0;I<String.Len();I++){
        TCHAR Ch=String[I];double Space=W(Ch);
        if(Ch!=' '){
            FString G=TEXT("digit.");G.AppendChar(Ch);
            Label(G,X+Space*.5,Y,Size,C,.5,Space*1.13);
        }
        X+=Space;
    }
    return Total;
}
double FGraphics::Button(const FString& Key,double X,double Y,double H,Color C,bool Invert,bool Draw){
    if(Key.IsEmpty())return 0.;
    FString UKey=TEXT("key.")+Key;
    double Size=H*.55;double W=FMath::Max(H,WidthOf(UKey,Size)+H*.46);
    if(Draw){
        Quad(X,Y-H*.5,W,H,Invert?C:A1(Ink,.76));
        if(!Invert)Outline(X,Y-H*.5,W,H,A1(C,.84),1.65);
        Label(UKey,X+.5*W,Y,Size,Invert?Shade:C,.5);
    }
    return W;
}
double FGraphics::Hint(const FString& Key,const FString& K,double X,double Y,double H,double Align,bool Draw){
    const double Prefix=Button(Key,0,0,H*1.38,Paper,false,false);
    const double W=WidthOf(TEXT("a.")+K,H)+Prefix+12.;
    if(!Draw)return W;
    X-=Align*W;
    Button(Key,X,Y,H*1.38,Paper);
    Label(TEXT("a.")+K,X+Prefix+12.,Y,H,Paper,0.,620.,-1,true,true);
    return W;
}
bool FGraphics::IsIn(double X,double Y,double W,double H)const{
    return U.bMouse&&Mouse.X>=X&&Mouse.X<X+W&&Mouse.Y>=Y&&Mouse.Y<Y+H;
}
FString FGraphics::Time(double S)const{
    int32 H=FMath::Max(0,FMath::RoundToInt32(S*100.));
    return FString::Printf(TEXT("%02d:%02d.%02d"),H/6000,(H/100)%60,H%100);
}
