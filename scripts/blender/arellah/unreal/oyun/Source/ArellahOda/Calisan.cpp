#include "Calisan.h"
#include "HAL/IConsoleManager.h"
#include "Animation/AnimSequence.h"
#include "CalisanAnim.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "ReferenceSkeleton.h"
#include "Engine/SkeletalMesh.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "GroomComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "PhysicsEngine/PhysicsAsset.h"

static const TCHAR* YuvaAdi() { static const FString S = FString(FCommandLine::Get()).Contains(TEXT("-Deneme=")) ? TEXT("Calisanlar_deneme") : TEXT("Calisanlar"); return *S; }   // a trial never touches the real employees
#define Yuva YuvaAdi()
static constexpr float Topuk = 6.74f;   // how much a heel lifts her
UCalisanKayit* UCalisanKayit::Yukle()
{
	UCalisanKayit* K = UGameplayStatics::DoesSaveGameExist(Yuva, 0) ? Cast<UCalisanKayit>(UGameplayStatics::LoadGameFromSlot(Yuva, 0)) : nullptr;
	return K ? K : Cast<UCalisanKayit>(UGameplayStatics::CreateSaveGameObject(StaticClass()));
}
bool UCalisanKayit::Yaz() { return UGameplayStatics::SaveGameToSlot(this, Yuva, 0); }

// ---- the catalogue; the colours are the ones the cloth was made in
const TArray<FParca>& FKatalog::Ustler() { static const TArray<FParca> L = {
	{"gomlek", TEXT("Beyaz gömlek"), {.855f,.863f,.879f}}, {"askili", TEXT("Askılı bluz"), {.784f,.597f,.434f}}, {"bogazli", TEXT("Boğazlı kazak"), {.0103f,.0103f,.0123f}}, {"tekkol", TEXT("Tek kol bluz"), {.003f,.095f,.047f}},
	{"yelek", TEXT("Yelek"), {.791f,.730f,.624f}}, {"ceket", TEXT("Ceket"), {.0242f,.0262f,.0307f}}, {"tisort", TEXT("Tişört"), {.503f,.521f,.546f}}, {"crop", TEXT("Crop"), {.799f,.791f,.768f}} }; return L; }
const TArray<FParca>& FKatalog::Altlar() { static const TArray<FParca> L = {
	{"kalem", TEXT("Kalem etek"), {.0103f,.0103f,.0123f}}, {"aline", TEXT("A kesim etek"), {.301f,.195f,.120f}}, {"p_dar", TEXT("Dar pantolon"), {.0097f,.0097f,.0116f}}, {"p_bol", TEXT("Bol pantolon"), {.462f,.366f,.258f}},
	{"p_duz", TEXT("Düz pantolon"), {.791f,.730f,.624f}}, {"kot", TEXT("Kot"), {.0232f,.0482f,.114f}}, {"tenis", TEXT("Pilili etek"), {.0123f,.0222f,.063f}} }; return L; }
const TArray<FParca>& FKatalog::Elbiseler() { static const TArray<FParca> L = {
	{"gogus", TEXT("V yaka elbise"), {.0097f,.0168f,.0595f}}, {"sirt", TEXT("Sırt dekolteli"), {.0086f,.0086f,.0103f}}, {"yirtmacli", TEXT("Yırtmaçlı elbise"), {.125f,.006f,.0185f}} }; return L; }
const TArray<FParca>& FKatalog::Ayakkabilar() { static const TArray<FParca> L = {
	{"stiletto", TEXT("Stiletto"), {.0024f,.0024f,.003f}}, {"bant", TEXT("Bantlı sandalet"), {.0024f,.0024f,.003f}}, {"cizme", TEXT("Yüksek çizme"), {.003f,.003f,.0033f}}, {"spor", TEXT("Spor ayakkabı"), {.776f,.768f,.737f}} }; return L; }
const TArray<FParca>& FKatalog::Saclar() { const FLinearColor K(.1f,.047f,.024f); static const TArray<FParca> L = {
	{"uzunduz", TEXT("Uzun düz"), K}, {"dalgali", TEXT("Dalgalı"), K}, {"lob", TEXT("Lob"), K}, {"kutkisa", TEXT("Kısa küt"), K}, {"yuksekat", TEXT("Yüksek at kuyruğu"), K}, {"alcakat", TEXT("Alçak at kuyruğu"), K},
	{"alcaktopuz", TEXT("Alçak topuz"), K}, {"dagiktopuz", TEXT("Dağınık topuz"), K}, {"yarimtoplu", TEXT("Yarım toplu"), K}, {"perdekahkul", TEXT("Perde kâhkül"), K}, {"kivircik", TEXT("Kıvırcık"), K}, {"pixie", TEXT("Pixie"), K} }; return L; }
const TArray<FYuzAyar>& FKatalog::YuzAyarlari() { static const TArray<FYuzAyar> L = {
	{"Y_yuz_gen", TEXT("Yüz genişliği"), TEXT("Yüz")}, {"Y_yuz_uz", TEXT("Yüz uzunluğu"), TEXT("Yüz")}, {"Y_cene_gen", TEXT("Çene genişliği"), TEXT("Yüz")}, {"Y_cene_ucu", TEXT("Çene ucu"), TEXT("Yüz")}, {"Y_elmacik", TEXT("Elmacık"), TEXT("Yüz")},
	{"Y_burun_gen", TEXT("Burun genişliği"), TEXT("Burun")}, {"Y_burun_ucu", TEXT("Burun ucu"), TEXT("Burun")}, {"Y_burun_uz", TEXT("Burun çıkıklığı"), TEXT("Burun")}, {"Y_burun_kemer", TEXT("Burun kemeri"), TEXT("Burun")},
	{"Y_agiz_gen", TEXT("Ağız genişliği"), TEXT("Dudak")}, {"Y_dudak", TEXT("Dudak dolgunluğu"), TEXT("Dudak")},
	{"Y_goz_buy", TEXT("Göz büyüklüğü"), TEXT("Göz")}, {"Y_goz_ara", TEXT("Göz arası"), TEXT("Göz")}, {"Y_goz_egim", TEXT("Göz çekikliği"), TEXT("Göz")},
	{"Y_kas_yuk", TEXT("Kaş yüksekliği"), TEXT("Kaş")}, {"Y_kas_egim", TEXT("Kaş eğimi"), TEXT("Kaş")}, {"Y_kas_kalin", TEXT("Kaş kalınlığı"), TEXT("Kaş")} }; return L; }
const TArray<FHazirYuz>& FKatalog::Yuzler() { static const TArray<FHazirYuz> L = {
	{TEXT("Arellah"), {}},
	{TEXT("Zarif"), {{"Y_yuz_gen",-.6f},{"Y_cene_gen",-.6f},{"Y_cene_ucu",-.4f},{"Y_elmacik",.7f},{"Y_burun_gen",-.6f},{"Y_burun_ucu",.5f},{"Y_dudak",.5f},{"Y_goz_buy",.5f},{"Y_kas_yuk",.3f}}},
	{TEXT("Yuvarlak"), {{"Y_yuz_gen",.65f},{"Y_yuz_uz",-.6f},{"Y_cene_gen",.8f},{"Y_elmacik",.5f},{"Y_burun_gen",.6f},{"Y_burun_ucu",.7f},{"Y_burun_uz",-.5f},{"Y_burun_kemer",-.5f},{"Y_agiz_gen",-.4f},{"Y_dudak",.6f},{"Y_goz_buy",.2f},{"Y_goz_ara",.3f},{"Y_kas_yuk",.4f}}},
	{TEXT("Uzun"), {{"Y_yuz_gen",-.9f},{"Y_yuz_uz",.9f},{"Y_cene_gen",-.3f},{"Y_elmacik",-.2f},{"Y_burun_ucu",-.6f},{"Y_burun_uz",.3f},{"Y_burun_kemer",.5f},{"Y_agiz_gen",.5f},{"Y_goz_buy",-.4f},{"Y_goz_ara",-.4f},{"Y_goz_egim",-.3f}}},
	{TEXT("Güçlü"), {{"Y_yuz_gen",.2f},{"Y_cene_gen",.9f},{"Y_cene_ucu",.4f},{"Y_elmacik",.7f},{"Y_burun_gen",.9f},{"Y_burun_uz",-.5f},{"Y_burun_kemer",-.6f},{"Y_agiz_gen",.8f},{"Y_dudak",1.f},{"Y_goz_buy",-.4f},{"Y_goz_egim",.3f}}},
	{TEXT("Çekik"), {{"Y_yuz_gen",.35f},{"Y_cene_gen",.3f},{"Y_elmacik",.9f},{"Y_burun_gen",.4f},{"Y_burun_ucu",.4f},{"Y_burun_uz",-.7f},{"Y_burun_kemer",-.9f},{"Y_agiz_gen",-.6f},{"Y_dudak",.3f},{"Y_goz_buy",-.6f},{"Y_goz_ara",.7f},{"Y_goz_egim",.9f},{"Y_kas_yuk",.7f}}},
	{TEXT("Bebek"), {{"Y_yuz_gen",.4f},{"Y_yuz_uz",-.6f},{"Y_cene_ucu",-.6f},{"Y_burun_gen",-.3f},{"Y_burun_ucu",.7f},{"Y_burun_uz",-.5f},{"Y_dudak",.4f},{"Y_goz_buy",.8f},{"Y_goz_ara",.4f}}},
	{TEXT("Keskin"), {{"Y_yuz_gen",-.4f},{"Y_cene_gen",.3f},{"Y_cene_ucu",.6f},{"Y_elmacik",1.f},{"Y_burun_uz",.4f},{"Y_burun_kemer",.5f},{"Y_dudak",-.2f},{"Y_goz_egim",.5f},{"Y_kas_egim",.5f},{"Y_kas_yuk",-.3f}}} }; return L; }
FLinearColor FKatalog::Asil(FName P) { for (const TArray<FParca>* L : {&Ustler(), &Altlar(), &Elbiseler(), &Ayakkabilar(), &Saclar()}) for (const FParca& X : *L) if (X.Ad == P) return X.Renk; return FLinearColor::White; }
bool FKatalog::Pantolon(FName A) { return A == "kot" || A == "p_dar" || A == "p_bol" || A == "p_duz"; }

// ---- her
template<class T> static T* Al(const FString& Yol) { return FPackageName::DoesPackageExist(Yol) ? LoadObject<T>(nullptr, *(Yol + TEXT(".") + FPackageName::GetShortName(Yol))) : nullptr; }

ACalisan::ACalisan()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(28.f, 88.f); bUseControllerRotationYaw = false; GetCharacterMovement()->bOrientRotationToMovement = true; GetCharacterMovement()->RotationRate = FRotator(0, 420, 0); GetCharacterMovement()->MaxAcceleration = 700; GetCharacterMovement()->BrakingDecelerationWalking = 800; GetCharacterMovement()->MaxStepHeight = 20; GetCharacterMovement()->MaxWalkSpeed = 132;
	USkeletalMeshComponent* B = GetMesh(); B->SetRelativeLocationAndRotation(FVector(0, 0, -88), FRotator(0, -90, 0)); B->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; B->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	auto Yap = [&](const TCHAR* Ad) { USkeletalMeshComponent* C = CreateDefaultSubobject<USkeletalMeshComponent>(Ad); C->SetupAttachment(B); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->bUseAttachParentBound = true; return C; };
	UstP = Yap(TEXT("Ust")); AltP = Yap(TEXT("Alt")); AyakP = Yap(TEXT("Ayak")); CorapP = Yap(TEXT("Corap")); DipP = Yap(TEXT("SacDip"));
	Tel = CreateDefaultSubobject<UGroomComponent>(TEXT("Tel")); Tel->SetupAttachment(DipP); Tuy = CreateDefaultSubobject<UGroomComponent>(TEXT("Tuy")); Tuy->SetupAttachment(DipP);
	Tel->SetBoundsScale(3.f); Tuy->SetBoundsScale(3.f);   // leaning far forwards or back she must not lose her hair
	Tel->SimulationSettings.SimulationSetup.LocalBone = TEXT("CC_Base_Spine02"); Tel->SimulationSettings.SimulationSetup.bLocalSimulation = true; Tel->SimulationSettings.SimulationSetup.LinearVelocityScale = .6f; Tel->SimulationSettings.SimulationSetup.AngularVelocityScale = .6f;
}
void ACalisan::BeginPlay() { Super::BeginPlay(); if (bIlk) Giydir(G); }

void ACalisan::Tak(USkeletalMeshComponent* C, FName Ad)
{
	USkeletalMesh* M = Ad.IsNone() ? nullptr : Al<USkeletalMesh>(TEXT("/Game/Arellah/Parca/SK_P_") + Ad.ToString());
	if (!Ad.IsNone() && !M) UE_LOG(LogTemp, Error, TEXT("CALISAN parca yok: %s"), *Ad.ToString());
	C->EmptyOverrideMaterials(); C->ClearMorphTargets(); C->SetSkeletalMesh(M); C->SetVisibility(M != nullptr); C->SetLeaderPoseComponent(GetMesh(), true);
}
void ACalisan::Boya(USkeletalMeshComponent* C, const FLinearColor& R)
{
	if (!C->GetSkeletalMeshAsset()) return;
	const TArray<FName> S = C->GetMaterialSlotNames();
	for (int32 i = 0; i < S.Num(); i++) { const FString n = S[i].ToString(); if (n.Contains(TEXT("dugme")) || n.Contains(TEXT("kemer"))) continue; if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) D->SetVectorParameterValue("Ton", R); }
}
void ACalisan::Gizle(FName Param, FName Parca)
{
	USkeletalMeshComponent* B = GetMesh(); UTexture* Bos = Al<UTexture>(TEXT("/Game/Arellah/Maske/T_M_bos")); const TArray<FName> S = B->GetMaterialSlotNames();
	for (int32 i = 0; i < S.Num(); i++)
	{
		FString n = S[i].ToString(); if (!n.StartsWith(TEXT("Std_Skin_")) && n != TEXT("Std_Nails")) continue;
		n = n.Replace(TEXT("Std_Skin_"), TEXT("")).Replace(TEXT("Std_"), TEXT(""));
		UTexture* T = Parca.IsNone() ? nullptr : Al<UTexture>(FString::Printf(TEXT("/Game/Arellah/Maske/T_M_%s_%s"), *Parca.ToString(), *n));
		if (UMaterialInstanceDynamic* D = B->CreateDynamicMaterialInstance(i)) D->SetTextureParameterValue(Param, T ? T : Bos);
	}
}
void ACalisan::Otur(bool b) { OtHedef = OtW = b ? 1.f : 0.f; for (USkeletalMeshComponent* C : {UstP.Get(), AltP.Get()}) C->SetMorphTarget("Otur", OtW); }

void ACalisan::Giydir(const FGorunum& Y)
{
	USkeletalMeshComponent* B = GetMesh(); const FGorunum E = G; G = Y; const bool H = bIlk; bIlk = false;
	if (H) { B->SetSkeletalMesh(Al<USkeletalMesh>(TEXT("/Game/Arellah/Parca/SK_P_beden"))); DipP->SetSkeletalMesh(Al<USkeletalMesh>(TEXT("/Game/Arellah/Sac/SK_Sac_dip"))); DipP->SetLeaderPoseComponent(B, true); Oynat(Simdi); }
	const bool El = !G.Elbise.IsNone(), ElE = !E.Elbise.IsNone(); const FName U = El ? G.Elbise : G.Ust, UE_ = ElE ? E.Elbise : E.Ust, A = El ? FName() : G.Alt, AE = ElE ? FName() : E.Alt;
	const bool Duz = FKatalog::DuzAyak(G.Ayakkabi), Pan = FKatalog::Pantolon(A), Cor = Duz && !Pan;
	if (H || U != UE_) { Tak(UstP, U); Gizle("Gizle_Ust", U); }
	if (H || A != AE) { Tak(AltP, A); Gizle("Gizle_Alt", A); }
	if (H || G.Ayakkabi != E.Ayakkabi) { Tak(AyakP, G.Ayakkabi); Gizle("Gizle_Ayak", G.Ayakkabi); }
	if (H || Cor != (CorapP->GetSkeletalMeshAsset() != nullptr)) { const FName C = Cor ? FName("corap") : FName(); Tak(CorapP, C); Gizle("Gizle_Corap", C); }
	Boya(UstP, El ? G.ElbiseRenk : G.UstRenk); Boya(AltP, G.AltRenk); Boya(AyakP, G.AyakRenk);
	for (int32 i = 0; i < AyakP->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* D = AyakP->CreateDynamicMaterialInstance(i)) D->SetScalarParameterValue("UstSinir", !Pan ? 1000.f : A == "p_bol" || A == "p_duz" ? 5.f : 8.8f);   // no boot shaft inside a trouser leg
	const bool Dis = U == "yelek" || U == "ceket"; const float Kes = !Dis ? 1000.f : A == "tenis" ? (U == "yelek" ? 107.f : 99.f) : (U == "yelek" ? 115.5f : 106.f);   // worn over: the waistband and belt below it are not drawn
	{ const TArray<FName> S = AltP->GetMaterialSlotNames(); for (int32 i = 0; i < S.Num(); i++) { if (S[i].ToString().Contains(TEXT("kemer"))) AltP->SetMaterial(i, Dis ? Al<UMaterialInterface>(TEXT("/Game/Arellah/Malzeme/M_Gorunmez")) : nullptr); else if (UMaterialInstanceDynamic* D = AltP->CreateDynamicMaterialInstance(i)) D->SetScalarParameterValue("UstSinir", Kes); } }
	B->SetMorphTarget("Duz_ayak", Duz ? 1.f : 0.f); AltP->SetMorphTarget("Duz_ayak", Duz ? 1.f : 0.f); Boyla(); for (USkeletalMeshComponent* C : {UstP.Get(), AltP.Get()}) C->SetMorphTarget("Otur", OtW);
	for (const FYuzAyar& F : FKatalog::YuzAyarlari()) B->SetMorphTarget(F.Ad, 1.3f * G.Yuz.FindRef(F.Ad), false);
	// skin, lips, eyes, brows
	const TArray<FName> S = B->GetMaterialSlotNames(); auto Koyu = [](const FLinearColor& C) { return FMath::Min(1.f, (C.R + C.G + C.B) / 3.f / .45f); };
	for (int32 i = 0; i < S.Num(); i++)
	{
		const FString n = S[i].ToString(); UMaterialInstanceDynamic* D = nullptr;
		if (n.StartsWith(TEXT("Std_Skin_")) || n == TEXT("Std_Nails")) { D = B->CreateDynamicMaterialInstance(i); D->SetVectorParameterValue("Ton", G.TenRenk); D->SetScalarParameterValue("AltSinir", A == "p_dar" ? 8.6f : A == "kot" ? 9.2f : A == "p_bol" ? 6.f : A == "p_duz" ? 6.f : 1000.f); if (n.EndsWith(TEXT("Head"))) { D->SetVectorParameterValue("Dudak", G.DudakRenk); D->SetScalarParameterValue("DudakGuc", G.DudakGuc); } }
		else if (n.StartsWith(TEXT("Std_Eye_")) || n.StartsWith(TEXT("Std_Cornea"))) { D = B->CreateDynamicMaterialInstance(i); D->SetVectorParameterValue("Ton", G.GozRenk); }
		else if (n == TEXT("Female_Angled_Transparency")) { if (H) B->SetMaterial(i, Al<UMaterialInterface>(TEXT("/Game/Arellah/Malzeme/MI_Kas_kestane"))); D = B->CreateDynamicMaterialInstance(i); D->SetVectorParameterValue("Ton", G.KasRenk); }
		else if (n == TEXT("Female_Angled_Base_Transparency")) { if (H) B->SetMaterial(i, Al<UMaterialInterface>(TEXT("/Game/Arellah/Malzeme/MI_KasTaban_kestane"))); D = B->CreateDynamicMaterialInstance(i); D->SetVectorParameterValue("Ton", G.KasRenk); }
	}
	// hair
	if (H || G.Sac != E.Sac)
	{
		UGroomAsset* T = Al<UGroomAsset>(TEXT("/Game/Arellah/Tel/G_") + G.Sac.ToString()); UGroomBindingAsset* N = Al<UGroomBindingAsset>(TEXT("/Game/Arellah/Tel/B_") + G.Sac.ToString());
		if (!T || !N) UE_LOG(LogTemp, Error, TEXT("CALISAN sac yok: %s"), *G.Sac.ToString());
		Tel->SetPhysicsAsset(Al<UPhysicsAsset>(TEXT("/Game/Arellah/SK_Plaza_06_PhysicsAsset"))); Tel->SetGroomAsset(T, N);
		Tuy->SetGroomAsset(Al<UGroomAsset>(TEXT("/Game/Arellah/Tel/G_") + G.Sac.ToString() + TEXT("_tuy")), Al<UGroomBindingAsset>(TEXT("/Game/Arellah/Tel/B_") + G.Sac.ToString() + TEXT("_tuy")));
	}
	const float f = Koyu(G.SacRenk); const FLinearColor Ten = FLinearColor(.52f, .31f, .22f) * G.TenRenk; const float w = .12f + .33f * f;
	if (H) { Tel->SetMaterial(0, Al<UMaterialInterface>(TEXT("/Game/Arellah/Malzeme/M_Tel"))); Tuy->SetMaterial(0, Tel->GetMaterial(0)); DipP->SetMaterial(0, Al<UMaterialInterface>(TEXT("/Game/Arellah/Malzeme/M_SacDip"))); }
	for (UGroomComponent* C : {Tel.Get(), Tuy.Get()}) if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetVectorParameterValue("Ton", G.SacRenk); D->SetScalarParameterValue("Parlaklik", .5f - .24f * f); }
	if (UMaterialInstanceDynamic* D = DipP->CreateDynamicMaterialInstance(0)) D->SetVectorParameterValue("Ton", G.SacRenk * .8f * (1 - w) + Ten * w);
}
void ACalisan::Boyla() { GetMesh()->SetRelativeLocation(FVector(0, 0, -88.f + (FKatalog::DuzAyak(G.Ayakkabi) ? FMath::Lerp(1.6f, Topuk, OtW) : Topuk))); }   // chairs and desks are made for the height of a heel
void ACalisan::Oynat(FName Hr, float Gc, bool bTek)
{
	Simdi = Hr; if (!Cast<UCalisanAnim>(GetMesh()->GetAnimInstance())) { GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint); GetMesh()->SetAnimInstanceClass(UCalisanAnim::StaticClass()); }
	UAnimSequence* A = Al<UAnimSequence>(TEXT("/Game/Arellah/Hareket/A_") + Hr.ToString()); if (!A) UE_LOG(LogTemp, Error, TEXT("CALISAN hareket yok: %s"), *Hr.ToString());
	if (UCalisanAnim* N = Cast<UCalisanAnim>(GetMesh()->GetAnimInstance())) { N->Hiz = 1; N->Oynat(A, Gc); N->bTek = bTek; } else UE_LOG(LogTemp, Error, TEXT("CALISAN hareket kurulamadi"));
	const FString S = Hr.ToString(); if (S.StartsWith(TEXT("yazma_")) || S.StartsWith(TEXT("oturma")) || S.Contains(TEXT("_otur")) || S.StartsWith(TEXT("toplanti"))) Otur(true); else if (!S.StartsWith(TEXT("otur_d")) && !S.StartsWith(TEXT("kalk_d")) && !S.StartsWith(TEXT("yazmaya")) && !S.StartsWith(TEXT("yazmadan"))) Otur(false); Boyla();
}
bool ACalisan::AnimBitti() const { const UCalisanAnim* N = Cast<UCalisanAnim>(GetMesh()->GetAnimInstance()); return !N || N->Bitti(); }

// ---- what she can do; hand: 0 none, -1 left, 1 right
struct FYapilan { const TCHAR* Ad; FName Hareket; bool bTek; int32 El; const TCHAR* Esya; float Gul; /** where the screen looks, its long side and its middle (cm), in the hand's axes: palm, towards the index, along the fingers */ FVector Ekran = FVector::ZeroVector, Uzun = FVector::ZeroVector, Orta = FVector::ZeroVector; bool bKonus = false; };
static const FYapilan* IsBul(int32 No, bool bOt)
{
	static const FYapilan A[] = { {TEXT("Kahve"), "kahve_d", false, 1, TEXT("fincan"), 0, FVector::ZeroVector, FVector::ZeroVector, {1.2f, 0, .8f}}, {TEXT("Kahkaha"), "kahkaha_d", true, 0, nullptr, 1}, {TEXT("Telefon"), "telefon_d", false, 1, TEXT("telefon"), .15f, {.998f,-.062f,.02f}, {.001f,.317f,.948f}, {3.0f,0.f,2.7f}, true}, {TEXT("Mesaj"), "mesaj", false, 1, TEXT("telefon"), .1f, {.991f,.124f,.05f}, {-.126f,.748f,.652f}, {2.3f,-.2f,2.5f}}, {TEXT("Tablet"), "tablet", false, -1, TEXT("tablet"), 0, {.148f,.956f,-.253f}, {.267f,.208f,.941f}, {5.8f,-.4f,1.7f}}, {TEXT("Selam"), "selam_d", true, 0, nullptr, .75f}, {TEXT("Düşün"), "dusun", true, 0, nullptr, 0}, {TEXT("Esne"), "kol", true, 0, nullptr, 0}, {TEXT("Çiçek sula"), "sula", true, 1, TEXT("sulama"), .25f} };
	static const FYapilan B[] = { {TEXT("Kahve"), "kahve_otur_d", false, 1, TEXT("fincan"), 0, FVector::ZeroVector, FVector::ZeroVector, {1.2f, 0, .8f}}, {TEXT("Kahkaha"), "kahkaha_otur_d", true, 0, nullptr, 1}, {TEXT("Alkış"), "alkis_d", true, 0, nullptr, .7f}, {TEXT("Onayla"), "onay_d", true, 0, nullptr, .6f}, {TEXT("Sohbet"), "sohbet_d", false, 0, nullptr, .3f, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, true}, {TEXT("Toplantı"), "toplanti_e", false, 0, nullptr, .15f, FVector::ZeroVector, FVector::ZeroVector, FVector::ZeroVector, true} };
	return No < 1 ? nullptr : bOt ? (No <= 6 ? &B[No - 1] : nullptr) : (No <= 9 ? &A[No - 1] : nullptr);
}
FString ACalisan::IsAdi(int32 No, bool bOt) { const FYapilan* Y = IsBul(No, bOt); return Y ? FString(Y->Ad) : FString(); }
bool ACalisan::Yap(int32 No)
{
	const FYapilan* Y = IsBul(No, bOturur()); if (No == Is) Y = nullptr;   // the same key again stops it
	if (!Y) { if (Is) { Is = 0; Tut(0); Oynat(Temel, .35f); } return false; }
	const bool bOt = bOturur(); Is = No; Oynat(Y->Hareket, .35f, Y->bTek); if (bOt) Otur(true); Tut(No); return true;
}
void ACalisan::Tut(int32 No)
{
	const FYapilan* Y = IsBul(No, bOturur()); if (!Esya) { auto K = [this](const TCHAR* A) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this, A); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetupAttachment(GetMesh()); C->RegisterComponent(); return C; }; Esya = K(TEXT("Esya")); Su = K(TEXT("Su")); Su->SetStaticMesh(Al<UStaticMesh>(TEXT("/Game/Arellah/Ofis_/Model/SM_su"))); Su->SetCastShadow(false); }
	Su->SetVisibility(false); if (!Y || !Y->Esya) { Esya->SetStaticMesh(nullptr); return; }
	// the thing sits in the grip: from the little finger to the index, along the fingers, away from the palm
	Esya->SetStaticMesh(Al<UStaticMesh>(FString(TEXT("/Game/Arellah/Ofis_/Model/SM_")) + Y->Esya)); const TCHAR* E = Y->El < 0 ? TEXT("L") : TEXT("R"); const USkeleton* S = GetMesh()->GetSkeletalMeshAsset()->GetSkeleton(); const FReferenceSkeleton& R = GetMesh()->GetSkeletalMeshAsset()->GetRefSkeleton();
	auto Yer = [&](const TCHAR* K) { int32 i = R.FindBoneIndex(*FString::Printf(TEXT("CC_Base_%s_%s"), E, K)); FTransform T = FTransform::Identity; for (; i >= 0; i = R.GetParentIndex(i)) T = T * R.GetRefBonePose()[i]; return T; };   // measured in the resting hand, so it never trembles
	const FTransform H = Yer(TEXT("Hand")); auto In = [&](const TCHAR* K) { return H.InverseTransformPosition(Yer(K).GetLocation()); }; const FVector Mi = In(TEXT("Mid1")), F = (In(TEXT("Mid2")) - Mi).GetSafeNormal(); FVector U = (In(TEXT("Index1")) - In(TEXT("Pinky1"))).GetSafeNormal(); U = (U - F * (U | F)).GetSafeNormal(); FVector N = (U ^ F).GetSafeNormal(); if ((H.TransformVectorNoScale(N)).Z > 0) N = -N;   // her palms look down in the resting pose
	const FMatrix M = FRotationMatrix::MakeFromXZ(N, U); const float Yn = (M.GetUnitAxis(EAxis::Y) | F) > 0 ? 1.f : -1.f;
	Esya->AttachToComponent(GetMesh(), FAttachmentTransformRules::KeepRelativeTransform, *FString::Printf(TEXT("CC_Base_%s_Hand"), E)); if (Y->Ekran.IsZero()) Esya->SetRelativeTransform(FTransform(M.ToQuat(), Mi + F * 1.2f + N * Y->Orta.X + U * Y->Orta.Y + F * Y->Orta.Z, FVector(1, Yn, 1)));
	else { auto Ko = [&](const FVector& v) { return N * v.X + U * v.Y + F * v.Z; }; const FMatrix E2 = FRotationMatrix::MakeFromXZ(Ko(Y->Ekran), Ko(Y->Uzun)); const FVector m = Esya->GetStaticMesh() ? Esya->GetStaticMesh()->GetBoundingBox().GetCenter() : FVector::ZeroVector; Esya->SetRelativeTransform(FTransform(E2.ToQuat(), Mi + Ko(Y->Orta) - E2.TransformVector(m))); }
}
static TAutoConsoleVariable<float> CeneCv(TEXT("ar.Cene"), -13.f, TEXT("jaw degrees at full opening"));
void ACalisan::Yuzu(float Dt)
{
	const FYapilan* Y = IsBul(Is, bOturur()); USkeletalMeshComponent* B = GetMesh(); const UCalisanAnim* N = Cast<UCalisanAnim>(B->GetAnimInstance()); const float ta = N ? N->tA : 0.f, Uz = N && N->A ? N->A->GetPlayLength() : 1.f;
	const float Hd = Y ? Y->Gul : .08f; const bool bKah = Y && Y->Gul >= 1.f; const float K = bKah ? FMath::SmoothStep(.05f, .5f, ta) * FMath::SmoothStep(.1f, .9f, Uz - ta) : 0.f;   // the laugh lives as long as the motion
	Gul = FMath::FInterpTo(Gul, bKah ? .35f + .65f * K : Hd, Dt, 5.f);
	// talking: one mouth shape after another, with pauses to breathe and listen
	struct FSekil { const TCHAR* Ad; float G, Cene; }; static const FSekil S[] = { {TEXT("V_Open"), .70f, .34f}, {TEXT("V_Wide"), .75f, .20f}, {TEXT("V_Tight_O"), .75f, .16f}, {TEXT("V_Explosive"), .75f, 0.f}, {TEXT("V_Affricate"), .60f, .08f}, {TEXT("V_Dental_Lip"), .70f, .05f}, {TEXT("V_Lip_Open"), .60f, .20f} };
	const bool bKonusur = Y && Y->bKonus; Hece -= Dt; Cumle -= Dt; if (bKonusur && Cumle < 0) { bSustu = !bSustu; Cumle = bSustu ? FMath::FRandRange(.6f, 2.2f) : FMath::FRandRange(1.6f, 4.f); }
	if (Hece < 0) { Hece = FMath::FRandRange(.085f, .17f); int32 n = FMath::RandRange(0, 6); if (n == Sekil) n = (n + 1) % 7; Sekil = bKonusur && !bSustu ? n : -1; if (bKonusur && FMath::FRand() < .05f) Kas = FMath::FRandRange(.2f, .5f); } Kas = FMath::FInterpTo(Kas, 0.f, Dt, 1.4f);
	float Cene = 0; for (int32 i = 0; i < 7; i++) { Agiz[i] = FMath::FInterpTo(Agiz[i], i == Sekil ? S[i].G : 0.f, Dt, 17.f); B->SetMorphTarget(S[i].Ad, Agiz[i]); Cene += Agiz[i] * S[i].Cene / S[i].G; }
	const float Ha = .5f + .5f * FMath::Sin(ta * 2 * PI * 4.6f); auto Iki = [B](const TCHAR* Ad, float w) { B->SetMorphTarget(*(FString(Ad) + TEXT("_L")), w); B->SetMorphTarget(*(FString(Ad) + TEXT("_R")), w); };
	Iki(TEXT("Mouth_Smile"), .78f * Gul); Iki(TEXT("Cheek_Raise"), .85f * Gul); Iki(TEXT("Eye_Squint"), .60f * Gul); Iki(TEXT("Mouth_Up_Upper"), .22f * K); Iki(TEXT("Mouth_Down_Lower"), .12f * K); Iki(TEXT("Mouth_Dimple"), .25f * Gul); Iki(TEXT("Brow_Raise_Outer"), .22f * K + Kas); Iki(TEXT("Brow_Raise_Inner"), .15f * K + .8f * Kas);
	const float Cn = K * (.50f + .28f * Ha) + Cene; B->SetMorphTarget("Jaw_Open", Cn); if (UCalisanAnim* N2 = Cast<UCalisanAnim>(B->GetAnimInstance())) N2->Cene = CeneCv.GetValueOnGameThread() * Cn; GozKis = .22f * K;
}
void ACalisan::Tick(float Dt)
{
	Super::Tick(Dt); Yuzu(Dt); if (OtW != OtHedef) { OtW = FMath::FInterpConstantTo(OtW, OtHedef, Dt, OtHiz); for (USkeletalMeshComponent* C : {UstP.Get(), AltP.Get()}) C->SetMorphTarget("Otur", FMath::SmoothStep(0.f, 1.f, OtW)); Boyla(); }
	if (Is) if (const FYapilan* Y = IsBul(Is, bOturur())) if (Y->bTek && AnimBitti()) { Is = 0; Tut(0); Oynat(Temel, .4f); }
	if (Su && Esya && Is == 9)   // the water falls straight down whatever the can does
	{
		const UCalisanAnim* N = Cast<UCalisanAnim>(GetMesh()->GetAnimInstance()); const float q = N && N->A ? N->tA / N->A->GetPlayLength() : 0.f; const bool Ak = q > .29f && q < .76f; Su->SetVisibility(Ak); if (Ak) { Su->SetWorldLocationAndRotation(Esya->GetComponentTransform().TransformPosition(FVector(3, 6.2f, 31)), FRotator(0, GetActorRotation().Yaw - 90, 0)); Su->SetWorldScale3D(FVector(1, 1, 1)); }
	}
	Kirp -= Dt;   // she blinks
	if (bUzakSaca) if (const APlayerCameraManager* M = UGameplayStatics::GetPlayerCameraManager(this, 0))
	{
		const float d = FVector::Dist(M->GetCameraLocation(), GetActorLocation() + FVector(0, 0, 60)); static const float S[] = { 0.f, 330.f, 620.f, 1100.f }; int32 K = Kademe; while (K < 3 && d > S[K + 1] * 1.05f) K++; while (K > 0 && d < S[K] * .95f) K--;
		if (K != Kademe) { Kademe = K; Tel->SetForcedLOD(K); Tuy->SetVisibility(K < 2); Tuy->SetForcedLOD(FMath::Min(K, 1)); }
	}
	if (!bOturur() && GetCharacterMovement()->MovementMode == MOVE_Walking)
	{
		const float v = GetVelocity().Size2D(); const FName Yr = Yuruyus == 2 ? FName("manken") : Yuruyus == 1 ? FName("catwalk") : FName("yuruyus_d"); const bool Yurur = Simdi == "catwalk" || Simdi == "yuruyus_d" || Simdi == "manken"; if (v > 12.f && Simdi != Yr) { if (Is) { Is = 0; Tut(0); } Oynat(Yr, .22f); } else if (v < 6.f && Yurur) Oynat(Temel, .3f);
		if (Simdi == Yr) if (UCalisanAnim* N = Cast<UCalisanAnim>(GetMesh()->GetAnimInstance())) N->Hiz = FMath::Clamp(v / Adim(), .5f, 1.75f);   // the steps cover the ground she covers
	}
	const float t = -Kirp / .16f, k = Kirp > 0 ? 0.f : FMath::Clamp(1.f - FMath::Abs(t * 2.f - 1.f), 0.f, 1.f); GetMesh()->SetMorphTarget("Eye_Blink_L", FMath::Max(k, GozKis)); GetMesh()->SetMorphTarget("Eye_Blink_R", FMath::Max(k, GozKis)); if (t >= 1.f) Kirp = FMath::FRandRange(2.2f, 5.5f);
}
