# Extract Model and Schema (Laravel)

CLI tool untuk extract schema database MySQL berdasarkan model Laravel, lalu output ke format Markdown.

---

## Fitur

- Auto scan semua model di `app/Models`
- Deteksi nama table dari:
    - `protected $table`
    - fallback ke naming convention Laravel

- Ambil struktur kolom langsung dari database
- Output ke file `.md`
- Support:
    - `.env` Laravel
    - input database interaktif
    - override database via CLI

---

## Requirements

- Python 3.8+
- MySQL / MariaDB
- Laravel project (wajib ada `.env`)

Install dependency:

```bash
pip install pymysql python-dotenv click
```

---

## Instalasi (Global CLI)

### Opsi 1 (Recommended)

```bash
mv extract_model_schema.py extract-model-and-schema
chmod +x extract-model-and-schema
sudo mv extract-model-and-schema /usr/local/bin/
```

Test:

```bash
extract-model-and-schema
```

---

### Opsi 2 (Tanpa sudo)

```bash
mkdir -p ~/.local/bin
mv extract-model-and-schema ~/.local/bin/
chmod +x ~/.local/bin/extract-model-and-schema
```

Tambahkan ke PATH:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

---

## Cara Pakai

Masuk ke root project Laravel:

```bash
cd project-laravel
```

### Jalankan

```bash
extract-model-and-schema
```

---

## Flow Behavior

1. Ambil config dari `.env`
2. Cek `DB_DATABASE`
3. Jika tidak ada:
    - tampilkan list database
    - user pilih manual

4. Connect ke database
5. Scan semua model
6. Generate schema
7. Simpan ke `schema_dump.md`

---

## Output Contoh

```md
## Table: `users`

| Column | Type         | Null | Key | Default | Extra          |
| ------ | ------------ | ---- | --- | ------- | -------------- |
| id     | bigint       | NO   | PRI | NULL    | auto_increment |
| name   | varchar(255) | NO   |     | NULL    |                |
```

---

## CLI Options

```bash
extract-model-and-schema --database=nama_db
extract-model-and-schema --output=hasil.md
extract-model-and-schema --models-path=app/Models
```

---

## Konfigurasi

Ambil dari `.env` Laravel:

```env
DB_HOST=127.0.0.1
DB_USERNAME=root
DB_PASSWORD=
DB_DATABASE=your_db
```

---

## Limitations

- Tidak support:
    - relasi (belongsTo, hasMany)
    - foreign key detail
    - index detail

- Naming table plural masih naive
- Parsing model pakai regex (bisa miss edge case)

---

## Error Handling

- `.env` tidak ada → error
- database tidak valid → gagal connect
- table tidak ditemukan → skip dengan log

---

## Troubleshooting

### Command tidak dikenali

Cek PATH:

```bash
echo $PATH
```

Pastikan `/usr/local/bin` atau `~/.local/bin` ada.

---

### Tidak bisa connect database

- cek `.env`
- pastikan MySQL running
- cek user & password

---

## Development Notes

Kenapa pakai Python:

- cepat untuk scripting lintas project
- tidak tergantung Laravel runtime

Kalau butuh versi lebih akurat:

- gunakan Laravel Artisan Command
- atau Doctrine DBAL

---

## Roadmap (optional improvement)

- Export ke Excel
- Generate ERD
- Parse relasi model
- Support multi connection Laravel

---

## Summary

Tool ini cocok untuk:

- audit schema cepat
- dokumentasi database
- debugging struktur table

Cara pakai:

```bash
extract-model-and-schema
```

Done.
