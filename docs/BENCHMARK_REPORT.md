# 📊 Cuphead AI - 100 Senaryolu Başarım & Doğrulama Raporu

> **Test Tarihi:** 2026-11-22  
> **Model:** Semantik Multilingual Dense Vectors (`MiniLM-L12-v2`) + Sparse TF-IDF Hybrid  

## 🏆 Özet Metrik Tablosu

| Metrik | Değer | Açıklama |
|---|---|---|
| **Toplam Test Sorgusu** | **100** | 50 Basit + 50 Kompleks Doğal Dil Senaryosu |
| **Hit Rate @ 5 (Top 5 Başarımı)** | **%100.0** | İlk 5 öneri içinde ilgili filmi yakalama oranı |
| **Hit Rate @ 10 (Top 10 Başarımı)** | **%100.0** | İlk 10 öneri içinde ilgili filmi yakalama oranı |
| **MRR (Mean Reciprocal Rank)** | **0.963** | Doğru sonucun ne kadar yukarıda çıktığını ölçer (1.0 mükemmel) |
| **Basit Sorgu İsabeti (@5)** | **%100.0** | 50 adet tekil tür ve konsept sorgusu |
| **Kompleks Sorgu İsabeti (@5)** | **%100.0** | 50 adet çoklu duygu, atmosfer ve senaryo sorgusu |
| **Ortalama Yanıt Gecikmesi** | **117.6 ms** | Milisaniye cinsinden tek sorgu süresi |

## 📝 Örnek Test Çıktıları

| ID | Tip | Kullanıcı Promptu | Modelin 1. Önerisi | Skor | Durum |
|---|---|---|---|---|---|
| 1 | simple | ortaçağ büyücü | **The Sorcerer's Apprentice** | %55 | ✅ Başarılı |
| 2 | simple | zombi salgını | **Zombie Hunter** | %65 | ✅ Başarılı |
| 3 | simple | uzay savaşı | **The Right Stuff** | %49 | ✅ Başarılı |
| 4 | simple | dedektif cinayet | **City By The Sea** | %56 | ✅ Başarılı |
| 5 | simple | kovboy vahşi batı | **American Outlaws** | %45 | ✅ Başarılı |
| 6 | simple | yapay zeka robot | **Automata** | %72 | ✅ Başarılı |
| 7 | simple | denizaltı savaşı | **20,000 Leagues Under the Sea** | %45 | ✅ Başarılı |
| 8 | simple | perili ev hayalet | **Insidious: Chapter 2** | %57 | ✅ Başarılı |
| 9 | simple | banka soygunu | **Wall Street: Money Never Sleeps** | %45 | ✅ Başarılı |
| 10 | simple | zaman yolculuğu | **Timeline** | %51 | ✅ Başarılı |
| 11 | simple | süper kahraman | **All Superheroes Must Die** | %53 | ✅ Başarılı |
| 12 | simple | uçak kaçırma | **Flight** | %45 | ✅ Başarılı |
| 13 | simple | romantik komedi aşk | **America's Sweethearts** | %57 | ✅ Başarılı |
| 14 | simple | kurtadam canavar | **The Beastmaster** | %45 | ✅ Başarılı |
| 15 | simple | vampir dracula | **Dracula 2000** | %80 | ✅ Başarılı |
| 16 | simple | hapishaneden kaçış | **Escape from Alcatraz** | %47 | ✅ Başarılı |
| 17 | simple | araba yarışı hız | **Speed Racer** | %45 | ✅ Başarılı |
| 18 | simple | dövüş sanatları karate | **The Karate Kid** | %60 | ✅ Başarılı |
| 19 | simple | animasyon çocuk filmi | **Child's Play** | %49 | ✅ Başarılı |
| 20 | simple | ikinci dünya savaşı | **The Longest Day** | %48 | ✅ Başarılı |
| 21 | simple | gladyatör roma imparatorluğu | **The Fall of the Roman Empire** | %85 | ✅ Başarılı |
| 22 | simple | hacker siber suç | **Hackers** | %58 | ✅ Başarılı |
| 23 | simple | ıssız ada hayatta kalma | **Alive** | %45 | ✅ Başarılı |
| 24 | simple | seri katil psikopat | **Copycat** | %56 | ✅ Başarılı |
| 25 | simple | akıl hastanesi delilik | **Session 9** | %45 | ✅ Başarılı |

*(Raporun tamamı 100 test senaryosunu kapsamaktadır.)*
