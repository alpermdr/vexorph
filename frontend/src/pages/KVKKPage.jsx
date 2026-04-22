import React from 'react';
import { useNavigate } from 'react-router-dom';
import styles from './KVKKPage.module.css';

export default function KVKKPage() {
  const navigate = useNavigate();

  return (
    <div className={styles.root}>
      <button className={styles.backBtn} onClick={() => navigate(-1)}>
        <span className="material-symbols-outlined">arrow_back</span>
        Geri Dön
      </button>
      
      <h1 className={styles.title}>KVKK Aydınlatma Metni</h1>
      
      <div className={styles.content}>
        <p><strong>Son Güncelleme:</strong> 21 Nisan 2026</p>
        
        <p><strong>VEXORPH YAZILIM VE TEKNOLOJİ ANONİM ŞİRKETİ</strong> ("Şirket") olarak, kullanıcılarımızın kişisel verilerinin güvenliği ve gizliliği en öncelikli konumuzdur. 6698 sayılı Kişisel Verilerin Korunması Kanunu ("Kanun") ve ilgili mevzuat çerçevesinde, verilerinizin işlenme süreçleri hakkında sizi bilgilendirmek isteriz.</p>

        <h2>1. Veri Sorumlusu</h2>
        <p>Kişisel verileriniz, veri sorumlusu sıfatıyla <strong>VEXORPH</strong> ("Platform") tarafından işlenmektedir. Platform, kullanıcı verilerinin güvenliğini en üst seviyede tutmayı taahhüt eder.</p>
        <p style={{ fontSize: '14px', opacity: 0.8 }}>
          <strong>İletişim:</strong> kvkk@vexorph.com
        </p>

        <h2>2. Kişisel Verilerin Toplanma Yöntemi ve Hukuki Sebebi</h2>
        <p>Kişisel verileriniz, Platformumuzu kullanımınız sırasında elektronik ortamda (web arayüzü, API bağlantıları ve çerezler) tamamen otomatik yollarla toplanmaktadır.</p>
        <p><strong>Çerezler:</strong> Platformda yalnızca hizmetin sunulması için zorunlu olan teknik çerezler ve performans analizi için anonimleştirilmiş çerezler kullanılmaktadır.</p>
        <p>Söz konusu veriler, Kanun'un 5. maddesinde yer alan;</p>
        <ul>
          <li>Bir sözleşmenin kurulması veya ifasıyla doğrudan doğruya ilgili olması,</li>
          <li>Veri sorumlusunun meşru menfaatleri için veri işlenmesinin zorunlu olması</li>
        </ul>
        <p>hukuki sebeplerine dayalı olarak işlenmektedir.</p>

        <h2>3. İşlenen Veri Türleri</h2>
        <p>Platformumuzu kullanımınız sırasında aşağıdaki veriler işlenebilmektedir:</p>
        <ul>
          <li><strong>Kimlik ve İletişim Bilgileri:</strong> Kullanıcı adı, e-posta adresi, sistem anahtarı (vX-Key).</li>
          <li><strong>Kullanım Verileri:</strong> Sorgu istatistikleri, model tercihleri, token kullanım geçmişi.</li>
          <li><strong>Teknik Veriler:</strong> IP adresi, cihaz bilgileri, tarayıcı türü, trafik kayıtları.</li>
        </ul>

        <h2>4. Veri İşleme Amaçları</h2>
        <p>Kişisel verileriniz aşağıdaki amaçlarla işlenmektedir:</p>
        <ul>
          <li><strong>Hizmet Sunumu:</strong> Yapay zeka sorgularının orkestrasyonu ve en uygun modele yönlendirilmesi.</li>
          <li><strong>Güvenlik:</strong> Yetkisiz erişimlerin tespiti ve Platform güvenliğinin sağlanması.</li>
          <li><strong>Geliştirme:</strong> Performans analizi ve maliyet optimizasyonu (anonimleştirilmiş verilerle).</li>
        </ul>

        <h2>5. Kişisel Verilerin Aktarılması ve Yurt Dışı Aktarım</h2>
        <p>Hizmetin doğası gereği, verileriniz yurt dışında yerleşik yapay zeka servis sağlayıcılarına (OpenAI, Anthropic, Google) aktarılmaktadır. Bu aktarımlar, hizmetin ifası için zorunlu olması kapsamında ve uçtan uca şifreleme protokolleri ile gerçekleştirilmektedir.</p>

        <h2>6. Veri Saklama Süreleri</h2>
        <p>Kişisel verileriniz, işleme amacının gerektirdiği süre boyunca saklanmaktadır. Süre sonunda verileriniz silinir, yok edilir veya anonim hale getirilir.</p>

        <h2>7. Veri Sahibi Hakları (Kanun Madde 11)</h2>
        <p>Kanun uyarınca; verilerinizin işlenip işlenmediğini öğrenme, silinmesini talep etme ve otomatik sistemlerle yapılan analize itiraz etme haklarına sahipsiniz.</p>

        <h2>8. İletişim ve Başvuru</h2>
        <p>Taleplerinizi <strong>kvkk@vexorph.com</strong> adresine e-posta yoluyla iletebilirsiniz. Başvurunuz en geç 30 gün içinde incelenerek tarafınıza bilgi verilecektir.</p>

        <hr style={{ margin: '40px 0', opacity: 0.1 }} />
        <p style={{ fontSize: '12px', textAlign: 'center' }}>Bu metin Platform standartları uyarınca hazırlanmış olup, yasal gerekliliklere göre güncellenmektedir.</p>
      </div>
    </div>
  );
}
