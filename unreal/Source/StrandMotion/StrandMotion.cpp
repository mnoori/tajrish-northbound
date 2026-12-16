// Laleh's long waves are rendered as native strand geometry. This view
// extension writes only the optional groom deformer input. Interpolation,
// velocities, LOD, visibility and shading remain in the engine's pipeline.
#include "StrandMotion.h"

#include "Modules/ModuleManager.h"
#include "GroomComponent.h"
#include "GroomInstance.h"
#include "GroomResources.h"
#include "Engine/World.h"
#include "GlobalShader.h"
#include "ShaderParameterStruct.h"
#include "ShaderCore.h"
#include "SceneViewExtension.h"
#include "RenderGraphBuilder.h"
#include "RenderGraphUtils.h"
#include "SceneInterface.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace SecondSun
{
class FCombCS final : public FGlobalShader
{
    DECLARE_GLOBAL_SHADER(FCombCS)
    SHADER_USE_PARAMETER_STRUCT(FCombCS,FGlobalShader)
    BEGIN_SHADER_PARAMETER_STRUCT(FParameters,)
        SHADER_PARAMETER_RDG_BUFFER_SRV(ByteAddressBuffer,SourcePoints)
        SHADER_PARAMETER_RDG_BUFFER_UAV(RWByteAddressBuffer,TargetPoints)
        SHADER_PARAMETER(FVector4f,Head)
        SHADER_PARAMETER(FVector4f,RestOrigin)
        SHADER_PARAMETER(uint32,PointCount)
    END_SHADER_PARAMETER_STRUCT()
    static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P)
    {
        return IsFeatureLevelSupported(P.Platform,ERHIFeatureLevel::SM5);
    }
};

IMPLEMENT_GLOBAL_SHADER(FCombCS,"/SecondSun/Shawl.usf","Comb",SF_Compute);

struct FShoulderPose
{
    TRefCountPtr<FHairGroupInstance> Group;
    FVector4f Motion = FVector4f(0.f);
    float T = 0.f;
};

class FStrandFlow final : public FSceneViewExtensionBase
{
public:
    FStrandFlow(const FAutoRegister& Auto, UGroomComponent* Groom)
        : FSceneViewExtensionBase(Auto), Owner(Groom)
    {
        Scale = 1.f;
        FParse::Value(FCommandLine::Get(),TEXT("TJWind="),Scale);
    }

    virtual void SetupViewFamily(FSceneViewFamily&) override {}
    virtual void SetupView(FSceneViewFamily&,FSceneView&) override {}

    virtual void BeginRenderViewFamily(FSceneViewFamily& Family) override
    {
        UGroomComponent* Style=Owner.Get();
        if(!Style||!Style->IsRegistered()||!Style->IsVisible()||!Family.Scene||
            Family.Scene!=Style->GetWorld()->Scene||!Style->GetGroupCount())return;

        // Deformation moves individual fibres. Sub-pixel hair visible in
        // the distance can reuse the last settled positions.
        double DistanceSquared=TNumericLimits<double>::Max();
        for(const FSceneView* View:Family.Views){
            DistanceSquared=FMath::Min(DistanceSquared,FVector::DistSquared(Style->GetComponentLocation(),View->ViewLocation));
        }
        if(DistanceSquared>1100.*1100.&&LastTime>=0.)return;
        // A near-critically damped pendulum follows each turn. The slightly
        // underdamped horizontal mode can overshoot. A reset on cuts prevents
        // a teleport impulse and a second render of the same frame uses dt=0.
        const double Time=Style->GetWorld()->GetTimeSeconds();
        const double Elapsed=Time-LastTime;
        const FRotator R=Style->GetRelativeRotation();
        const FVector2D Angles(FMath::DegreesToRadians(R.Yaw),FMath::DegreesToRadians(R.Pitch));
        const FRotator World=Style->GetComponentRotation();
        const FVector2D Absolute(FMath::DegreesToRadians(World.Yaw),FMath::DegreesToRadians(World.Pitch));
        if(Elapsed<0.||Elapsed>.21||LastTime<0.){
            Drift=FVector2D::ZeroVector;
            Speed=FVector2D::ZeroVector;
        }else if(Elapsed>1.e-5){
            FVector2D Impulse(FMath::UnwindRadians(Absolute.X-Previous.X),FMath::UnwindRadians(Absolute.Y-Previous.Y));
            Impulse.X=FMath::Clamp(Impulse.X,-4.2*Elapsed,4.2*Elapsed);
            Impulse.Y=FMath::Clamp(Impulse.Y,-2.9*Elapsed,2.9*Elapsed);
            // Inertia is relative to world orientation, not just neck yaw.
            const int Steps=FMath::CeilToInt(Elapsed*180.);
            const double H=Elapsed/Steps;
            for(int i=0;i<Steps;++i){
                Drift-=Impulse/Steps;
                Speed.X-=H*(73.1*Drift.X+10.48*Speed.X);
                Speed.Y-=H*(101.4*Drift.Y+15.11*Speed.Y);
                Drift+=Speed*H;
            }
        }
        Previous=Absolute;
        LastTime=Time;
        FShoulderPose Data;
        Data.Group=Style->GetGroupInstance(0);
        Data.Motion=FVector4f(float(Angles.X),float(Angles.Y),
            float(.32*FMath::Tanh(Drift.X*2.76)),float(.153*FMath::Tanh(Drift.Y*4.12)));
        Data.T=float(Time);
        // Keep a reference across the game/render boundary, even if the next
        // game tick loads a different map or replaces a character.
        ENQUEUE_RENDER_COMMAND(SecondSunGroomPose)(
            [Self=StaticCastSharedRef<FStrandFlow>(AsShared()),Data=MoveTemp(Data),Scene=Family.Scene]
            (FRHICommandListImmediate&) mutable {
                Self->Pending=MoveTemp(Data);
                Self->ForScene=Scene;
            });
    }
    virtual void PreRenderViewFamily_RenderThread(FRDGBuilder& Graph,FSceneViewFamily& Family) override
    {
        if(ForScene!=Family.Scene||!Pending.Group)return;
        FShoulderPose Pose=MoveTemp(Pending);
        auto& Strands=Pose.Group->Strands;
        auto* Rest=Strands.RestResource;
        auto* Deformed=Strands.DeformedResource;
        if(!Rest||!Deformed||!Rest->PositionBuffer.Buffer)return;
        const uint32 Count=Rest->GetPointCount();
        const uint32 Stride=Rest->BulkData.Header.Strides.PositionStride;
        if(!Count||Stride!=8||uint64(Count)*Stride>Rest->PositionBuffer.Buffer->GetSize())return;
        auto& Out=Deformed->GetDeformerBuffer(Graph);
        if(!Out.Buffer)return;
        FCombCS::FParameters* P=Graph.AllocParameters<FCombCS::FParameters>();
        P->SourcePoints=RegisterAsSRV(Graph,Rest->PositionBuffer);
        P->TargetPoints=RegisterAsUAV(Graph,Out);
        P->PointCount=Count;
        P->Head=Pose.Motion;
        const auto Origin=Rest->GetPositionOffset();
        P->RestOrigin=FVector4f(float(Origin.X),float(Origin.Y),float(Origin.Z),Pose.T);
        P->Head.Z*=Scale;
        P->Head.W*=Scale;
        if(!bShown){
            UE_LOG(LogTemp,Display,TEXT("TJ :: Long hair simulation %u control points, centre %.4f %.4f %.4f"),Count,Origin.X,Origin.Y,Origin.Z);
            bShown=true;
        }
        const TShaderMapRef<FCombCS> Shader(GetGlobalShaderMap(Family.GetFeatureLevel()));
        FComputeShaderUtils::AddPass(Graph,RDG_EVENT_NAME("SecondSun.LongHair"),Shader,P,
            FIntVector(FMath::DivideAndRoundUp(Count,128u),1,1));
    }
private:
    TWeakObjectPtr<UGroomComponent> Owner;
    FVector2D Drift=FVector2D::ZeroVector,Speed=FVector2D::ZeroVector,Previous=FVector2D::ZeroVector;
    double LastTime=-1.;
    float Scale=1.f;
    FShoulderPose Pending;
    const FSceneInterface* ForScene=nullptr;
    bool bShown=false;
};

static TSharedPtr<FStrandFlow,ESPMode::ThreadSafe> Active;

// A groom can have a scene proxy long before its async strand resources
// arrive. Never remove the fitted short cut until that group renders.
// The game thread touches only the flag, never an RHI or a render proxy.
bool ReadyToComb(UGroomComponent* Style,bool NewHost)
{
    check(IsInGameThread());
    using FSignal=TSharedPtr<TAtomic<int32>,ESPMode::ThreadSafe>;
    static TMap<TWeakObjectPtr<UGroomComponent>,FSignal> Waiting;
    if(!Style||Style->GetGroupCount()==0)return false;
    if(NewHost||Waiting.Num()>17)
        for(auto It=Waiting.CreateIterator();It;++It)
            if(!It.Key().IsValid())It.RemoveCurrent();
    auto& Ready=Waiting.FindOrAdd(Style);
    if(!Ready||NewHost)Ready=MakeShared<TAtomic<int32>,ESPMode::ThreadSafe>(0);
    if(Ready->Load()>=2)return true;
    TRefCountPtr<FHairGroupInstance> Group=Style->GetGroupInstance(0);
    if(!Group)return false;
    ENQUEUE_RENDER_COMMAND(SecondSunFirstStrands)(
        [Signal=Ready,Group=MoveTemp(Group)](FRHICommandListImmediate&)
        {
            const auto* Rest=Group->Strands.RestResource;
            const auto* Data=Group->HairGroupPublicData;
            const bool bResident=Rest&&Rest->PositionBuffer.Buffer&&Data&&Data->GetLODVisibility()
                &&Group->GetHairGeometry()==EHairGeometryType::Strands&&Data->GetActiveStrandsPointCount()>0;
            Signal->Store(bResident?Signal->Load()+1:0);
        });
    return false;
}

void TrackGroom(UGroomComponent* Style)
{
    Active=FSceneViewExtensions::NewExtension<FStrandFlow>(Style);
}

class FStrandMotionModule final : public IModuleInterface
{
public:
    virtual void StartupModule() override
    {
        AddShaderSourceDirectoryMapping(TEXT("/SecondSun"),FPaths::Combine(FPaths::ProjectDir(),TEXT("Shaders")));
    }
    virtual void ShutdownModule() override { Active.Reset(); }
};
}
IMPLEMENT_MODULE(SecondSun::FStrandMotionModule,StrandMotion)
