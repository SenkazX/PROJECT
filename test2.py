#!/usr/bin/env python3
"""
Sistem Check Kelayakan Benih - Versi Dasar
Hanya menggunakan modul bawaan (csv, os, hashlib, datetime)
Data disimpan dalam file CSV (users.csv, seeds.csv, dll.)
"""

import csv              # Untuk membaca dan menulis data ke file CSV
import os               # Untuk interaksi dengan sistem operasi (membersihkan layar)
import sys              # Untuk fungsi keluar sistem (exit)
import hashlib          # Untuk mengenkripsi password (hashing)
from datetime import datetime # Untuk mencatat waktu saat ini (timestamp)
import time             # Untuk memberikan jeda waktu

# --- File Paths (Jalur File) ---
USER_FILE = 'users.csv'         # File data pengguna (username, password, role)
BENIH_FILE = 'seeds.csv'        # File data benih (nama, stok, kecocokan lahan)
TRANSAKSI_FILE = 'transactions.csv' # File data riwayat pembelian
FEEDBACK_FILE = 'feedback.csv'  # File data masukan/saran pengguna

# --- Helper Sederhana ---

def hash_pw(password: str) -> str:
    """Mengubah password menjadi hash SHA256 sederhana."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest() # Enkripsi password dengan SHA256

def enter():
    """Menunggu input [ENTER] untuk melanjutkan."""
    input("\ntekan [ENTER] untuk melanjutkan.....") # Fungsi untuk membuat jeda

def clear():
    """Membersihkan tampilan konsol."""
    os.system("cls" if os.name == "nt" else "clear") # Pilih perintah clear sesuai OS

# --- Operasi File (Basic CSV) ---

def load_csv(path: str) -> list:
    """Memuat data dari CSV ke list of dictionaries."""
    if not os.path.exists(path) or os.path.getsize(path) == 0: # Cek jika file tidak ada/kosong
        return [] # Kembalikan list kosong jika tidak ada data
    try:
        with open(path, newline='', encoding='utf-8') as f: # Buka file dalam mode baca
            reader = csv.DictReader(f) # Reader yang membaca setiap baris sebagai dictionary
            return list(reader) # Konversi semua baris menjadi list Python
    except Exception as e:
        print(f"Error saat membaca {path}: {e}")
        return []

def save_csv(path: str, rows: list, headers: list):
    """Menyimpan list of dictionaries ke file CSV (menimpa data lama)."""
    with open(path, 'w', newline='', encoding='utf-8') as f: # Buka file dalam mode tulis ('w')
        writer = csv.DictWriter(f, fieldnames=headers) # Penulis yang tahu nama-nama kolom
        writer.writeheader() # Tulis nama-nama kolom (header)
        writer.writerows(rows) # Tulis semua data baris

def append_csv(path: str, row: dict, headers: list):
    """Menambahkan satu baris data ke CSV. Membuat file/header jika belum ada."""
    file_exists = os.path.exists(path) and os.path.getsize(path) > 0 # Cek apakah file sudah ada dan tidak kosong
    with open(path, 'a', newline='', encoding='utf-8') as f: # Buka file dalam mode 'append' ('a')
        writer = csv.DictWriter(f, fieldnames=headers)
        if not file_exists:
            writer.writeheader() # Tulis header hanya jika file baru atau kosong
        writer.writerow(row) # Tulis baris data baru

# --- Inisialisasi Data Awal ---

def initialize_files():
    clear()
    print("Mengecek dan Inisialisasi Data Awal...")

    # 1. User Data
    user_headers = ['username','password_hash','role','fullname']
    df_users = load_csv(USER_FILE) # Muat data user
    if not df_users: # Jika data user kosong
        # Tambahkan admin default jika file kosong
        admin_data = {
            'username':'admin',
            'password_hash':hash_pw('admin'), # Password: 'admin'
            'role':'admin',
            'fullname':'Administrator Sistem'
        }
        append_csv(USER_FILE, admin_data, user_headers) # Simpan admin ke CSV
        df_users = [admin_data] # Perbarui data di memori

    # 2. Benih Data
    seed_headers = ['seed_id','name','seed_type','category','compatible_lahan','stock','notes']
    df_benih = load_csv(BENIH_FILE) # Muat data benih
    if not df_benih: # Jika data benih kosong
        # Tambahkan sampel benih
        sample_seeds = [
            {'seed_id':'S001','name':'Padi IR64','seed_type':'padi','category':'Beras','compatible_lahan':'lahan_tanam_basah;lahan_irigasi','stock':'100','notes':'Varietas umum'},
            {'seed_id':'S002','name':'Jagung Manis','seed_type':'jagung','category':'Pangan','compatible_lahan':'lahan_kering;lahan_subur','stock':'50','notes':'Cocok lahan kering'},
        ]
        save_csv(BENIH_FILE, sample_seeds, seed_headers) # Simpan sampel benih

    # 3. Transaksi dan Feedback (Memastikan file dibuat jika belum ada)
    load_csv(TRANSAKSI_FILE)  
    load_csv(FEEDBACK_FILE)  

    print("Inisialisasi selesai.")
    time.sleep(1) 

# --- Autentikasi ---

def find_user(username):
    """Mencari user berdasarkan username."""
    users = load_csv(USER_FILE)  
    for u in users:
        if u['username'] == username:
            return u # Kembalikan data user jika ditemukan
    return None # Kembalikan None jika tidak ada

def register_user():
    clear()
    print('=== Registrasi Pengguna Baru ===')
    uname = input('Username baru: ').strip()
    if find_user(uname):
        print('Username sudah ada.')
        enter()
        return
        
    fullname = input('Nama lengkap: ').strip()
    pw = input('Password: ').strip()
    pw2 = input('Ulangi password: ').strip()
    
    if pw != pw2:
        print('Password tidak cocok. Batal.')
        enter()
        return
        
    user_data = {
        'username': uname,
        'password_hash': hash_pw(pw),
        'role': 'user',
        'fullname': fullname
    }
    append_csv(USER_FILE, user_data, ['username','password_hash','role','fullname']) # Simpan user baru
    print('Registrasi berhasil. Silakan login.')
    enter()


def login():
    clear()
    print('=== Login Sistem ===')
    uname = input('Username: ').strip()
    user_data = find_user(uname)
    if not user_data:
        print('Pengguna tidak ditemukan.')
        enter()
        return None
    
    pw = input('Password: ').strip()
    
    if user_data['password_hash'] != hash_pw(pw): # Bandingkan hash password
        print('Password salah.')
        enter()
        return None
        
    print(f"Selamat datang, {user_data.get('fullname')} ({user_data['role']})")
    time.sleep(1)
    return user_data # Kembalikan data user jika login sukses

# --- Benih & Stok ---

def list_seeds():
    clear()
    seeds = load_csv(BENIH_FILE)
    if not seeds:
        print('Belum ada data benih.')
        enter()
        return
        
    print('\n=== Daftar Benih & Stok ===')
    # Tampilan tabel sederhana
    print('{:4} | {:20} | {:8} | {:6} | {}'.format('ID', 'Nama Benih', 'Tipe', 'Stok', 'Kecocokan Lahan'))
    print('-'*70)
    for s in seeds:
        print('{:4} | {:20} | {:8} | {:6} | {}'.format(s['seed_id'], s['name'][:20], s['seed_type'], s['stock'], s['compatible_lahan']))
    enter()


def update_stock():
    clear()
    print('\n=== Perbarui Stok Benih ===')
    list_seeds()
    seed_id = input('Masukkan ID benih yang akan diubah: ').strip()
    seeds = load_csv(BENIH_FILE)
    
    found_index = -1
    for i, s in enumerate(seeds): # Loop untuk mencari index benih
        if s['seed_id'] == seed_id:
            found_index = i
            break
            
    if found_index == -1:
        print('Benih tidak ditemukan.')
        enter()
        return
        
    s = seeds[found_index] # Ambil data benih yang ditemukan
    print(f"Benih: {s['name']}, Stok sekarang: {s['stock']}")
    change_str = input('Tambah/kurangi stok (angka, gunakan - untuk kurangi): ').strip()
    
    try:
        change = int(change_str)
        current_stock = int(s['stock'])
        new_stock = current_stock + change
        
        if new_stock < 0:
            print('Stok tidak boleh negatif.')
            enter()
            return
            
        s['stock'] = str(new_stock) # Update stok di list
        
        save_csv(BENIH_FILE, seeds, seeds[0].keys()) # Simpan seluruh list data benih
        print(f'Stok untuk {s["name"]} diperbarui menjadi {new_stock}.')
        
    except ValueError:
        print('Input stok harus berupa angka.')
        
    enter()

# --- Cek Kelayakan ---

def check_kelayakan():
    clear()
    print('\n=== Pengecekan Kelayakan Benih ===')
    seed_input = input('Masukkan ID atau nama benih: ').strip().lower()
    lahan = input('Jenis lahan yang tersedia (misal lahan_kering): ').strip().lower()
    
    seeds = load_csv(BENIH_FILE)
    match = None
    
    for s in seeds: # Cari benih berdasarkan ID atau Nama
        if s['seed_id'].lower() == seed_input or s['name'].lower() == seed_input:
            match = s
            break
            
    if not match:
        print('Benih tidak ditemukan.')
        enter()
        return
        
    # Logika Cek Kecocokan
    # Pisahkan string kecocokan lahan menjadi list (misal: 'lahan_kering;lahan_subur' -> ['lahan_kering', 'lahan_subur'])
    compatibles = [x.strip().lower() for x in match['compatible_lahan'].split(';') if x.strip()]
    
    print(f"\n--- Hasil Cek ---")
    print(f"Benih: {match['name']} (Tipe: {match['seed_type']}, Kategori: {match['category']})")
    
    if lahan in compatibles: # Cek apakah lahan pengguna ada dalam list kecocokan
        print('Status: COCOK ✅ — Lahan cocok dengan benih ini.')
    else:
        print('Status: TIDAK COCOK ⚠️ — Lahan tidak tercantum dalam kecocokan benih.')
        
    print('Keterangan:', match.get('notes','-'))
    enter()

# --- Transaksi Pembelian ---

def generate_id(prefix: str) -> str:
    """Membuat ID unik berdasarkan timestamp."""
    now = datetime.now()
    return f"{prefix}{now.strftime('%Y%m%d%H%M%S%f')[:-3]}"

def do_transaction(user_data):  
    clear()
    print('\n=== Transaksi Pembelian Benih ===')
    
    seeds = load_csv(BENIH_FILE)
    if not seeds:
        print('Tidak ada benih tersedia.')
        enter()
        return

    # Tampilkan daftar benih yang simpel
    print('\nDaftar Benih Tersedia:')
    print('{:4} | {:20} | {:6}'.format('ID', 'Nama Benih', 'Stok'))
    print('-'*35)
    for s in seeds:
        print('{:4} | {:20} | {:6}'.format(s['seed_id'], s['name'][:20], s['stock']))
                   
    seed_id = input('Pilih ID benih yang akan dibeli: ').strip()
    
    target = None
    target_index = -1
    for i, s in enumerate(seeds): # Cari benih yang akan dibeli
        if s['seed_id'] == seed_id:
            target = s
            target_index = i
            break
        
    if not target:
        print('Benih tidak ditemukan.')
        enter()
        return
        
    try:
        qty = int(input(f'Beli {target["name"]}. Masukkan jumlah (qty): ').strip())
    except ValueError:
        print('Jumlah harus angka.')
        enter()
        return
        
    stock = int(target['stock'])
    
    if qty <= 0:
        print('Jumlah harus > 0')
        enter()
        return
    if qty > stock:
        print('Stok tidak cukup.')
        enter()
        return
        
    price_per_unit = 5000 # Harga per unit (dibuat tetap untuk kesederhanaan)
    total = price_per_unit * qty
    
    confirm = input(f'Total harga {total}. Konfirmasi beli? (y/n): ').strip().lower()
    
    if confirm != 'y':
        print('Transaksi dibatalkan.')
        enter()
        return
        
    # 1. Update Stok
    new_stock = stock - qty
    seeds[target_index]['stock'] = str(new_stock)
    save_csv(BENIH_FILE, seeds, seeds[0].keys()) # Simpan benih dengan stok baru
    
    # 2. Catat Transaksi
    tx_data = {
        'tx_id': generate_id('TX'),
        'timestamp': datetime.now().isoformat(),
        'username': user_data['username'],  
        'seed_id': target['seed_id'],
        'seed_name': target['name'],
        'qty': str(qty),
        'price': str(total),
        'type':'purchase',
        'notes':'-'
    }
    append_csv(TRANSAKSI_FILE, tx_data, ['tx_id','timestamp','username','seed_id','seed_name','qty','price','type','notes']) # Catat transaksi
    
    print('Transaksi berhasil tercatat. Stok diperbarui.')
    enter()

# --- Feedback ---

def give_feedback(user_data):  
    clear()
    print('\n=== Kirim Feedback ===')
    msg = input('Tulis masukan/saran Anda: ').strip()
    
    if not msg:
        print('Pesan kosong, dibatalkan.')
        enter()
        return
        
    fb_data = {
        'fb_id': generate_id('FB'), 
        'timestamp': datetime.now().isoformat(), 
        'username': user_data['username'], 
        'message': msg
    }  
    append_csv(FEEDBACK_FILE, fb_data, ['fb_id','timestamp','username','message']) # Simpan feedback
    
    print('Terima kasih atas masukan Anda.')
    enter()

# --- Laporan Admin ---

def view_transactions():
    clear()
    txs = load_csv(TRANSAKSI_FILE)
    if not txs:
        print('Belum ada transaksi.')
        enter()
        return
    print('\n=== Daftar Transaksi (Pembelian Benih) ===')
    print('{:20} | {:10} | {:20} | {:5} | {}'.format('Waktu', 'User', 'Benih', 'Qty', 'Total Harga'))
    print('-'*70)
    for t in txs:
        time_format = t['timestamp'][:16].replace('T', ' ') # Format waktu yang lebih rapi
        print('{:20} | {:10} | {:20} | {:5} | {}'.format(time_format, t['username'], t['seed_name'][:20], t['qty'], t['price']))
    enter()


def view_feedbacks():
    clear()
    fbs = load_csv(FEEDBACK_FILE)  
    if not fbs:
        print('Belum ada feedback.')
        enter()
        return
    print('\n=== Daftar Feedback Pengguna ===')
    print('{:20} | {:10} | {}'.format('Waktu', 'User', 'Pesan'))
    print('-'*50)
    for f in fbs:
        time_format = f['timestamp'][:16].replace('T', ' ')
        print('{:20} | {:10} | {}'.format(time_format, f['username'], f['message']))
    enter()

# --- Menu ---

def menu_admin(user_data):  
    while True:
        clear()
        print(f"\n===== MENU ADMIN ({user_data['username']}) =====")
        print('1. Lihat daftar benih')
        print('2. Perbarui stok benih')
        print('3. Cek kelayakan benih')
        print('4. Lihat transaksi')
        print('5. Lihat feedback')
        print('6. Registrasi user baru')
        print('0. Logout')
        
        choice = input('Pilih Menu (0-6): ').strip()
        
        if choice=='1':
            list_seeds()
        elif choice=='2':
            update_stock()
        elif choice=='3':
            check_kelayakan()
        elif choice=='4':
            view_transactions()
        elif choice=='5':
            view_feedbacks()
        elif choice=='6':
            register_user()
        elif choice=='0':
            break
        else:
            print('Pilihan tidak dikenal.')
            enter()


def menu_user(user_data):  
    while True:
        clear()
        print(f"\n===== MENU PENGGUNA ({user_data['username']}) =====")
        print('1. Lihat daftar benih')
        print('2. Cek kelayakan benih')
        print('3. Beli benih (Transaksi)')
        print('4. Kirim feedback')
        print('0. Logout')
        
        choice = input('Pilih Menu (0-4): ').strip()
        
        if choice=='1':
            list_seeds()
        elif choice=='2':
            check_kelayakan()
        elif choice=='3':
            do_transaction(user_data)  
        elif choice=='4':
            give_feedback(user_data)  
        elif choice=='0':
            break
        else:
            print('Pilihan tidak dikenal.')
            enter()

# --- Main Program ---

def main():
    initialize_files() # Pastikan file data sudah siap
    
    while True:
        clear()
        print("===== SISTEM CHECK KELAYAKAN BENIH DASAR =====")
        print("""
            1. Login
            2. Registrasi 
            0. Keluar
""")
        ch = input('Pilih Menu (0-2): ').strip()
        
        if ch=='1':
            user_data = login()  
            if user_data:  # Jika login berhasil
                if user_data['role']=='admin':  
                    menu_admin(user_data)  # Masuk ke menu admin
                else:
                    menu_user(user_data)  # Masuk ke menu user
        elif ch=='2':
            register_user()
        elif ch=='0':
            print('Keluar. Sampai jumpa!')
            break
        else:
            print('Pilihan tidak dikenal.')
            enter()

if __name__ == '__main__':
    try:
        main() # Panggil fungsi utama saat program dijalankan
    except KeyboardInterrupt:
        print('\nDibatalkan oleh pengguna. Keluar...')
        sys.exit(0)