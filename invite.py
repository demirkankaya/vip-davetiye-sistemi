import tkinter as tk
from tkinter import messagebox
import sqlite3

# --- VERİTABANI BAĞLANTISI VE KURULUMU ---
# Eski dosyayla çakışmaması için v2 adında yeni bir veritabanı oluşturuyoruz
baglanti = sqlite3.connect("davetiyeler_v2.db")
imlec = baglanti.cursor()

# Tabloyu oluştur (Telefon kaldırıldı, Kim Olduğu eklendi)
imlec.execute('''
    CREATE TABLE IF NOT EXISTS davetliler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isim TEXT NOT NULL,
        soyisim TEXT NOT NULL,
        kim_oldugu TEXT NOT NULL,
        davet_eden TEXT NOT NULL
    )
''')
baglanti.commit()


def kisi_ekle():
    isim = entry_isim.get().strip().capitalize()
    soyisim = entry_soyisim.get().strip().upper()
    kim_oldugu = entry_kim_oldugu.get().strip().title()
    davet_eden = entry_davet_eden.get().strip().title()

    if not isim or not soyisim or not kim_oldugu or not davet_eden:
        messagebox.showwarning("Eksik Bilgi", "Lütfen tüm alanları doldurun!")
        return

    # Telefon olmadığı için aynı isim ve soyisimde biri var mı diye kontrol ediyoruz
    imlec.execute("SELECT * FROM davetliler WHERE isim = ? AND soyisim = ?", (isim, soyisim))
    if imlec.fetchone():
        cevap = messagebox.askyesno("Uyarı", f"{isim} {soyisim} adına kayıtlı biri zaten var.\nYine de eklemek istiyor musunuz?")
        if not cevap:
            return

    # Veritabanına yeni kaydı ekle
    imlec.execute("INSERT INTO davetliler (isim, soyisim, kim_oldugu, davet_eden) VALUES (?, ?, ?, ?)", 
                  (isim, soyisim, kim_oldugu, davet_eden))
    baglanti.commit()
    
    messagebox.showinfo("Başarılı", "Davetli başarıyla sisteme eklendi!")
    
    # Giriş kutularını temizle
    entry_isim.delete(0, tk.END)
    entry_soyisim.delete(0, tk.END)
    entry_kim_oldugu.delete(0, tk.END)
    entry_davet_eden.delete(0, tk.END)


def listeyi_goster():
    liste_penceresi = tk.Toplevel(pencere)
    liste_penceresi.title("Kayıtlı Davetliler Listesi")
    liste_penceresi.geometry("700x500") # Bilgiler sığsın diye biraz daha genişlettik
    liste_penceresi.configure(bg="#f0f4f8")

    tk.Label(liste_penceresi, text="Tüm Davetliler", font=("Segoe UI", 16, "bold"), bg="#f0f4f8", fg="#2c3e50").pack(pady=(20, 10))

    frame_liste = tk.Frame(liste_penceresi, bg="#f0f4f8")
    frame_liste.pack(fill="both", expand=True, padx=20, pady=10)

    scrollbar = tk.Scrollbar(frame_liste)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    liste_kutusu = tk.Listbox(frame_liste, font=font_normal, width=70, height=15, bg="#ffffff", fg="#2c3e50", selectbackground="#3498db", relief="solid", bd=1, yscrollcommand=scrollbar.set)
    liste_kutusu.pack(side=tk.LEFT, fill="both", expand=True)
    scrollbar.config(command=liste_kutusu.yview)

    # Ekrandaki metinleri veritabanındaki ID'ler ile eşleştirmek için bir sözlük
    liste_id_haritasi = {}

    def listeyi_guncelle(sirali_liste=None):
        liste_kutusu.delete(0, tk.END)
        liste_id_haritasi.clear()
        
        # Veritabanından tüm kayıtları çek (ID dahil)
        imlec.execute("SELECT id, isim, soyisim, kim_oldugu, davet_eden FROM davetliler")
        kayitlar = imlec.fetchall()
        
        # Eğer sıralama yapıldıysa ekrandaki metinleri kullan, yapılmadıysa veritabanındakileri oluştur
        olusturulan_metinler = []
        for kayit in kayitlar:
            k_id, isim, soyisim, kim_oldugu, davet_eden = kayit
            gosterilecek = f"{isim} {soyisim}  -  [ {kim_oldugu} ]  -  (Davet: {davet_eden})"
            liste_id_haritasi[gosterilecek] = k_id # Metni ID'ye bağla
            olusturulan_metinler.append(gosterilecek)
            
        gosterilecek_liste = sirali_liste if sirali_liste else olusturulan_metinler
        
        for metin in gosterilecek_liste:
            liste_kutusu.insert(tk.END, metin)

    # Pencere açıldığında listeyi doldur
    listeyi_guncelle()

    def secileni_sil():
        secim = liste_kutusu.curselection()
        if not secim:
            messagebox.showwarning("Uyarı", "Lütfen silmek için listeden bir kişi seçin!", parent=liste_penceresi)
            return
        
        secilen_metin = liste_kutusu.get(secim[0])
        
        # Arka plandaki ID'yi bul
        silinecek_id = liste_id_haritasi.get(secilen_metin)
        
        if silinecek_id:
            # Veritabanından ID'ye göre sil
            imlec.execute("DELETE FROM davetliler WHERE id = ?", (silinecek_id,))
            baglanti.commit()
            
            listeyi_guncelle() # Listeyi yenile
            messagebox.showinfo("Silindi", "Seçili kişi başarıyla veritabanından çıkarıldı.", parent=liste_penceresi)

    sirala_az_mi = True 

    def alfabetik_sirala():
        nonlocal sirala_az_mi
        mevcut_liste = list(liste_kutusu.get(0, tk.END))
        
        if not mevcut_liste:
            return
            
        def turkce_kural(metin):
            ceviri = str.maketrans("çğıöşüÇĞIİÖŞÜ", "cgiosuCGIIOSU")
            return metin.translate(ceviri)
        
        mevcut_liste.sort(key=turkce_kural, reverse=not sirala_az_mi)
        
        if sirala_az_mi:
            btn_sirala.config(text="Z-A Sırala", bg="#d35400")
            sirala_az_mi = False
        else:
            btn_sirala.config(text="A-Z Sırala", bg="#f39c12")
            sirala_az_mi = True
            
        listeyi_guncelle(sirali_liste=mevcut_liste)

    frame_liste_butonlar = tk.Frame(liste_penceresi, bg="#f0f4f8")
    frame_liste_butonlar.pack(pady=15)

    btn_sil = tk.Button(frame_liste_butonlar, text="Seçileni Çıkar", font=font_baslik, bg="#e74c3c", fg="white", width=15, relief="flat", command=secileni_sil)
    btn_sil.grid(row=0, column=0, padx=10, ipady=5)

    btn_sirala = tk.Button(frame_liste_butonlar, text="A-Z Sırala", font=font_baslik, bg="#f39c12", fg="white", width=15, relief="flat", command=alfabetik_sirala)
    btn_sirala.grid(row=0, column=1, padx=10, ipady=5)


# --- ANA EKRAN (GUI) TASARIMI ---

pencere = tk.Tk()
pencere.title("VIP Davetiye Yönetim Sistemi")
pencere.geometry("550x500")
pencere.configure(bg="#f0f4f8")

font_baslik = ("Segoe UI", 12, "bold")
font_normal = ("Segoe UI", 11)

tk.Label(pencere, text="Yeni Davetli Ekle", font=("Segoe UI", 16, "bold"), bg="#f0f4f8", fg="#2c3e50").pack(pady=(30, 10))

frame_giris = tk.Frame(pencere, bg="#ffffff", padx=20, pady=20, relief="flat", bd=0)
frame_giris.pack(pady=10, fill="x", padx=40)

tk.Label(frame_giris, text="İsim:", font=font_baslik, bg="#ffffff", fg="#34495e").grid(row=0, column=0, sticky="w", pady=5)
entry_isim = tk.Entry(frame_giris, font=font_normal, width=32, bg="#fdfdfd", relief="solid", bd=1)
entry_isim.grid(row=0, column=1, pady=5, padx=10)

tk.Label(frame_giris, text="Soyisim:", font=font_baslik, bg="#ffffff", fg="#34495e").grid(row=1, column=0, sticky="w", pady=5)
entry_soyisim = tk.Entry(frame_giris, font=font_normal, width=32, bg="#fdfdfd", relief="solid", bd=1)
entry_soyisim.grid(row=1, column=1, pady=5, padx=10)

# Değişen Kısım: Kim Olduğu
tk.Label(frame_giris, text="Kim Olduğu:", font=font_baslik, bg="#ffffff", fg="#34495e").grid(row=2, column=0, sticky="w", pady=5)
entry_kim_oldugu = tk.Entry(frame_giris, font=font_normal, width=32, bg="#fdfdfd", relief="solid", bd=1)
entry_kim_oldugu.grid(row=2, column=1, pady=5, padx=10)

tk.Label(frame_giris, text="Kimin Davetlisi:", font=font_baslik, bg="#ffffff", fg="#34495e").grid(row=3, column=0, sticky="w", pady=5)
entry_davet_eden = tk.Entry(frame_giris, font=font_normal, width=32, bg="#fdfdfd", relief="solid", bd=1)
entry_davet_eden.grid(row=3, column=1, pady=5, padx=10)

frame_butonlar = tk.Frame(pencere, bg="#f0f4f8")
frame_butonlar.pack(pady=20)

btn_giris = tk.Button(frame_butonlar, text="Davetliyi Sisteme Ekle", font=font_baslik, bg="#27ae60", fg="white", width=25, relief="flat", command=kisi_ekle)
btn_giris.grid(row=0, column=0, pady=5, ipady=5)

btn_liste_goster = tk.Button(frame_butonlar, text="Davetli Listesini Gör 📋", font=font_baslik, bg="#2980b9", fg="white", width=25, relief="flat", command=listeyi_goster)
btn_liste_goster.grid(row=1, column=0, pady=10, ipady=5)

pencere.mainloop()

# Uygulama kapandığında veritabanı bağlantısını güvenlice kapat
baglanti.close()