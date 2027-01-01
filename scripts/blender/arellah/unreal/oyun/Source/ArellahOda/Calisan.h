// An employee: body, clothes as separate pieces, strand hair, colours, face. Everything about the look is in FGorunum.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/SaveGame.h"
#include "Calisan.generated.h"

USTRUCT(BlueprintType)
struct FGorunum
{
	GENERATED_BODY()
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FString Isim = TEXT("Elif");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FName Ust = "gomlek";
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FName Alt = "kalem";
	/** None while she wears a top and a bottom */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FName Elbise = NAME_None;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FName Ayakkabi = "stiletto";
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FName Sac = "dalgali";
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor UstRenk = FLinearColor(.855f, .863f, .879f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor AltRenk = FLinearColor(.0103f, .0103f, .0123f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor ElbiseRenk = FLinearColor(.0097f, .0168f, .0595f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor AyakRenk = FLinearColor(.0024f, .0024f, .003f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor SacRenk = FLinearColor(.100f, .047f, .024f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor KasRenk = FLinearColor(.055f, .030f, .018f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor GozRenk = FLinearColor(.10f, .30f, .15f);
	/** multiplies her own skin */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor TenRenk = FLinearColor::White;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") FLinearColor DudakRenk = FLinearColor(.62f, .12f, .13f);
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") float DudakGuc = 0.f;
	/** the ready-made face it started from */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") int32 YuzNo = 0;
	/** face settings, -1..1 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, Category="Gorunum") TMap<FName, float> Yuz;
};

UCLASS()
class UCalisanKayit : public USaveGame
{
	GENERATED_BODY()
public:
	UPROPERTY(SaveGame) TArray<FGorunum> Calisanlar;
	static UCalisanKayit* Yukle();
	bool Yaz();
};

/** what can be chosen */
struct FParca { FName Ad; FString Etiket; FLinearColor Renk; };
struct FHazirYuz { FString Etiket; TMap<FName, float> Yuz; };
struct FYuzAyar { FName Ad; FString Etiket; FString Grup; };
struct FKatalog
{
	static const TArray<FParca>& Ustler(); static const TArray<FParca>& Altlar(); static const TArray<FParca>& Elbiseler(); static const TArray<FParca>& Ayakkabilar(); static const TArray<FParca>& Saclar();
	static const TArray<FHazirYuz>& Yuzler(); static const TArray<FYuzAyar>& YuzAyarlari();
	static FLinearColor Asil(FName Parca);
	static bool Pantolon(FName Alt);
	static bool DuzAyak(FName Ayakkabi) { return Ayakkabi == "spor"; }
};

UCLASS()
class ACalisan : public ACharacter
{
	GENERATED_BODY()
public:
	ACalisan();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** dresses her; only what changed is loaded again */
	UFUNCTION(BlueprintCallable, Category="Calisan") void Giydir(const FGorunum& Yeni);
	UFUNCTION(BlueprintCallable, Category="Calisan") void Oynat(FName Hareket, float Gecis = 0.f, bool bTek = false);
	/** 1..9: coffee, laughing, phone, message, tablet, greeting, thinking, stretching, watering; sitting she has her own set. 0 stops */
	bool Yap(int32 No);
	static FString IsAdi(int32 No, bool bOturan);
	bool Mesgul() const { return Is != 0; }
	bool AnimBitti() const;
	void Oturt(bool b, float Sure) { OtHedef = b ? 1.f : 0.f; OtHiz = 1.f / FMath::Max(.01f, Sure); }
	/** what she goes back to: standing, or her work at the desk */
	FName Temel = "bekleme_d";
	/** far away her hair is drawn with fewer, thicker strands */
	bool bUzakSaca = false;
	/** how she walks: 0 every day, 1 catwalk (made from her own walk), 2 the recorded model */
	int32 Yuruyus = 0;
	/** the pace of each recording, cm a second: faster than this the feet would slide */
	float Adim() const { return Yuruyus == 2 ? 87.f : Yuruyus ? 116.f : 95.f; }
	const FGorunum& Bak() const { return G; }
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<USkeletalMeshComponent> UstP;
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<USkeletalMeshComponent> AltP;
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<USkeletalMeshComponent> AyakP;
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<USkeletalMeshComponent> CorapP;
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<USkeletalMeshComponent> DipP;
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<class UGroomComponent> Tel;
	/** the fine hairs of the hairline: they never swing */
	UPROPERTY(VisibleAnywhere, Category="Calisan") TObjectPtr<class UGroomComponent> Tuy;
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Esya;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Su;
	UPROPERTY() FGorunum G;
	int32 Kademe = 0; bool bIlk = true; float Kirp = 2.f; FName Simdi = "bekleme_d";
	void Tak(USkeletalMeshComponent* C, FName Ad);
	void Boya(USkeletalMeshComponent* C, const FLinearColor& R);
	void Gizle(FName Param, FName Parca);
	void Otur(bool b); void Boyla(); void Tut(int32 Esya); void Yuzu(float Dt); float OtW = 0, OtHedef = 0, OtHiz = 100; int32 Is = 0; float Gul = 0, GozKis = 0, Hece = 0, Cumle = 0, Kas = 0, Agiz[7] = {}; int32 Sekil = -1; bool bSustu = true;
public:
	bool bOturur() const { return OtHedef > .5f; }
private:
};
