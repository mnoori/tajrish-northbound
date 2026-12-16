// Chatr (چتر). Non-player weather gear. Keep all pose space distances in cm
// until the CPU attachment reaches the parent static mesh's local frame.
struct FChatrSocket{
    FVector2D Shoulder=FVector2D::ZeroVector,Elbow=FVector2D::ZeroVector;
    FVector Palm=FVector::ZeroVector;
    double Height=0.;
};
struct FChatr{
    UStaticMeshComponent* Part=nullptr;
    double Lift=0.,Open=0.,Wait=0.,Sway=0.;
    bool Out=false;
};
TArray<FChatr> Chatr;
FChatrSocket Grip[12];
bool bReadGrips=false;
void Sockets(FTehran& W){
    bReadGrips=true;
    for(const auto& Row:W.Rows(TEXT("Chatr.tsv"))){
        TArray<FString> Word;
        if(Row.ParseIntoArrayWS(Word)!=9)continue;
        auto V=[&](int I){return FCString::Atod(*Word[I]);};
        const int N=int32(V(0));
        if(N<0||N>11)continue;
        auto& G=Grip[N];
        G.Shoulder=FVector2D(V(1),V(2));
        G.Elbow=FVector2D(V(3),V(4));
        G.Palm=FVector(V(5),V(6),V(7));
        G.Height=V(8);
    }
}
void Raise(FTehran& W,FNeighbor& A,FChatr& U,const FChatrSocket& G,int32 Version){
    const auto& P=A.Body->GetCustomPrimitiveData().Data;
    if(P.Num()<20)return;
    const double Wave=P[0]*UE_TWO_PI,Walk=P[1],Breath=P[2],Signal=P[5],Lean=P[16]*(1.-Walk);
    const double RaiseBy=Ease(U.Lift);
    const double Swing=FMath::Cos(Wave-.027*UE_TWO_PI);
    const double Rest=(1.-Walk)*(1.-FMath::Abs(Signal));
    const double Ra=FMath::Lerp(.347*Swing*Walk+.031*Breath+.509*Signal+(-.065+.054*P[16])*Rest,
        -.158+.027*Breath+.042*Walk*Swing,RaiseBy);
    const double Rb=FMath::Lerp(Ra+.115*(Swing+1.36)*Walk+.76*Signal+(.264-.107*P[16]+.031*Breath)*Rest,
        1.942-.009*Breath+.018*Walk*Swing,RaiseBy);
    const auto Elbow=G.Shoulder+(G.Elbow-G.Shoulder).GetRotated(Deg(Ra));
    const auto At=Elbow+(FVector2D(G.Palm.X,G.Palm.Z)-G.Elbow).GetRotated(Deg(Rb));
    const double X=At.X+.65*FMath::Sin(Wave*2.)*Walk+2.3*FMath::Abs(Lean);
    const double Y=G.Palm.Y-2.36*FMath::Sin(Wave-.128)*Walk+.32-.46*Breath+3.8*Lean+.32*Breath;
    const double Z=At.Y+(-6.28-2.655*FMath::Cos(2.*Wave+.123))*Walk-.828*FMath::Abs(Lean)+Lean*.014*G.Palm.Y;
    const double Gust=.841*FMath::Cos(A.Offset+Time*1.23)+.559*FMath::Sin(Time*.74+A.Offset*.72);
    // Fingers curl around a vertical grip. The upper shaft leans in a little
    // and back so the canopy sits above the crown and clears the cheek.
    const FRotator Angle(FMath::Lerp(-16.,7.9,RaiseBy)+.89*Gust,3.27*Gust,
        FMath::Lerp(21.,-10.4,RaiseBy)+1.234*Gust);
    A.Body->SetCustomPrimitiveDataFloat(19,-float(RaiseBy));
    if(U.Lift<.263){
        if(U.Part)U.Part->SetHiddenInGame(true);
        return;
    }
    if(!U.Part){
        U.Part=W.Object(TEXT("Chatr"),FVector::ZeroVector,FRotator::ZeroRotator,FVector::OneVector,true,A.Body);
        U.Part->SetBoundsScale(1.31f);
        U.Part->SetCullDistance(5960.);
        static constexpr uint32 Colors[][2]={
            {0x153851,0x132B42},{0x993121,0xb1361c},{0x124c48,0x195757},{0xef9e23,0xefa934},
            {0x20212b,0x191d26},{0x8D1234,0x9B1939},{0x203f69,0xeecf8b},{0x35555f,0x163e44},{0xd59157,0xe0bd88}};
        auto Dye=[](uint32 rgb){return FLinearColor::FromSRGBColor(FColor((rgb>>16)&255,(rgb>>8)&255,rgb&255));};
        const auto D0=Dye(Colors[Version][0]),D1=Dye(Colors[Version][1]);
        const float Shade[]={D0.R,D0.G,D0.B,D1.R,D1.G,D1.B,Version==7?1.f:0.f};
        U.Part->SetCustomPrimitiveDataFloatArray(1,MakeArrayView(Shade));
    }
    U.Part->SetHiddenInGame(false);
    U.Part->SetRelativeLocationAndRotation(FVector(X,Y,Z),Angle);
    const double Length=FMath::Clamp(G.Height/157.,.954,1.076);
    U.Part->SetRelativeScale3D(FVector(1.,1.,Length));
    const auto& LastState=U.Part->GetCustomPrimitiveData().Data;
    U.Part->SetCustomPrimitiveDataFloat(8,LastState.Num()?LastState[0]:float(U.Open));
    U.Part->SetCustomPrimitiveDataFloat(0,float(U.Open));
}
void Equipment(FTehran& W,double Dt,double Level){
    const bool Fitting=Flag(TEXT("TJUmbrellas"));
    if(!bReadGrips){
        if(Level<.02)return;
        Sockets(W);
    }
    if(Chatr.Num()!=W.People.Num())Chatr.SetNum(W.People.Num());
    for(int I=0;I<Chatr.Num();++I){
        auto& U=Chatr[I];
        auto& A=W.People[I];
        if(!A.Body||A.Role!=0||!A.Name.StartsWith(TEXT("Local")))continue;
        const int Style=FCString::Atoi(*A.Name.Right(2));
        if(Style<0||Style>11||Style==6||Grip[Style].Height<=.0)continue;
        const bool Offered=Fitting||((I*73+Style*3+2)%11<7&&!A.Body->ComponentHasTag(TEXT("BargHost")));
        if(!Offered&&!U.Part)continue;
        const auto& G=Grip[Style];
        const double Distance=FVector::DistSquared(W.Eye,A.P);
        const auto& Values=A.Body->GetCustomPrimitiveData().Data;
        const bool OnPhone=Values.Num()>17&&Values[17]>.11f;
        if(A.bHidden||!Offered||Distance>61.*61.||OnPhone||Level<=.0001){
            if(U.Part)U.Part->SetHiddenInGame(true);
            if(U.Lift>0.&&Values.Num()>19&&Values[19]<0.)A.Body->SetCustomPrimitiveDataFloat(19,0.f);
            U.Out=false;U.Open=U.Lift=.0;U.Wait=.0;
            continue;
        }
        const bool Under=Shelter(A.P+FVector(.0,.0,.01*A.Size*(G.Height+18.)))>.61;
        const bool Needs=Fitting||(!Under&&Level>.18+.31*(.5+.5*FMath::Sin(1.513*A.Offset)));
        U.Wait=Needs!=U.Out?U.Wait+Dt:.0;
        if(U.Wait>(Under?.48:.176+.163*FMath::Abs(FMath::Sin(A.Offset)))){
            U.Out=Needs;U.Wait=.0;
        }
        if(Fitting||(Distance>39.*39.&&Needs)){
            U.Out=Needs;U.Lift=U.Open=Needs?1.:.0;
        }else if(U.Out){
            U.Lift=FMath::Min(1.,U.Lift+Dt*1.876);
            if(U.Lift>.67)U.Open=FMath::Min(1.,U.Open+Dt*1.788);
        }else{
            U.Open=FMath::Max(.0,U.Open-Dt*2.41);
            if(U.Open<.05)U.Lift=FMath::Max(.0,U.Lift-Dt*2.17);
        }
        if(U.Lift>.0)Raise(W,A,U,G,(Style*4+I*7)%9);
        else if(U.Part)U.Part->SetHiddenInGame(true);
    }
}
