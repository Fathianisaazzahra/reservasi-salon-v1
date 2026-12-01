# 🌸 Reservasi Salon: Secure Containerized Application

Aplikasi web sederhana untuk mengelola reservasi salon kecantikan, dibangun dengan **Python + Flask + SQLite**, dikemas dalam **Docker**, lalu diamankan dengan authentication, RBAC, secret management, dan container hardening.

Proyek ini adalah Tugas Personal **Secure Containerized Application**:
**Build → Containerize → Test → Secure → Document**

> **Nama:** [Nama Lengkap] | **NIM:** [NIM] | **Kelas:** [Kelas] | **Mata Kuliah:** [Nama Mata Kuliah]

---

## Daftar Isi

- [Fitur](#fitur)
- [Teknologi](#teknologi)
- [Struktur Project](#struktur-project)
- [Cara Menjalankan (Docker)](#cara-menjalankan-docker)
- [Akun Login](#akun-login)
- [Menjalankan Tanpa Docker (Opsional)](#menjalankan-tanpa-docker-opsional)
- [Mengganti Password](#mengganti-password)
- [Fitur Keamanan](#fitur-keamanan)
- [Security Audit Matrix](#security-audit-matrix)
- [Pengujian Keamanan](#pengujian-keamanan)
- [Screenshot](#screenshot)
- [Keterbatasan](#keterbatasan)

---

## Fitur

| Fitur | Admin | User |
| --- | :---: | :---: |
| Login dan logout | ✅ | ✅ |
| Melihat daftar reservasi | ✅ | ✅ |
| Menambah reservasi | ✅ | ❌ |
| Mengubah status reservasi (Menunggu, Dikonfirmasi, Selesai, Batal) | ✅ | ❌ |
| Menghapus reservasi | ✅ | ❌ |
| Halaman `/admin` | ✅ | ❌ (403 ACCESS DENIED) |

## Teknologi

- Python 3.12 dan Flask 3.0.3
- SQLite
- Docker (image `python:3.12-slim`)
- VS Code, Docker Desktop, Git, GitHub

## Struktur Project

```
reservasi-salon/
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
├── README.md
├── templates/
│   ├── index.html
│   └── login.html
└── docs/
    └── screenshots/
```

> File `.env` (berisi password asli) **tidak** disertakan di repository. Buat sendiri dari `.env.example`.

---

## Cara Menjalankan (Docker)

### 1. Prasyarat

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) sudah terinstal dan berjalan
- Git

Cek dengan:

```bash
docker --version
```

### 2. Clone repository

```bash
git clone [URL-REPOSITORY]
cd reservasi-salon
```

### 3. Buat file `.env`

Salin dari contoh:

```bash
# Linux / macOS / Git Bash
cp .env.example .env

# Windows (PowerShell)
copy .env.example .env
```

Lalu edit `.env` dan isi dengan nilai kamu sendiri:

```
SECRET_KEY=isi_dengan_string_acak_panjang
ADMIN_PASSWORD=GantiPasswordAdminKuat!
USER_PASSWORD=GantiPasswordUserKuat!
```

Cara membuat `SECRET_KEY` acak:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

> Jangan memakai tanda kutip atau spasi di `.env`. Tulis `ADMIN_PASSWORD=abc123`, bukan `ADMIN_PASSWORD="abc123"`.

### 4. Build image

```bash
docker build -t salon:v2 .
docker images
```

### 5. Jalankan container

```bash
docker run -d --name salon-v2 -p 5000:5000 --env-file .env salon:v2
docker ps
```

Agar data reservasi tetap ada setelah container dihapus, tambahkan volume:

```bash
docker run -d --name salon-v2 -p 5000:5000 --env-file .env -v salon_data:/app/data salon:v2
```

### 6. Buka aplikasi

Buka browser ke **http://localhost:5000** dan login.

### Menghentikan dan menghapus container

```bash
docker rm -f salon-v2
```

---

## Akun Login

Dua akun dibuat otomatis saat aplikasi pertama kali berjalan. Password diambil dari file `.env`.

| Username | Role | Password |
| --- | --- | --- |
| `admin` | admin | nilai `ADMIN_PASSWORD` di `.env` |
| `user1` | user | nilai `USER_PASSWORD` di `.env` |

## Menjalankan Tanpa Docker (Opsional)

```bash
pip install -r requirements.txt
```

Set environment variable lalu jalankan:

```bash
# Linux / macOS / Git Bash
export SECRET_KEY=isi_string_acak
export ADMIN_PASSWORD=GantiPasswordAdminKuat!
export USER_PASSWORD=GantiPasswordUserKuat!
python app.py
```

```powershell
# Windows (PowerShell)
$env:SECRET_KEY="isi_string_acak"
$env:ADMIN_PASSWORD="GantiPasswordAdminKuat!"
$env:USER_PASSWORD="GantiPasswordUserKuat!"
python app.py
```

## Mengganti Password

Image tidak perlu di-build ulang karena `.env` tidak masuk ke image.

1. Edit nilai `ADMIN_PASSWORD` / `USER_PASSWORD` di `.env`
2. Hapus container lama: `docker rm -f salon-v2`
3. Jalankan ulang dengan perintah `docker run` di atas

> `docker restart` saja tidak cukup, karena environment variable ditetapkan saat container dibuat.

---

## Fitur Keamanan

| Area | Penerapan |
| --- | --- |
| **Authentication** | Login username dan password. Password disimpan sebagai hash (Werkzeug), bukan teks asli. Session cookie memakai `HttpOnly` dan `SameSite=Lax`. |
| **Authorization / RBAC** | Dua role: `admin` dan `user`. Pengecekan role dilakukan di server pada setiap route lewat decorator `role_required`, bukan sekadar menyembunyikan tombol. |
| **Least privilege** | User hanya dapat melihat jadwal. Pengelolaan data hanya untuk admin. |
| **Secret management** | `SECRET_KEY` dan password akun dibaca dari environment variable. Tidak ada credential di source code. `.env` masuk `.gitignore` dan `.dockerignore`. |
| **Container security** | Image minimal `python:3.12-slim`, aplikasi berjalan sebagai **non-root user** (`appuser`), `.dockerignore`, dan tidak ada secret di dalam image. |
| **Logging / monitoring** | Login berhasil/gagal, akses ditolak, dan perubahan data reservasi dicatat dan dapat dilihat dengan `docker logs salon-v2`. |

### Prinsip Zero Trust pada aplikasi ini

```
User → Authentication → Authorization → Least Privilege → Application → Database
```

Setiap request diverifikasi (sesi dan role), diberi hak minimum, dan aktivitas pentingnya dicatat.

---

## Security Audit Matrix

| No | Asset | Threat | Vulnerability | Risk | Security Control | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Akun pengguna | Akses tanpa identitas | Tidak ada login | High | Authentication + hash password | Fixed |
| 2 | Data reservasi pelanggan | Data diubah/dihapus sembarang orang | Tidak ada otorisasi | High | RBAC (admin/user) | Fixed |
| 3 | Source code | Kebocoran secret | Secret hard-code | High | Environment variable | Fixed |
| 4 | Container | Privilege escalation | Berjalan sebagai root | Medium | Non-root user | Fixed |
| 5 | Repo/image | Secret ikut ter-publish | `.env` tidak di-ignore | Medium | `.dockerignore` + `.gitignore` | Fixed |

---

## Pengujian Keamanan

| No | Pengujian | Cara | Hasil yang Diharapkan |
| --- | --- | --- | --- |
| 1 | Login berhasil | Login `admin` dengan password benar | Masuk ke dashboard |
| 2 | Password salah | Login `admin` dengan password salah | Login ditolak, pesan error muncul |
| 3 | User mengakses halaman admin | Login `user1`, buka `/admin` | **ACCESS DENIED** (403) |
| 4 | Secret tidak di source code | `grep -rniE "admin123\|password *= *\"" app.py` dan `docker history salon:v2` | Tidak ada credential yang muncul |
| 5 | Container non-root | `docker exec salon-v2 whoami` | `appuser` (bukan `root`) |

Melihat log aktivitas:

```bash
docker logs salon-v2
```

---

## Screenshot

> Taruh file gambar di `docs/screenshots/` lalu sesuaikan nama file di bawah.

| Keterangan | Gambar |
| --- | --- |
| Source code aplikasi | ![Source code](docs/screenshots/01-source-code.png) |
| Dockerfile | ![Dockerfile](docs/screenshots/02-dockerfile.png) |
| Proses `docker build` | ![Docker build](docs/screenshots/03-docker-build.png) |
| Hasil `docker images` | ![Docker images](docs/screenshots/04-docker-images.png) |
| Hasil `docker ps` | ![Docker ps](docs/screenshots/05-docker-ps.png) |
| Aplikasi berjalan di browser | ![Aplikasi](docs/screenshots/06-app-browser.png) |
| Halaman login | ![Login](docs/screenshots/07-login.png) |
| Login berhasil | ![Login berhasil](docs/screenshots/08-login-success.png) |
| Login gagal | ![Login gagal](docs/screenshots/09-login-failed.png) |
| Authorization / RBAC | ![RBAC](docs/screenshots/10-rbac.png) |
| Akses ditolak | ![Access denied](docs/screenshots/11-access-denied.png) |
| Konfigurasi security container | ![Container security](docs/screenshots/12-container-security.png) |
| Security assessment matrix | ![Audit matrix](docs/screenshots/13-audit-matrix.png) |
| Hasil security testing | ![Security testing](docs/screenshots/14-security-testing.png) |

---

## Keterbatasan

- Belum ada proteksi CSRF
- Belum menggunakan HTTPS
- Belum ada pengecekan bentrok jadwal (dua pelanggan di jam yang sama)
- Data hilang jika container dihapus, kecuali memakai Docker volume
- Akun admin dan user masih ditetapkan statis dari environment variable

### Pengembangan selanjutnya

- Menambahkan CSRF token, HTTPS (reverse proxy), dan rate limiting pada login
- Menambahkan registrasi user dan manajemen akun
- Vulnerability scanning image secara rutin (misalnya Docker Scout)

---

## Catatan

Proyek ini dibuat untuk keperluan pembelajaran. Fokusnya pada konsep dan implementasi security dasar, bukan sistem keamanan tingkat production.
