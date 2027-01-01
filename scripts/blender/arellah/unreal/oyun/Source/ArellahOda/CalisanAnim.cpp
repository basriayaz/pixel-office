#include "CalisanAnim.h"
#include "Animation/AnimInstanceProxy.h"
#include "Animation/AnimNodeBase.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"

struct FCalisanProxy : public FAnimInstanceProxy
{
	UAnimSequence *A = nullptr, *B = nullptr; float tA = 0, tB = 0, W = 1, Cene = 0;
	FCalisanProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override { FAnimInstanceProxy::PreUpdate(I, Dt); const UCalisanAnim* C = CastChecked<UCalisanAnim>(I); A = C->A; B = C->B; tA = C->tA; tB = C->tB; W = C->W; Cene = C->Cene; }
	void Ac(FPoseContext& O) { if (FMath::IsNearlyZero(Cene)) return; const FBoneContainer& K = O.Pose.GetBoneContainer(); const FCompactPoseBoneIndex i = K.MakeCompactPoseIndex(FMeshPoseBoneIndex(K.GetReferenceSkeleton().FindBoneIndex("CC_Base_JawRoot"))); if (O.Pose.IsValidIndex(i)) O.Pose[i].SetRotation(O.Pose[i].GetRotation() * FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Cene))); }
	virtual bool Evaluate(FPoseContext& O) override
	{
		if (!A) { O.ResetToRefPose(); return true; }
		if (!B || W >= 1.f) { FAnimationPoseData D(O); A->GetAnimationPose(D, FAnimExtractContext((double)tA, false)); Ac(O); return true; }
		FPoseContext P(this), Q(this); FAnimationPoseData DP(P), DQ(Q), DO(O); A->GetAnimationPose(DP, FAnimExtractContext((double)tA, false)); B->GetAnimationPose(DQ, FAnimExtractContext((double)tB, false));
		FAnimationRuntime::BlendTwoPosesTogether(DP, DQ, W * W * (3 - 2 * W), DO); Ac(O); return true;
	}
};
FAnimInstanceProxy* UCalisanAnim::CreateAnimInstanceProxy() { return new FCalisanProxy(this); }
void UCalisanAnim::Oynat(UAnimSequence* Y, float G) { if (!Y || Y == A) return; B = A; tB = tA; A = Y; tA = 0; Sure = G; W = B && G > 0 ? 0.f : 1.f; }
void UCalisanAnim::NativeUpdateAnimation(float Dt)
{
	Super::NativeUpdateAnimation(Dt); auto Don = [](float t, const UAnimSequence* S) { return S && S->GetPlayLength() > 0 ? FMath::Fmod(t, S->GetPlayLength()) : 0.f; };
	tA = bTek && A ? FMath::Min(tA + Dt * Hiz, A->GetPlayLength() - .001f) : Don(tA + Dt * Hiz, A); tB = Don(tB + Dt, B); if (W < 1.f) W = FMath::Min(1.f, W + Dt / FMath::Max(.01f, Sure)); else B = nullptr;
}
bool UCalisanAnim::Bitti() const { return bTek && A && tA >= A->GetPlayLength() - .02f; }
