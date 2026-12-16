# Matrixcal — Testing Documentation (`05_testing.md`)

Dokumen ini merangkum rencana dan hasil pengujian fungsional, aturan logika, persistensi data, serta penanganan input tidak valid pada aplikasi CLI **Matrixcal** (`src/matrixcal.py`).

## 1. Lingkup & Lingkungan Uji
- **Target Aplikasi:** `src/matrixcal.py` (Python CLI)
- **File Penyimpanan:** `activities.json`
- **Referensi Kebutuhan & Use Case:** `R1`–`R8` dan `UC1`–`UC5`
- **Data Uji Utama:**
  1. `Praktikum Sistem Basis Data` | `Course` | `event` | `2026-12-16` | `10:00-12:00` | `Important: y`
  2. `Rapat UKM Esports ITS` | `Institute` | `event` | `2026-12-16` | `11:00-12:30` | `Important: n`
  3. `Evening Walk & Lulur` | `Personal` | `event` | `2026-12-16` | `18:00-19:00` | `Important: n`
  4. `Submit FP Draft` | `Assignment` | `deadline` | `2026-12-17` | `23:59-23:59` | `Important: y`
  5. `Evaluasi Program Fakultas` | `Faculty` | `event` | `2026-12-22` | `09:00-11:00` | `Important: y`
  6. `Arsip Dokumen Himpunan` | `Department` | `deadline` | `2026-12-23` | `23:59-23:59` | `Important: n`

## 2. Daftar Kasus Uji (`Test Cases`)

| Test ID | Req / UC | Skenario / Input Uji | Ekspektasi Hasil | Status | Catatan / Bukti |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TC-01` | `R8`, `UC2` | Jalankan program saat `activities.json` belum ada atau kosong `[]`, lalu ketik `list` | Aplikasi tidak error; `list` menampilkan `No activities found` | PASS | Saat activities.json belum ada / kosong [], perintah list berjalan tanpa error dan menampilkan No activities found |
| `TC-02` | `R3`–`R6`, `UC3` | Jalankan `matrix` saat daftar aktivitas kosong | Menampilkan `No activities to rank. Add an activity first` | PASS | Saat daftar aktivitas kosong, perintah matrix menampilkan No activities to rank. Add an activity first. |
| `TC-03` | `R1`, `R8`, `UC1` | Ketik `add` lalu isi data event valid (`Praktikum Sistem Basis Data`, `Course`, `event`, `2026-12-16`, `10:00`, `12:00`, `y`) | Aktivitas ditambahkan, tersimpan ke `activities.json`, dan muncul pesan konfirmasi penambahan | PASS | Aktivitas Praktikum Sistem Basis Data (2026-12-16, 10:00-12:00, Important: y) berhasil ditambahkan, muncul konfirmasi penambahan, dan tersimpan di activities.json. |
| `TC-04` | `R1`, `R8`, `UC1` | Ketik `add` untuk `deadline` (`Submit FP Draft`, `Assignment`, `deadline`, `2026-12-17`, `y`) | Waktu otomatis diset `23:59` dan tersimpan ke `activities.json` | PASS | Aktivitas Submit FP Draft bertipe deadline (2026-12-17, Important: y) otomatis diset ke 23:59 dan tersimpan di activities.json. |
| `TC-05` | `R1`, `R6`, `UC1` | Ketik `add` untuk `Rapat UKM Esports ITS` (`2026-12-16`, `11:00-12:30`, `n`) saat `Praktikum Sistem Basis Data` (`10:00-12:00`) sudah ada | Aktivitas tersimpan dan memunculkan peringatan `[CONFLICT]` di tanggal `2026-12-16` | PASS | Saat menambahkan Rapat UKM Esports ITS (2026-12-16, 11:00-12:30), muncul peringatan [CONFLICT] karena beririsan dengan Praktikum Sistem Basis Data di tanggal yang sama. |
| `TC-06` | `R3`, `UC3` | Cek urgensi aktivitas `<= 72 jam` (atau lewat) vs `> 72 jam` saat `matrix` dijalankan | Item `<= 72 jam` masuk `Urgent`; item `> 72 jam` (seperti `2026-12-22` dan `2026-12-23`) masuk `Not Urgent` | PASS | Pada output matrix (pengujian 16 Des 2026), item <= 72 jam masuk Urgent, sedangkan Evaluasi Program Fakultas (2026-12-22) dan Arsip Dokumen Himpunan (2026-12-23) masuk Not Urgent (DECIDE & DELETE). |
| `TC-07` | `R4`, `UC3` | Cek klasifikasi kuadran `DO`, `DECIDE`, `DELEGATE`, dan `DELETE` | `Imp+Urg` -> `DO`, `Imp+NotUrg` -> `DECIDE`, `NotImp+NotUrg` -> `DELETE`, dan `Personal` saat hari sibuk (`2026-12-16`) -> `DELETE` | PASS | Output matrix memetakan seluruh aktivitas sesuai aturan kuadran (DO, DECIDE, DELEGATE, DELETE), termasuk Evening Walk & Lulur (Personal) ke DELETE karena hari sibuk pada 2026-12-16. |
| `TC-08` | `R5`, `UC3` | Cek urutan item di dalam kuadran yang sama | Terurut kronologis (`date`, `start`, `end`), lalu tie-breaker kategori (`Assignment` > `Course` > `Spiritual` > `Institute` > `Faculty` > `Department` > `Personal`) | PASS | Item di dalam kuadran yang sama tampil terurut kronologis (date, start, end) serta sesuai prioritas kategori (Assignment > Course > ... > Personal). |
| `TC-09` | `R2`, `UC2` | Ketik `list` setelah beberapa data ditambahkan | Seluruh aktivitas tampil bernomor mulai dari `1` lengkap dengan kategori, judul, tanggal, waktu/deadline, dan status penting | PASS | Perintah list menampilkan seluruh aktivitas bernomor urut mulai dari 1 lengkap dengan kategori, judul, tanggal, jam/deadline, dan status penting. |
| `TC-10` | `R1`, `R6`, `R7`, `R8`, `UC4` | Ketik `edit <n>`, tekan `Enter` pada field yang dipertahankan lalu ubah jam/status penting | Data terupdate di `activities.json`, konflik jadwal dicek ulang, dan muncul pesan `Activity <n> updated` | PASS | Perintah edit 2 mempertahankan nilai lama saat ditekan Enter, memperbarui jam/status item ke-2 di activities.json, mengecek ulang konflik, dan menampilkan Activity 2 updated. |
| `TC-11` | `R7`, `R8`, `UC5` | Ketik `delete <n>`, lalu jawab `no` pada prompt konfirmasi | Detail item tampil, penghapusan dibatalkan (`Deletion cancelled.`), dan data di `activities.json` tetap utuh | PASS | Perintah delete 2 menampilkan detail item lalu membatalkan penghapusan saat diisi no (Deletion cancelled.), data di activities.json tetap utuh. |
| `TC-12` | `R7`, `R8`, `UC5` | Ketik `delete <n>`, lalu jawab `yes` pada prompt konfirmasi | Item terhapus dari list dan `activities.json` terupdate, muncul pesan `Activity <n> deleted` | PASS | Perintah delete <n> dengan konfirmasi yes menghapus item dari daftar dan activities.json, serta menampilkan Activity <n> deleted. |
| `TC-13` | `R8` | Ketik `exit` (atau tutup terminal), lalu buka ulang program dan jalankan `list` | Seluruh data terakhir tetap terbaca otomatis dari `activities.json` | PASS | Setelah keluar dengan exit dan menjalankan ulang aplikasi, perintah list tetap menampilkan seluruh data terakhir yang tersimpan di activities.json. |
| `TC-14` | `R1`, `R7`, `UC1`, `UC4`, `UC5` | Uji input tidak valid: judul kosong, kategori/tipe/tanggal/jam salah, `end <= start`, nomor edit/delete huruf atau di luar range, serta konfirmasi delete selain `yes`/`no` | Aplikasi menolak input dengan pesan validasi yang jelas dan tidak crash | PASS | Input tidak valid pada add (judul kosong, kategori/tipe/tanggal/jam salah, end <= start, important bukan y/n), edit/delete (nomor huruf atau di luar range), serta konfirmasi delete selain yes/no ditolak dengan pesan validasi yang jelas dan aplikasi tidak crash. |

## 3. Ringkasan Hasil Pengujian
- **Total Kasus Uji:** 14 (`TC-01` s.d. `TC-14`)
- **Passed:** 14
- **Failed / Perlu Perbaikan:** 0