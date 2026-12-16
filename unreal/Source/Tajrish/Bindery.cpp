#include "Tehran.h"
#include "Tresses.h"
#include "Components/StaticMeshComponent.h"
#include "InputCoreTypes.h"
using namespace TJ;

void FTehran::StockBook(){
    const auto Data=Rows(TEXT("Barg.tsv"));
    TArray<FString> C;
    if(Data.IsEmpty()||Data[0].ParseIntoArrayWS(C)!=4)return;
    auto& B=Book;
    B.Table=FVector(FCString::Atod(*C[0]),FCString::Atod(*C[1]),FCString::Atod(*C[2]));
    B.Heading=FCString::Atod(*C[3]);
    B.Ready=true;
    if(!FApp::CanEverRender())return;
    // The local metric data is also used by the book bindery in Tools/Folio.py.
    // All folds pivot at the real hinge, on top of the physical text block.
    auto Blank=[&](const FString& Name){
        auto* Component=Object(Name,B.Table,FRotator(0,B.Heading,0));
        Component->SetHiddenInGame(true);
        Component->SetCullDistance(3100.);
        return Component;
    };
    B.Sheet=Blank(TEXT("FolioSheet"));
    for(int32 I=0;I<4;++I)for(int32 J=0;J<4;++J)
        B.Scene[I][J]=Blank(FString::Printf(TEXT("Folio%d%d"),I,J));
    B.Load=true;ReadTerrace();
}
void FTehran::CloseBook(){
    Book.Reading=false;Book.Elapsed=0.;Book.Phase=0.;Book.Orbit=0.;
    Book.To=Book.Spread=0;Book.Lean=0.;
    if(!Book.Load)return;
    Book.Sheet->SetHiddenInGame(true);
    for(auto& Page:Book.Scene)for(auto* Layer:Page)Layer->SetHiddenInGame(true);
}
void FTehran::FoldPaper(){
    auto& B=Book;
    if(!B.Load)return;
    const bool Turning=B.Spread!=B.To;
    const double T=B.Phase;
    const double Fan=Ease((B.Lean-.19)/.81);
    int32 Current=B.Spread;
    double Height=Fan;
    if(Turning){
        if(T<.5)Height*=1.-Ease(T/.295);
        else {Current=B.To;Height*=Ease((T-.665)/.335);}
    }
    const FRotator Desk(0.,B.Heading,0.);
    auto Pose=[&](UStaticMeshComponent* M,FVector P,FRotator A){
        const FQuat Q=Desk.Quaternion();
        const auto Origin=B.Table+Q.RotateVector(P);
        M->SetWorldLocationAndRotation(Origin*100.,Q*A.Quaternion());
        M->SetHiddenInGame(false);
    };
    for(int I=0;I<4;++I)for(int J=0;J<4;++J)
        if(I!=Current||Height<=.0001)B.Scene[I][J]->SetHiddenInGame(true);
    if(!Turning||T<=.276||T>=.703||Fan<=.01)B.Sheet->SetHiddenInGame(true);
    else{
        // Persian binding. A forward turn moves from left to right.
        double Fraction=Ease((T-.276)/.427);
        if((B.To-B.Spread+4)%4==3)Fraction=1.-Fraction;
        Pose(B.Sheet,FVector(0.,0.,1.003),FRotator(0.,0.,-180.*Fraction));
    }
    if(Height<.0001)return;
    // Bands are cut from the same card. A short lag between folds reveals
    // the peaks behind the houses, then the trees and market stalls in front.
    for(int J=0;J<3;++J){
        const double Fold=Ease((Height-J*.089)/.821);
        if(Fold<=.0001){B.Scene[Current][J]->SetHiddenInGame(true);continue;}
        const double Pitch=(J==2?88.61:-88.61)*(1.-Fold);
        Pose(B.Scene[Current][J],FVector(-.137+.101*J,0.,1.002+.0011*J),FRotator(Pitch,0.,0.));
    }
    auto* Moving=B.Scene[Current][3];
    const double Open=Ease((Height-.63)/.355);
    if(Open<.001){Moving->SetHiddenInGame(true);return;}
    double Run=B.Elapsed*1.31;
    const double X=Current==0?.113:Current==1?.013:Current==2?.121:.119;
    double Y=.16*FMath::Sin(Run);
    double Z=0.;
    if(Current==1){
        Y=.103*FMath::Sin(.87*Run);Z=.13+.009*FMath::Sin(1.681*Run);
    }
    if(Current==3){
        Y=.186*FMath::Sin(.733*Run);Z=.169+.018*FMath::Sin(1.67*Run);
    }
    Pose(Moving,FVector(X,Y,1.007+Z*Open),FRotator(88.9*(1.-Open),0.,Current==1||Current==3?9.*FMath::Sin(Run):0.));
}
bool FTehran::ReadBook(double Dt){
    auto& P=Player;auto& B=Book;
    if(!B.Ready)return false;
    if(!P.bOnFoot){if(B.Busy())CloseBook();return false;}
    if(!B.Busy()){
        if(!Story.Action.IsEmpty()||EntryLock>0.||Cast.Talking())return false;
        auto Eyelet=B.Table+FVector(0,0,1.033);
        auto Off=FRotator(0.,-B.Heading,.0).RotateVector(P.Foot-B.Table);
        if(Off.X<.52||Off.X>2.27||FMath::Abs(Off.Y)>1.422||!Focus(Eyelet,56.))return false;
        Story.Action=TEXT("book");
        if(!Interact())return true;
        B.Yaw=P.Yaw;B.Pitch=P.Pitch;B.Elapsed=0.;B.Orbit=0.;
        B.Reading=true;B.Phase=0.;B.To=B.Spread=0;
        P.FootVel=FVector::ZeroVector;
        Sound(TEXT("Page"),.75,.948);
    }
    const bool First=B.Elapsed<.01;
    B.Elapsed+=Dt;
    if(B.Reading&&!First&&B.Lean>.88&&B.To==B.Spread){
        if(Interact()||Hit(EKeys::Escape)||Hit(EKeys::Gamepad_Special_Right)){
            B.Reading=false;EntryLock=.87;Sound(TEXT("Page"),.72,.85);
        }else if(Select()){
            const int Stops[]{0,4,5,7};
            Travel(Stops[B.Spread]);return true;
        }else{
            const bool Previous=Hit(EKeys::A)||Hit(EKeys::Left)||Hit(EKeys::Gamepad_LeftShoulder)||Hit(EKeys::MouseScrollDown);
            const bool Next=Hit(EKeys::D)||Hit(EKeys::Right)||Hit(EKeys::Gamepad_RightShoulder)||Hit(EKeys::MouseScrollUp);
            if(Previous!=Next){
                B.To=(B.Spread+(Previous?3:1))%4;
                B.Phase=0.;
                Sound(TEXT("Page"),.822,1.056-.044*B.To);
            }
        }
    }
    if(B.To!=B.Spread){
        B.Phase+=Dt*(Pref.Motion?.963:2.78);
        if(B.Phase>=1.){B.Phase=0.;B.Spread=B.To;B.Elapsed=0.;}
    }
    B.Lean=Pref.Motion?Clamp01(B.Lean+Dt*(B.Reading?1.243:-1.51)):(B.Reading?1.:0.);
    B.Orbit=FMath::Clamp(B.Orbit-P.Input.MouseX,-24.,24.);
    P.Yaw=B.Yaw;P.Pitch=B.Pitch;P.Bounce=.0;P.Input={};
    if(B.Busy())FoldPaper();else CloseBook();
    return true;
}
void FTehran::ReadingView(){
    const auto& B=Book;
    const double Blend=Ease(B.Lean);
    const auto Fwd=Forward(B.Heading+B.Orbit);
    const bool Close=Down(EKeys::RightMouseButton)||Down(EKeys::Gamepad_LeftTrigger);
    const auto Target=B.Table+FVector(0,0,1.061);
    const auto Viewer=B.Table+Fwd*.637+FVector(0,0,1.572);
    const auto Look=(Target-Viewer).Rotation();
    Eye=FMath::Lerp(Eye,Viewer,Blend);
    Eye.Z+=.071*FMath::Sin(PI*Blend);
    Aim.Yaw=B.Yaw+FRotator::NormalizeAxis(Look.Yaw-B.Yaw)*Blend;
    Aim.Pitch=FMath::Lerp(B.Pitch,Look.Pitch,Blend);
    Fov=FMath::Lerp(Fov,Close?33.f:56.f,float(Blend));
}
void FTehran::CheckBook(){
    auto Tap=[&](FKey Key){Menu.Pressed.Add(Key);};
    const int32 Wait=int32(Number(TEXT("TJBookReady="),54.));
    const int32 K=Frame-Wait;
    if(K==0)Travel(12);
    if(K>21&&K<=91)Menu.Held.Add(EKeys::W);
    if(K==101)Tap(EKeys::F);
    if(K==179||K==263)Tap(EKeys::Right);
    if(K==348)Tap(EKeys::Gamepad_RightShoulder);
    if(K==227||K==441)Tap(EKeys::L);
    if(K==431)Tap(EKeys::Left);
    if(K==473)Tap(EKeys::P);
    if(K==493)Tap(EKeys::P);
    if(K==515)Tap(EKeys::Gamepad_LeftShoulder);
    if(K==573)Tap(EKeys::F);
    if(K==633)Tap(EKeys::F);
    if(K==691)Tap(EKeys::Right);
    if(K==749)Tap(EKeys::Enter);
    if(K>=0&&K%15==0)UE_LOG(LogTemp,Display,TEXT("TJ :: folio k=%d ready=%d reading=%d page=%d next=%d mix=%.2f depth=%.3f range=%.3f xyz=%.3f %.3f %.3f action=%s"),
        K,int(Book.Ready),int(Book.Reading),Book.Spread,Book.To,Book.Phase,Book.Lean,FVector::Dist2D(Player.Foot,Book.Table),Player.Foot.X,Player.Foot.Y,Player.Foot.Z,*Story.Action);
}

void FTehran::ReadTerrace(){
    if(!FApp::CanEverRender())return;
    const auto Sequence=Rows(TEXT("Samovar.tsv"));
    const auto Covers=Rows(TEXT("Covers.tsv"));
    if(Covers.IsEmpty())return;
    const int32 Keys=Sequence.Num()/Covers.Num();
    for(const auto& Text:Covers){
        TArray<FString> Part0;
        if(Text.ParseIntoArrayWS(Part0)!=7)continue;
        auto V=[&](int I){return FCString::Atod(*Part0[I]);};
        auto& Patron=Book.Visitors.AddDefaulted_GetRef();
        const int32 Index=Book.Visitors.Num()-1;
        Patron.Hip=FVector(V(1),V(2),V(3));
        Patron.Gain=V(5);
        Patron.Side=V(6);
        Patron.Clip.Reserve(Keys);
        for(int32 J=0;J<Keys;++J){
            TArray<FString> Entry;
            if(Sequence[Keys*Index+J].ParseIntoArrayWS(Entry)!=21){
                Patron.Clip.Reset();
                break;
            }
            auto Value=[&](int K){return FCString::Atod(*Entry[K]);};
            auto& A=Patron.Clip.AddDefaulted_GetRef();
            for(int K=0;K<12;++K)A.Face[K]=float(Value(K));
            A.Pos=FVector(Value(12),Value(13),Value(14));
            A.Q=FQuat(Value(15),Value(16),Value(17),Value(18)).GetNormalized();
            A.Slope=float(Value(19));
            A.Height=float(Value(20));
        }
        const bool OK=Patron.Clip.Num()>1;
        Patron.Body=Object(OK?FString::Printf(TEXT("Patio%02d"),int32(V(0))):FString::Printf(TEXT("Seated%02d"),int32(V(0))),Patron.Hip,FRotator(0.,V(4),0.),FVector(Patron.Gain));
        Patron.Body->SetCullDistance(5650.);
        const float Brown=V(0)==1.?.414f:V(0)==4.?.364f:.159f;
        Patron.Body->SetCustomPrimitiveDataFloat(21,Brown);
        Patron.Body->SetCustomPrimitiveDataFloat(18,.112f+.273f*Index);
        if(!OK)continue;
        Patron.Cup=Object(TEXT("Estekan"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,true,Patron.Body);
        Patron.Mist=Object(TEXT("EstekanMist"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,false,Patron.Body);
        Patron.Cup->SetCullDistance(5230.);
        Patron.Mist->SetCullDistance(1720.);
    }
}
void FTehran::VisitTerrace(){
    const auto& B=Book;
    if(B.Visitors.IsEmpty()||(!bTesting&&FVector::DistSquared2D(Eye,B.Table)>65.*65.))return;
    // All three clocks share the same table beat. The glass is a rigid
    // prop, so the liquid, steam and sleeve are free to move independently.
    double Set=bTesting?Number(TEXT("TJTeatime="),-1.):-1.;
    if(bTesting&&Views.IsValidIndex(ViewIdx)){
        TArray<FString> Fields;
        if(Views[ViewIdx].ParseIntoArrayWS(Fields)>9&&Fields[8]==TEXT("TEATIME"))
            Set=FCString::Atod(*Fields[9]);
    }
    const double T=Set>=0.?Set:Clock;
    for(int I=0;I<B.Visitors.Num();++I){
        const auto& P=B.Visitors[I];auto* Body=P.Body;
        if(P.Clip.Num()<2||!P.Cup)continue;
        const auto& Values=Body->GetCustomPrimitiveData().Data;
        const double Sample=FMath::Fmod(T*40.,double(P.Clip.Num()));
        const int32 Key=FMath::FloorToInt(Sample);
        const float S=float(Sample-Key);
        const auto& A=P.Clip[Key];
        const auto& D1=P.Clip[(Key+1)%P.Clip.Num()];
        float Pose[12];
        for(int J=0;J<12;++J)Pose[J]=FMath::Lerp(A.Face[J],D1.Face[J],S);
        // On entry and after a jump skip motion vectors from the stale pose.
        const float Prior=Values.Num()>22?Values[22]:float(Sample);
        const double Skip=FMath::Abs(Prior-Sample);
        const bool Fresh=Values.Num()<36||FMath::Min(Skip,P.Clip.Num()-Skip)>6.;
        float Before[12];FMemory::Memcpy(Before,Fresh?Pose:Values.GetData(),sizeof(Before));
        Body->SetCustomPrimitiveDataFloatArray(24,MakeArrayView(Before));
        Body->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(Pose));
        const float Action[]={float(Sample),Fresh?float(Sample):Prior};
        Body->SetCustomPrimitiveDataFloatArray(22,MakeArrayView(Action));
        if(Body->GetAttachChildren().Num()>0)Tresses::Update(Body,Pose);
        const FQuat Q=FQuat::Slerp(A.Q,D1.Q,double(S)).GetNormalized();
        const FVector C=FMath::Lerp(A.Pos,D1.Pos,double(S));
        const float Slope=FMath::Lerp(A.Slope,D1.Slope,S);
        const float H=FMath::Lerp(A.Height,D1.Height,S);
        const auto& Props=P.Cup->GetCustomPrimitiveData().Data;
        const bool Keep=!Fresh&&Props.Num()>=2;
        const float State[]={Slope,H,Keep?Props[0]:Slope,Keep?Props[1]:H};
        P.Cup->SetCustomPrimitiveDataFloatArray(0,MakeArrayView(State));
        P.Cup->SetRelativeLocationAndRotation(C,Q);
        P.Mist->SetRelativeLocation(C+Q.RotateVector(FVector(0.,0.,H)));
        P.Mist->SetHiddenInGame(Slope>.185f);
    }
}
