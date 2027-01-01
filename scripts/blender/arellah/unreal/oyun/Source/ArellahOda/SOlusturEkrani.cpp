#include "SOlusturEkrani.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Brushes/SlateColorBrush.h"
#include "Brushes/SlateImageBrush.h"
#include "Engine/Texture2D.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Layout/SSpacer.h"
#include "Widgets/Layout/SUniformGridPanel.h"
#include "Widgets/Layout/SWrapBox.h"
#include "Widgets/SOverlay.h"
#include "Widgets/Text/STextBlock.h"

static FLinearColor Hx(const TCHAR* S, float A = 1.f) { FLinearColor C = FLinearColor::FromSRGBColor(FColor::FromHex(S)); C.A = A; return C; }
static const FLinearColor ALTIN = Hx(TEXT("D9B46A")), METIN = Hx(TEXT("F3EDE4")), SOLUK = Hx(TEXT("B3A79A"));
static FSlateFontInfo Yz(int32 B, const TCHAR* K = TEXT("Regular")) { return FCoreStyle::GetDefaultFontStyle(K, B); }
static const FLinearColor TenTaban(.80f, .52f, .40f);   // about what her own skin looks like: the swatches show it times the multiplier

const TArray<FLinearColor>& SOlusturEkrani::Renkler(ERenk R)
{
	static const TArray<FLinearColor> Ten = { {1.06f,1.05f,1.05f},{1,1,1},{.93f,.86f,.80f},{.80f,.68f,.57f},{.60f,.46f,.36f},{.40f,.28f,.21f},{.24f,.155f,.115f} };
	static const TArray<FLinearColor> Dudak = { Hx(TEXT("C98276")),Hx(TEXT("C4576A")),Hx(TEXT("B3223A")),Hx(TEXT("D8414A")),Hx(TEXT("8C2B45")),Hx(TEXT("A5583F")),Hx(TEXT("6B1F2E")) };
	static const TArray<FLinearColor> Sac = { {.018f,.014f,.013f},{.045f,.022f,.013f},{.100f,.047f,.024f},{.17f,.085f,.042f},{.27f,.155f,.075f},{.50f,.35f,.19f},{.80f,.70f,.55f},{.26f,.065f,.022f},{.14f,.020f,.018f},{.42f,.42f,.43f} };
	static const TArray<FLinearColor> Kas = { {.014f,.011f,.010f},{.030f,.018f,.012f},{.055f,.030f,.018f},{.095f,.055f,.032f},{.16f,.10f,.058f},{.27f,.19f,.115f},{.12f,.040f,.018f},{.20f,.19f,.185f} };
	static const TArray<FLinearColor> Goz = { {.075f,.032f,.013f},{.16f,.075f,.026f},{.24f,.16f,.050f},{.10f,.30f,.15f},{.17f,.23f,.11f},{.075f,.21f,.40f},{.17f,.33f,.46f},{.25f,.29f,.32f} };
	static const TArray<FLinearColor> Kumas = { Hx(TEXT("F2F1EE")),Hx(TEXT("E6DCCB")),Hx(TEXT("BFA68A")),Hx(TEXT("8A6A4F")),Hx(TEXT("8B8D91")),Hx(TEXT("3A3D42")),Hx(TEXT("17171A")),Hx(TEXT("1B2747")),Hx(TEXT("5B7FA6")),Hx(TEXT("0F5A40")),Hx(TEXT("7C8A64")),Hx(TEXT("6E1226")),Hx(TEXT("B3223A")),Hx(TEXT("D9A3A8")),Hx(TEXT("6B4C7A")),Hx(TEXT("C98B2E")) };
	switch (R) { case ERenk::Ten: return Ten; case ERenk::Dudak: return Dudak; case ERenk::Sac: return Sac; case ERenk::Kas: return Kas; case ERenk::Goz: return Goz; default: return Kumas; }
}
FLinearColor SOlusturEkrani::KasOnerisi(const FLinearColor& S) { const float f = FMath::Min(1.f, (S.R + S.G + S.B) / 3.f / .45f); return S * (.62f - .22f * f); }

const FSlateBrush* SOlusturEkrani::Resim(const FString& Ad)
{
	if (TSharedPtr<FSlateBrush>* F = Firca.Find(Ad)) return F->Get();
	const FString P = TEXT("/Game/Arayuz/T_") + Ad; UTexture2D* T = FPackageName::DoesPackageExist(P) ? LoadObject<UTexture2D>(nullptr, *(P + TEXT(".T_") + Ad)) : nullptr; TSharedPtr<FSlateBrush> B;
	if (T) { Tut.Emplace(T); B = MakeShared<FSlateRoundedBoxBrush>(FLinearColor::White, 9.f, FVector2D(T->GetSizeX(), T->GetSizeY())); B->SetResourceObject(T); } else B = MakeShared<FSlateRoundedBoxBrush>(Hx(TEXT("4A4038")), 9.f);
	Firca.Add(Ad, B); return B.Get();
}
const FSlateBrush* SOlusturEkrani::Simge(const FString& Ad, float Boy)
{
	const FString A = TEXT("svg_") + Ad; if (TSharedPtr<FSlateBrush>* F = Firca.Find(A)) return F->Get();
	TSharedPtr<FSlateBrush> B = MakeShared<FSlateVectorImageBrush>(FPaths::ProjectContentDir() / TEXT("Arayuz/Simge") / Ad + TEXT(".svg"), FVector2f(Boy, Boy)); Firca.Add(A, B); return B.Get();
}
TSharedRef<SWidget> SOlusturEkrani::Baslik(const FString& S) { return SNew(STextBlock).Text(FText::FromString(S)).Font(Yz(14, TEXT("Bold"))).ColorAndOpacity(METIN); }

void SOlusturEkrani::Construct(const FArguments& A)
{
	K = A._Kontrol;
	Panel = FSlateRoundedBoxBrush(Hx(TEXT("241E1A"), .90f), 16.f, Hx(TEXT("6A5B4B"), .55f), 1.f); Kart = FSlateRoundedBoxBrush(Hx(TEXT("3A312B")), 11.f, Hx(TEXT("6A5B4B"), .6f), 1.f); KartSecili = FSlateRoundedBoxBrush(Hx(TEXT("4A3D2E")), 11.f, ALTIN, 2.5f); Altin = FSlateRoundedBoxBrush(ALTIN, 1.f); Cizgi = FSlateColorBrush(Hx(TEXT("6A5B4B"), .5f)); Yuvarlak = FSlateRoundedBoxBrush(FLinearColor::White); Seffaf = FSlateNoResource();
	const FSlateBrush N = FSlateRoundedBoxBrush(Hx(TEXT("332B26")), 11.f, Hx(TEXT("8A7862"), .8f), 1.f), H = FSlateRoundedBoxBrush(Hx(TEXT("463B32")), 11.f, ALTIN, 1.f);
	Dugme = FButtonStyle().SetNormal(N).SetHovered(H).SetPressed(H).SetNormalPadding(FMargin(0)).SetPressedPadding(FMargin(0, 1, 0, 0)); DugmeAltin = FButtonStyle().SetNormal(FSlateRoundedBoxBrush(ALTIN, 11.f)).SetHovered(FSlateRoundedBoxBrush(Hx(TEXT("EBCB88")), 11.f)).SetPressed(FSlateRoundedBoxBrush(Hx(TEXT("C09C52")), 11.f)).SetNormalPadding(FMargin(0)).SetPressedPadding(FMargin(0, 1, 0, 0));
	DugmeBos = FButtonStyle().SetNormal(Seffaf).SetHovered(FSlateRoundedBoxBrush(FLinearColor(1, 1, 1, .05f), 11.f)).SetPressed(FSlateRoundedBoxBrush(FLinearColor(1, 1, 1, .09f), 11.f)).SetNormalPadding(FMargin(0)).SetPressedPadding(FMargin(0)); DugmeYuvarlak = FButtonStyle().SetNormal(FSlateRoundedBoxBrush(Hx(TEXT("241E1A"), .85f), 30.f, Hx(TEXT("8A7862"), .8f), 1.f)).SetHovered(FSlateRoundedBoxBrush(Hx(TEXT("463B32")), 30.f, ALTIN, 1.5f)).SetPressed(FSlateRoundedBoxBrush(Hx(TEXT("463B32")), 30.f, ALTIN, 1.5f)).SetNormalPadding(FMargin(0)).SetPressedPadding(FMargin(0));
	const FSlateBrush Gn = FSlateRoundedBoxBrush(Hx(TEXT("171310")), 9.f, Hx(TEXT("8A7862"), .7f), 1.f), Gf = FSlateRoundedBoxBrush(Hx(TEXT("171310")), 9.f, ALTIN, 1.5f); Yazi = FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>("NormalEditableTextBox"); Yazi.SetBackgroundImageNormal(Gn).SetBackgroundImageHovered(Gf).SetBackgroundImageFocused(Gf).SetBackgroundImageReadOnly(Gn).SetForegroundColor(METIN).SetFocusedForegroundColor(METIN).SetBackgroundColor(FLinearColor::White).SetPadding(FMargin(12, 8)); Yazi.TextStyle.SetFont(Yz(14)).SetColorAndOpacity(METIN);
	const FSlateBrush Tp = FSlateRoundedBoxBrush(ALTIN, 9.f, FVector2D(18, 18)), Th = FSlateRoundedBoxBrush(Hx(TEXT("F0D79E")), 9.f, FVector2D(18, 18)), Br = FSlateRoundedBoxBrush(Hx(TEXT("8A7862")), 1.5f, FVector2D(10, 3)); Kaydirici = FSliderStyle().SetNormalThumbImage(Tp).SetHoveredThumbImage(Th).SetNormalBarImage(Br).SetHoveredBarImage(Br).SetBarThickness(3.f);
	struct FB { EBolum B; const TCHAR* Ad; const TCHAR* S; }; static const FB L[] = { {EBolum::Yuz,TEXT("Yüz"),TEXT("yuz")},{EBolum::Sac,TEXT("Saç"),TEXT("sac")},{EBolum::Kas,TEXT("Kaş"),TEXT("kas")},{EBolum::Goz,TEXT("Göz"),TEXT("goz")},{EBolum::Ust,TEXT("Üst"),TEXT("ust")},{EBolum::Alt,TEXT("Alt"),TEXT("alt")},{EBolum::Elbise,TEXT("Elbise"),TEXT("elbise")},{EBolum::Ayak,TEXT("Ayakkabı"),TEXT("ayak")} };
	TSharedRef<SVerticalBox> Sol = SNew(SVerticalBox);
	for (const FB& X : L)
	{
		const EBolum B = X.B; auto Rk = [this, B] { return FSlateColor(K.IsValid() && K->Bolum == B ? ALTIN : METIN); };
		Sol->AddSlot().AutoHeight().Padding(6, 3)[ SNew(SButton).ButtonStyle(&DugmeBos).IsFocusable(false).OnClicked_Lambda([this, B] { if (K.IsValid()) K->Sec(B); return FReply::Handled(); })
			[ SNew(SBorder).BorderImage_Lambda([this, B] { return K.IsValid() && K->Bolum == B ? &KartSecili : &Seffaf; }).Padding(FMargin(4, 9)).HAlign(HAlign_Center)
				[ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)[ SNew(SImage).Image(Simge(X.S, 34)).ColorAndOpacity_Lambda(Rk) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 5, 0, 0)[ SNew(STextBlock).Text(FText::FromString(X.Ad)).Font(Yz(11)).ColorAndOpacity_Lambda(Rk) ] ] ] ];
	}
	auto Don = [this](const TCHAR* S, float D) { return SNew(SBox).WidthOverride(54).HeightOverride(54)[ SNew(SButton).ButtonStyle(&DugmeYuvarlak).IsFocusable(false).HAlign(HAlign_Center).VAlign(VAlign_Center).OnClicked_Lambda([this, D] { if (K.IsValid()) K->Dondur(D); return FReply::Handled(); })[ SNew(SImage).Image(Simge(S, 24)).ColorAndOpacity(METIN) ] ]; };
	auto Alt_ = [this](const TCHAR* S, const TCHAR* Ad, const FButtonStyle& St, FLinearColor Rn, TFunction<void()> F) { return SNew(SBox).HeightOverride(52)[ SNew(SButton).ButtonStyle(&St).IsFocusable(false).HAlign(HAlign_Center).VAlign(VAlign_Center).OnClicked_Lambda([F] { F(); return FReply::Handled(); })
		[ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[ SNew(SImage).Image(Simge(S, 22)).ColorAndOpacity(Rn) ] + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(9, 0, 0, 0)[ SNew(STextBlock).Text(FText::FromString(Ad)).Font(Yz(14, TEXT("Bold"))).ColorAndOpacity(Rn) ] ] ]; };
	ChildSlot[ SNew(SDPIScaler).DPIScale_Lambda([this] { const float y = GetCachedGeometry().GetLocalSize().Y; return y > 100.f ? y / 1000.f : 1.f; })
	[ SNew(SOverlay)
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(36, 26, 0, 0)[ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[ SNew(STextBlock).Text(FText::FromString(TEXT("Çalışan Oluştur"))).Font(Yz(30, TEXT("Light"))).ColorAndOpacity(METIN).ShadowOffset(FVector2D(0, 1)).ShadowColorAndOpacity(FLinearColor(0, 0, 0, .5f)) ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(1, 8)[ SNew(SBox).WidthOverride(120).HeightOverride(3)[ SNew(SImage).Image(&Altin) ] ] ]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(30, 118, 0, 0)[ SNew(SBox).WidthOverride(108)[ SNew(SBorder).BorderImage(&Panel).Padding(FMargin(0, 8))[ Sol ] ] ]
		+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(30, 0, 0, 26)[ SAssignNew(Kayitli, SBox) ]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0, 0, 482, 30)[ SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth()[ Don(TEXT("sol"), -45) ] + SHorizontalBox::Slot().AutoWidth()[ SNew(SSpacer).Size(FVector2D(12, 1)) ] + SHorizontalBox::Slot().AutoWidth()[ Don(TEXT("sag"), 45) ] ]
		+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0, 34, 330, 0)[ SNew(SBorder).BorderImage(&Panel).Padding(FMargin(22, 12)).Visibility_Lambda([this] { return K.IsValid() && FPlatformTime::Seconds() < K->BilgiSon ? EVisibility::HitTestInvisible : EVisibility::Collapsed; })[ SNew(STextBlock).Font(Yz(14, TEXT("Bold"))).ColorAndOpacity(ALTIN).Text_Lambda([this] { return FText::FromString(K.IsValid() ? K->Bilgi : FString()); }) ] ]
		+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Fill).Padding(0, 24, 28, 24)[ SNew(SBox).WidthOverride(430)[ SNew(SBorder).BorderImage(&Panel).Padding(FMargin(24, 20))
			[ SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()[ Baslik(TEXT("İsim")) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 7, 0, 14)[ SNew(SEditableTextBox).Style(&Yazi).HintText(FText::FromString(TEXT("Çalışanın adı"))).SelectAllTextWhenFocused(true).Text_Lambda([this] { return FText::FromString(K.IsValid() ? K->G.Isim : FString()); }).OnTextChanged_Lambda([this](const FText& T) { if (K.IsValid()) K->G.Isim = T.ToString().Left(28); }) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 14)[ SNew(SBox).HeightOverride(1)[ SNew(SImage).Image(&Cizgi) ] ]
				+ SVerticalBox::Slot().FillHeight(1)[ SAssignNew(Kaydirma, SScrollBox).ScrollBarThickness(FVector2D(5, 5)) + SScrollBox::Slot()[ SAssignNew(Icerik, SBox) ] ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 16, 0, 0)[ SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 6, 0)[ Alt_(TEXT("zar"), TEXT("Rastgele"), Dugme, METIN, [this] { if (K.IsValid()) K->Rastgele(); }) ] + SHorizontalBox::Slot().FillWidth(1).Padding(6, 0, 0, 0)[ Alt_(TEXT("tik"), TEXT("Kaydet"), DugmeAltin, Hx(TEXT("241E1A")), [this] { if (K.IsValid()) K->Kaydet(); }) ] ]
			] ] ]
	] ];
	Yenile();
}
TSharedRef<SWidget> SOlusturEkrani::Kartlar(const TArray<TPair<FString, FString>>& L, TFunction<bool(int32)> Secili, TFunction<void(int32)> Bas, int32 Sutun, float Oran)
{
	TSharedRef<SUniformGridPanel> P = SNew(SUniformGridPanel).SlotPadding(FMargin(5)); const float W = (382.f - 10.f * Sutun) / Sutun;
	for (int32 i = 0; i < L.Num(); i++)
		P->AddSlot(i % Sutun, i / Sutun)[ SNew(SBox).WidthOverride(W)[ SNew(SButton).ButtonStyle(&DugmeBos).IsFocusable(false).OnClicked_Lambda([Bas, i] { Bas(i); return FReply::Handled(); })
			[ SNew(SBorder).Padding(3).BorderImage_Lambda([this, Secili, i] { return Secili(i) ? &KartSecili : &Kart; })
				[ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight()[ SNew(SBox).HeightOverride((W - 6) * Oran)[ SNew(SImage).Image(Resim(L[i].Key)) ] ] + SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 4, 0, 4)[ SNew(STextBlock).Text(FText::FromString(L[i].Value)).Font(Yz(9)).ColorAndOpacity_Lambda([Secili, i] { return FSlateColor(Secili(i) ? ALTIN : METIN); }) ] ] ] ] ];
	return P;
}
TSharedRef<SWidget> SOlusturEkrani::Surgu(const FString& Ad, TFunction<float()> Oku, TFunction<void(float)> Yz_)
{
	return SNew(SHorizontalBox) + SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[ SNew(SBox).WidthOverride(138)[ SNew(STextBlock).Text(FText::FromString(Ad)).Font(Yz(11)).ColorAndOpacity(SOLUK) ] ]
		+ SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)[ SNew(SBox).HeightOverride(30)[ SNew(SSlider).Style(&Kaydirici).IsFocusable(false).MinValue(0).MaxValue(1).Value_Lambda([Oku] { return Oku(); }).OnValueChanged_Lambda([Yz_](float v) { Yz_(v); }) ] ];
}
TSharedRef<SWidget> SOlusturEkrani::Ayarlar(const FString& Gr)
{
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox); V->AddSlot().AutoHeight().Padding(5, 18, 0, 4)[ SNew(SHorizontalBox) + SHorizontalBox::Slot().FillWidth(1)[ Baslik(Gr + TEXT(" ayarı")) ] + SHorizontalBox::Slot().AutoWidth()[ SNew(SButton).ButtonStyle(&DugmeBos).IsFocusable(false).OnClicked_Lambda([this, Gr] { if (K.IsValid()) { for (const FYuzAyar& F : FKatalog::YuzAyarlari()) if (F.Grup == Gr) K->G.Yuz.Add(F.Ad, FKatalog::Yuzler()[K->G.YuzNo].Yuz.FindRef(F.Ad)); K->Degisti(); } return FReply::Handled(); })[ SNew(STextBlock).Text(FText::FromString(TEXT("Sıfırla"))).Font(Yz(10)).ColorAndOpacity(ALTIN) ] ] ];
	for (const FYuzAyar& F : FKatalog::YuzAyarlari()) if (F.Grup == Gr) { const FName A = F.Ad; V->AddSlot().AutoHeight().Padding(5, 0)[ Surgu(F.Etiket, [this, A] { return K.IsValid() ? K->G.Yuz.FindRef(A) * .5f + .5f : .5f; }, [this, A](float v) { if (K.IsValid()) { v = v * 2 - 1; K->G.Yuz.Add(A, FMath::Abs(v) < .04f ? 0.f : v); K->Degisti(); } }) ]; }
	return V;
}
// the palette works in what the eye sees (sRGB), the material in light
static FLinearColor Hsv(const FLinearColor& C) { const FColor c = C.GetClamped().ToFColorSRGB(); return FLinearColor(c.R / 255.f, c.G / 255.f, c.B / 255.f).LinearRGBToHSV(); }
static FLinearColor Rgb(const FLinearColor& H) { const FLinearColor c = H.HSVToLinearRGB(); return FLinearColor::FromSRGBColor(FColor(FMath::RoundToInt(c.R * 255), FMath::RoundToInt(c.G * 255), FMath::RoundToInt(c.B * 255))); }
TSharedRef<SWidget> SOlusturEkrani::RenkSatiri(ERenk R, const FString& B)
{
	auto Koy = [this, R](const FLinearColor& C) { if (!K.IsValid()) return; K->Renk(R) = C; if (R == ERenk::Dudak) K->G.DudakGuc = .75f; K->Degisti(); };
	TSharedRef<SWrapBox> S = SNew(SWrapBox).UseAllottedSize(true).InnerSlotPadding(FVector2D(8, 8));
	auto Top = [this](TFunction<bool()> Sc, TFunction<void()> F, FLinearColor C, const TCHAR* Im) { return SNew(SBox).WidthOverride(33).HeightOverride(33)[ SNew(SButton).ButtonStyle(&DugmeBos).IsFocusable(false).ContentPadding(0).OnClicked_Lambda([F] { F(); return FReply::Handled(); })
		[ SNew(SOverlay) + SOverlay::Slot()[ SNew(SImage).Image(&Yuvarlak).ColorAndOpacity_Lambda([Sc] { return FSlateColor(Sc() ? ALTIN : Hx(TEXT("6A5B4B"))); }) ] + SOverlay::Slot().Padding(3)[ SNew(SImage).Image(&Yuvarlak).ColorAndOpacity(C) ] + SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)[ Im ? StaticCastSharedRef<SWidget>(SNew(SImage).Image(Simge(Im, 20)).ColorAndOpacity(METIN)) : SNullWidget::NullWidget ] ] ]; };
	if (R == ERenk::Dudak) S->AddSlot()[ Top([this] { return K.IsValid() && K->G.DudakGuc <= 0; }, [this] { if (K.IsValid()) { K->G.DudakGuc = 0; K->Degisti(); } }, Hx(TEXT("3A312B")), TEXT("yok")) ];
	for (const FLinearColor& C : Renkler(R)) S->AddSlot()[ Top([this, R, C] { return K.IsValid() && K->Renk(R).Equals(C, .0015f) && (R != ERenk::Dudak || K->G.DudakGuc > 0); }, [Koy, C] { Koy(C); }, R == ERenk::Ten ? (TenTaban * C).GetClamped() : C, nullptr) ];
	if (R != ERenk::Ten) S->AddSlot()[ Top([this, R] { return bPalet[(int32)R]; }, [this, R] { bPalet[(int32)R] = !bPalet[(int32)R]; Yenile(); }, Hx(TEXT("3A312B")), TEXT("palet")) ];
	TSharedRef<SVerticalBox> V = SNew(SVerticalBox); V->AddSlot().AutoHeight().Padding(5, 18, 0, 9)[ Baslik(B) ]; V->AddSlot().AutoHeight().Padding(5, 0)[ S ];
	if (R != ERenk::Ten && bPalet[(int32)R])
	{
		struct FH { FLinearColor H; }; TSharedRef<FH> D = MakeShared<FH>(); D->H = K.IsValid() ? Hsv(K->Renk(R)) : FLinearColor::Black; static const TCHAR* Ad[] = { TEXT("Ton"), TEXT("Canlılık"), TEXT("Açıklık") };   // hue is remembered even when the colour is grey
		for (int32 i = 0; i < 3; i++) V->AddSlot().AutoHeight().Padding(5, i ? 0 : 10, 5, 0)[ Surgu(Ad[i], [D, i] { return i ? D->H.Component(i) : D->H.R / 360.f; }, [D, i, Koy](float v) { if (i) D->H.Component(i) = v; else D->H.R = FMath::Min(v, .999f) * 360.f; Koy(Rgb(D->H)); }) ];
	}
	return V;
}
TSharedRef<SWidget> SOlusturEkrani::KayitListesi()
{
	if (!K.IsValid() || !K->Kayit) return SNullWidget::NullWidget;
	TSharedRef<SHorizontalBox> H = SNew(SHorizontalBox); const TArray<FGorunum>& L = K->Kayit->Calisanlar; H->AddSlot().AutoWidth().VAlign(VAlign_Center).Padding(4, 0, 10, 0)[ SNew(STextBlock).Text(FText::FromString(TEXT("Çalışanlar"))).Font(Yz(11)).ColorAndOpacity(SOLUK) ];
	auto Hap = [this](const FString& S, bool Se, TFunction<void()> F) { return SNew(SButton).ButtonStyle(Se ? &DugmeAltin : &Dugme).IsFocusable(false).ContentPadding(FMargin(14, 8)).OnClicked_Lambda([F] { F(); return FReply::Handled(); })[ SNew(STextBlock).Text(FText::FromString(S)).Font(Yz(11)).ColorAndOpacity(Se ? Hx(TEXT("241E1A")) : METIN) ]; };
	const int32 Bas = FMath::Max(0, L.Num() - 5); for (int32 i = Bas; i < L.Num(); i++) H->AddSlot().AutoWidth().Padding(3, 0)[ Hap(L[i].Isim, K->Duzenlenen == i, [this, i] { if (K.IsValid()) K->Ac(i); }) ];
	H->AddSlot().AutoWidth().Padding(3, 0)[ Hap(TEXT("+ Yeni"), false, [this] { if (K.IsValid()) K->Yeni(); }) ]; if (K->Duzenlenen >= 0) H->AddSlot().AutoWidth().Padding(3, 0)[ Hap(TEXT("Sil"), false, [this] { if (K.IsValid()) K->Sil(K->Duzenlenen); }) ]; H->AddSlot().AutoWidth().Padding(12, 0, 3, 0)[ Hap(TEXT("Ofise git"), false, [this] { if (K.IsValid()) K->Ofis(); }) ];
	return SNew(SBorder).BorderImage(&Panel).Padding(FMargin(12, 9))[ H ];
}
void SOlusturEkrani::Yenile()
{
	if (!K.IsValid() || !Icerik.IsValid()) return; TSharedRef<SVerticalBox> V = SNew(SVerticalBox); auto Ek = [&](TSharedRef<SWidget> W) { V->AddSlot().AutoHeight()[ W ]; };
	auto Ps = [&](const TCHAR* B, const TArray<FParca>& L, TFunction<FName()> Se, int32 Su, float Or) { V->AddSlot().AutoHeight().Padding(5, 0, 0, 7)[ Baslik(B) ]; TArray<TPair<FString, FString>> P; for (const FParca& X : L) P.Emplace(X.Ad.ToString(), X.Etiket); const TArray<FParca>* Lp = &L; Ek(Kartlar(P, [Lp, Se](int32 i) { return (*Lp)[i].Ad == Se(); }, [this, Lp](int32 i) { if (K.IsValid()) K->Parca((*Lp)[i].Ad); }, Su, Or)); };
	switch (K->Bolum)
	{
	case EBolum::Yuz: { V->AddSlot().AutoHeight().Padding(5, 0, 0, 7)[ Baslik(TEXT("Yüz")) ]; TArray<TPair<FString, FString>> P; for (int32 i = 0; i < FKatalog::Yuzler().Num(); i++) P.Emplace(FString::Printf(TEXT("yuz%d"), i), FKatalog::Yuzler()[i].Etiket); Ek(Kartlar(P, [this](int32 i) { return K.IsValid() && K->G.YuzNo == i; }, [this](int32 i) { if (K.IsValid()) K->HazirYuz(i); }, 4, 1.1f)); Ek(RenkSatiri(ERenk::Ten, TEXT("Ten rengi"))); Ek(RenkSatiri(ERenk::Dudak, TEXT("Ruj"))); Ek(Ayarlar(TEXT("Yüz"))); Ek(Ayarlar(TEXT("Burun"))); Ek(Ayarlar(TEXT("Dudak"))); break; }
	case EBolum::Sac: Ps(TEXT("Saç modeli"), FKatalog::Saclar(), [this] { return K->G.Sac; }, 3, 1.0f); Ek(RenkSatiri(ERenk::Sac, TEXT("Saç rengi"))); break;
	case EBolum::Kas: Ek(RenkSatiri(ERenk::Kas, TEXT("Kaş rengi"))); V->AddSlot().AutoHeight().Padding(5, 14, 5, 0)[ SNew(SBox).HeightOverride(42)[ SNew(SButton).ButtonStyle(&Dugme).IsFocusable(false).HAlign(HAlign_Center).VAlign(VAlign_Center).OnClicked_Lambda([this] { if (K.IsValid()) { K->G.KasRenk = KasOnerisi(K->G.SacRenk); K->Degisti(); } return FReply::Handled(); })[ SNew(STextBlock).Text(FText::FromString(TEXT("Saç rengine uydur"))).Font(Yz(12)).ColorAndOpacity(METIN) ] ] ]; Ek(Ayarlar(TEXT("Kaş"))); break;
	case EBolum::Goz: Ek(RenkSatiri(ERenk::Goz, TEXT("Göz rengi"))); Ek(Ayarlar(TEXT("Göz"))); break;
	case EBolum::Ust: Ps(TEXT("Üst"), FKatalog::Ustler(), [this] { return K->G.Elbise.IsNone() ? K->G.Ust : FName(); }, 3, 1.15f); Ek(RenkSatiri(ERenk::Ust, TEXT("Renk"))); break;
	case EBolum::Alt: Ps(TEXT("Alt"), FKatalog::Altlar(), [this] { return K->G.Elbise.IsNone() ? K->G.Alt : FName(); }, 3, 1.35f); Ek(RenkSatiri(ERenk::Alt, TEXT("Renk"))); break;
	case EBolum::Elbise: Ps(TEXT("Elbise"), FKatalog::Elbiseler(), [this] { return K->G.Elbise; }, 3, 1.6f); if (!K->G.Elbise.IsNone() || true) Ek(RenkSatiri(ERenk::Elbise, TEXT("Renk"))); break;
	default: Ps(TEXT("Ayakkabı"), FKatalog::Ayakkabilar(), [this] { return K->G.Ayakkabi; }, 2, .75f); Ek(RenkSatiri(ERenk::Ayak, TEXT("Renk"))); break;
	}
	Icerik->SetContent(V); if (Kayitli.IsValid()) Kayitli->SetContent(KayitListesi());
}
FReply SOlusturEkrani::OnMouseButtonDown(const FGeometry& M, const FPointerEvent& E) { return E.GetEffectingButton() == EKeys::LeftMouseButton ? FReply::Handled().CaptureMouse(SharedThis(this)) : FReply::Unhandled(); }
FReply SOlusturEkrani::OnMouseButtonUp(const FGeometry& M, const FPointerEvent& E) { return HasMouseCapture() ? FReply::Handled().ReleaseMouseCapture() : FReply::Unhandled(); }
FReply SOlusturEkrani::OnMouseMove(const FGeometry& M, const FPointerEvent& E) { if (HasMouseCapture() && K.IsValid()) { K->Dondur(-E.GetCursorDelta().X * .35f); return FReply::Handled(); } return FReply::Unhandled(); }
FReply SOlusturEkrani::OnMouseWheel(const FGeometry& M, const FPointerEvent& E) { if (K.IsValid()) K->Yaklas(E.GetWheelDelta() > 0 ? .93f : 1.075f); return FReply::Handled(); }
