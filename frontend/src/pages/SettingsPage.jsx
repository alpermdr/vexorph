import React, { useState, useEffect } from 'react';
import api from '../api/client';
import styles from './SettingsPage.module.css';

export default function SettingsPage() {
  const [keys, setKeys] = useState({
    openai_api_key: '',
    anthropic_api_key: '',
    gemini_api_key: '',
    deepseek_api_key: '',
    groq_api_key: '',
  });

  const [maskedKeys, setMaskedKeys] = useState({});
  const [showKeys, setShowKeys] = useState({});
  const [adminToken, setAdminToken] = useState(
    () => localStorage.getItem('vexorph.adminToken') || ''
  );
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState(null);

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    try {
      const res = await api.get('/settings');
      if (res.data && res.data.api_keys) {
        setMaskedKeys(res.data.api_keys);
      }
    } catch (err) {
      console.error('Ayarlar yüklenemedi:', err);
    }
  };

  const handleInputChange = (field, value) => {
    setKeys(prev => ({ ...prev, [field]: value }));
  };

  const toggleShow = (field) => {
    setShowKeys(prev => ({ ...prev, [field]: !prev[field] }));
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMsg(null);
    try {
      const payload = {};
      Object.keys(keys).forEach(k => {
        if (keys[k] && keys[k].trim()) {
          payload[k] = keys[k].trim();
        }
      });

      if (adminToken.trim()) {
        localStorage.setItem('vexorph.adminToken', adminToken.trim());
      } else {
        localStorage.removeItem('vexorph.adminToken');
      }

      const res = await api.post('/settings', payload);
      setMsg({
        type: 'success',
        text: res.data?.restart_required
          ? 'API Anahtarları kaydedildi. Tüm worker\'larda geçerli olması için servisi yeniden başlatın.'
          : 'API Anahtarları başarıyla güncellendi!',
      });
      setKeys({
        openai_api_key: '',
        anthropic_api_key: '',
        gemini_api_key: '',
        deepseek_api_key: '',
        groq_api_key: '',
      });
      await fetchSettings();
    } catch (err) {
      console.error('Kaydetme hatası:', err);
      const status = err?.response?.status;
      setMsg({
        type: 'error',
        text: status === 401 || status === 403
          ? 'Yönetici belirteci geçersiz. Sunucudaki ADMIN_TOKEN değerini girip tekrar deneyin.'
          : 'API Anahtarları güncellenirken bir hata oluştu.',
      });
    } finally {
      setSaving(false);
    }
  };

  const providerFields = [
    {
      id: 'openai_api_key',
      label: 'OpenAI API Key',
      placeholder: 'sk-proj-...',
      icon: 'smart_toy',
    },
    {
      id: 'anthropic_api_key',
      label: 'Anthropic (Claude) API Key',
      placeholder: 'sk-ant-api...',
      icon: 'psychology',
    },
    {
      id: 'gemini_api_key',
      label: 'Google Gemini API Key',
      placeholder: 'AIzaSy...',
      icon: 'auto_awesome',
    },
    {
      id: 'deepseek_api_key',
      label: 'DeepSeek API Key',
      placeholder: 'sk-...',
      icon: 'neurology',
    },
    {
      id: 'groq_api_key',
      label: 'Groq API Key',
      placeholder: 'gsk_...',
      icon: 'speed',
    },
  ];

  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <h1 className={styles.title}>Ayarlar</h1>
        <p className={styles.subtitle}>Model sağlayıcılarınız için API anahtarlarını kolayca yapılandırın.</p>
      </header>

      <div className={styles.content}>
        {/* API KEYS SECTION */}
        <div className={styles.section}>
          <div className={styles.sectionHeader}>
            <span className="material-symbols-outlined" style={{ color: '#2660ff' }}>key</span>
            <h2>API Anahtarları Yönetimi</h2>
          </div>

          <div className={styles.card}>
            <form onSubmit={handleSave} className={styles.pwForm}>
              {msg && (
                <div className={`${styles.msg} ${msg.type === 'success' ? styles.success : styles.error}`}>
                  <span className="material-symbols-outlined">
                    {msg.type === 'success' ? 'check_circle' : 'error'}
                  </span>
                  {msg.text}
                </div>
              )}

              <div className={styles.field}>
                <label className={styles.label} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#2660ff' }}>
                    admin_panel_settings
                  </span>
                  Yönetici Belirteci (ADMIN_TOKEN)
                </label>
                <div className={styles.inputWrap}>
                  <input
                    type="password"
                    className={styles.input}
                    placeholder="Sunucudaki ADMIN_TOKEN değeri (yerelde boş bırakılabilir)"
                    value={adminToken}
                    onChange={e => setAdminToken(e.target.value)}
                    autoComplete="off"
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gap: 16 }}>
                {providerFields.map(p => {
                  const hasMasked = Boolean(maskedKeys[p.id]);
                  return (
                    <div key={p.id} className={styles.field}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <label className={styles.label} style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                          <span className="material-symbols-outlined" style={{ fontSize: 16, color: '#2660ff' }}>
                            {p.icon}
                          </span>
                          {p.label}
                        </label>
                        {hasMasked && (
                          <span className={styles.statusBadgeActive}>
                            <span className={styles.statusDotActive} />
                            Aktif: {maskedKeys[p.id]}
                          </span>
                        )}
                      </div>

                      <div className={styles.inputWrap}>
                        <input
                          type={showKeys[p.id] ? 'text' : 'password'}
                          className={styles.input}
                          placeholder={hasMasked ? 'Mevcut anahtarı değiştirmek için yeni değer girin...' : p.placeholder}
                          value={keys[p.id]}
                          onChange={e => handleInputChange(p.id, e.target.value)}
                        />
                        <button
                          type="button"
                          className={styles.eyeBtn}
                          onClick={() => toggleShow(p.id)}
                          title={showKeys[p.id] ? 'Gizle' : 'Göster'}
                        >
                          <span className="material-symbols-outlined" style={{ fontSize: 18 }}>
                            {showKeys[p.id] ? 'visibility_off' : 'visibility'}
                          </span>
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 12 }}>
                <button
                  type="submit"
                  disabled={saving}
                  className={styles.btnPrimary}
                >
                  {saving ? (
                    <>
                      <span className="material-symbols-outlined anim-spin" style={{ fontSize: 18 }}>sync</span>
                      Kaydediliyor...
                    </>
                  ) : (
                    <>
                      <span className="material-symbols-outlined" style={{ fontSize: 18 }}>save</span>
                      Anahtarları Kaydet
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* QUICK ACCESS SECTION */}
        <div className={styles.section}>
          <div className={styles.sectionHeader}>
            <span className="material-symbols-outlined">link</span>
            <h2>Hızlı Erişim</h2>
          </div>
          <div className={styles.card}>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              <a href="/" className={styles.quickLink}>
                <span className="material-symbols-outlined" style={{ fontSize: 18 }}>home</span>
                Ana Sayfa
              </a>
              <a href="/dashboard/chat" className={styles.quickLink}>
                <span className="material-symbols-outlined" style={{ fontSize: 18 }}>forum</span>
                Chat
              </a>
              <a href="/dashboard/cluster" className={styles.quickLink}>
                <span className="material-symbols-outlined" style={{ fontSize: 18 }}>hub</span>
                Cluster
              </a>
              <a href="/dashboard/team" className={styles.quickLink}>
                <span className="material-symbols-outlined" style={{ fontSize: 18 }}>groups</span>
                Team
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
