// The creation screen's interface.
#pragma once
#include "CoreMinimal.h"
#include "Widgets/SCompoundWidget.h"
#include "Styling/SlateBrush.h"
#include "Styling/SlateTypes.h"
#include "UObject/StrongObjectPtr.h"
#include "OlusturModu.h"

class SOlusturEkrani : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SOlusturEkrani) {} SLATE_ARGUMENT(AOlusturKontrol*, Kontrol) SLATE_END_ARGS()
	void Construct(const FArguments& A);
	void Yenile();
	void PaletAc(ERenk R) { bPalet[(int32)R] = true; }
	static const TArray<FLinearColor>& Renkler(ERenk R);
	static FLinearColor KasOnerisi(const FLinearColor& Sac);
	virtual FReply OnMouseButtonDown(const FGeometry& M, const FPointerEvent& E) override;
	virtual FReply OnMouseButtonUp(const FGeometry& M, const FPointerEvent& E) override;
	virtual FReply OnMouseMove(const FGeometry& M, const FPointerEvent& E) override;
	virtual FReply OnMouseWheel(const FGeometry& M, const FPointerEvent& E) override;
	virtual bool SupportsKeyboardFocus() const override { return true; }
private:
	TWeakObjectPtr<AOlusturKontrol> K; TSharedPtr<class SBox> Icerik, Kayitli; TSharedPtr<class SScrollBox> Kaydirma;
	TMap<FString, TSharedPtr<FSlateBrush>> Firca; TArray<TStrongObjectPtr<UObject>> Tut; bool bPalet[9] = {};
	FSlateBrush Panel, Kart, KartSecili, Altin, Cizgi, Giris, Yuvarlak, Seffaf; FButtonStyle Dugme, DugmeAltin, DugmeBos, DugmeYuvarlak; FEditableTextBoxStyle Yazi; FSliderStyle Kaydirici;
	const FSlateBrush* Resim(const FString& Ad); const FSlateBrush* Simge(const FString& Ad, float Boy);
	TSharedRef<SWidget> Kartlar(const TArray<TPair<FString, FString>>& L, TFunction<bool(int32)> Secili, TFunction<void(int32)> Bas, int32 Sutun, float Oran);
	TSharedRef<SWidget> RenkSatiri(ERenk R, const FString& Baslik);
	TSharedRef<SWidget> Ayarlar(const FString& Grup);
	TSharedRef<SWidget> Baslik(const FString& S);
	TSharedRef<SWidget> KayitListesi();
	TSharedRef<SWidget> Surgu(const FString& Ad, TFunction<float()> Oku, TFunction<void(float)> Yaz_);
};
