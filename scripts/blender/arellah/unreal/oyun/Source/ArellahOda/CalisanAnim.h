// Plays one recorded motion and melts into the next: no jumps between standing, walking and sitting.
#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "CalisanAnim.generated.h"

UCLASS(Transient)
class UCalisanAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Oynat(class UAnimSequence* Yeni, float Gecis);
	UPROPERTY() TObjectPtr<UAnimSequence> A;   // now
	UPROPERTY() TObjectPtr<UAnimSequence> B;   // the one it came from
	float tA = 0, tB = 0, W = 1, Sure = .25f, Hiz = 1;
	/** play once and hold the last moment */
	bool bTek = false;
	/** how far the jaw bone is open, degrees: the lower teeth and the tongue hang on it */
	float Cene = 0;
	bool Bitti() const;
protected:
	virtual void NativeUpdateAnimation(float Dt) override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
};
