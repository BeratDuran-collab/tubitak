# Spektral Nabız — modüler Streamlit uygulaması

## Kurulum
1. Python 3.10 veya üzeri kurun.
2. Proje klasöründe `pip install -r requirements.txt` çalıştırın.
3. `.streamlit/secrets.toml.example` dosyasını `.streamlit/secrets.toml` olarak kopyalayıp anahtarları doldurun.
4. Firebase Authentication içinde Email/Password ve Google sağlayıcılarını etkinleştirin.
5. Google Cloud Console'da OAuth Web Client oluşturun. Yetkili yönlendirme URI'sine uygulamanızın tam HTTPS adresini ekleyin.
6. `streamlit run app.py` komutuyla çalıştırın.

## Firebase Realtime Database kuralları
Firebase Authentication etkinleştirilmeden kullanıcıya özel kayıt alanını açmayın. Başlangıç kuralı:

```json
{
  "rules": {
    "users": {
      "$uid": {
        ".read": "auth != null && auth.uid === $uid",
        ".write": "auth != null && auth.uid === $uid"
      }
    },
    "gruplar": {
      ".read": "auth != null",
      ".write": false
    }
  }
}
```

ESP32'nin yazdığı `gruplar` yolunu mevcut kurulumda anonim yazılabilir bırakmayın. Cihaz kimlik doğrulaması ve ayrı bir yazma endpoint'i kurun. Bu örnek uygulama eski `/gruplar/{group_id}` yolunu salt-okunur uyumluluk amacıyla okumaktadır.

## Önemli
- `secrets.toml` dosyasını GitHub'a yüklemeyin; `.gitignore` içine ekleyin.
- Google girişinin çalışması için Firebase Authentication > Google sağlayıcısı ve Google OAuth istemcisi aynı proje için doğru yapılandırılmalıdır.
- Zeta'nın mikrofon özelliği HTTPS gerektirir ve kullanıcı düğmeye bastığında izin ister. İki alkış algılama ve Web Speech API desteği tarayıcıya/cihaza bağlıdır; Chrome/Edge önerilir.
- ElevenLabs seslendirme isteği API kredisi tüketir.
- EKG analiz algoritması araştırma prototipidir, klinik kullanım için doğrulanmış değildir.
- 60 saniyeden kısa kayıtlarda HRV SDNN/RMSSD raporlanmaz. Bu, tüm HRV protokollerinin evrensel alt sınırı değildir; bu uygulamada yanlış güven izlenimini azaltan muhafazakâr bir ürün kuralıdır.


## Sürüm notu
Profil menüsü temel hesap bilgisini gösterir; profil fotoğrafı/görünen ad kalıcı bulut profiline henüz yazılmaz. Zeta animasyonu örnek merkez işaret ve bağımsız CSS halkalarıyla çizilir; orijinal logo görselini bileşene yerleştirmek için `assets/logo.png` dosyasını ekleyip bileşen içindeki merkez işaretini görselle değiştirin.
