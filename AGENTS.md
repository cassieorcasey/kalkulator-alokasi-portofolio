# AGENTS.md: kalkulator-alokasi-portofolio

## Proyek

Membagi modal ke RDPU, SBN, dan saham agar target profit tercapai dengan dana siaga tetap di RDPU.

- `solver.py`: model dan eliminasi Gauss dengan partial pivoting
- `cli.py`: antarmuka terminal dan format angka
- `tests/test_solver.py`, `tests/test_cli.py`

## Perintah

Python 3.10 atau lebih baru.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python cli.py
pytest
pytest -k gauss                  # eliminasi Gauss saja
```

## Aturan kode

- `solver.py` tidak boleh memakai `print`, `input`, atau NumPy. NumPy hanya untuk tes.
- Rentang target yang layak dihitung dan ditolak lebih awal; return SBN dan saham yang berselisih kurang dari 0,01 poin ditolak (sistem singular).
- Pembulatan: SBN dan saham dibulatkan ke bawah, sisanya ke RDPU, sehingga total selalu sama dengan modal.
- Antarmuka dan identifier berbahasa Indonesia; README berbahasa Inggris, dengan contoh keluaran asli.
- Ini simulasi, bukan saran investasi. Jangan menghapus pernyataan itu.
- Batasan yang diketahui (tertulis di README): modal beberapa miliar dengan target di ujung rentang bisa memicu `AssertionError`.

## Git: commit & push (wajib)

Berlaku untuk semua agent dan semua perubahan, sekecil apa pun.

1. **Sebelum commit & push, tanya dulu** ke pengguna: mau commit & push sendiri, atau agent yang melakukannya? Tunggu jawabannya.
2. Bila pengguna memilih sendiri: jangan jalankan `git commit` atau `git push`. Cukup sebutkan file yang berubah.
3. Bila agent yang melakukannya: **tanya lagi mau diisi apa pesan commit-nya**, lalu pakai pesan itu persis. Jangan mengarang pesan, dan jangan commit sebelum dijawab.
4. Persetujuan hanya berlaku untuk commit & push saat itu. Untuk perubahan berikutnya, tanya lagi.

### Identitas (bila agent yang commit & push)

Author **dan** committer harus `cassieorcasey <sheishirorakki@gmail.com>`. Atur di repo ini (tanpa `--global`):

```bash
git config user.name "cassieorcasey"
git config user.email "sheishirorakki@gmail.com"
git commit -m "<pesan dari pengguna>"
git log -1 --format='%an <%ae> | %cn <%ce>'
```

Variabel lingkungan `GIT_AUTHOR_*` dan `GIT_COMMITTER_*` mengalahkan `git config`. Bila `git log` menampilkan identitas lain, hapus variabel itu, jalankan `git commit --amend --reset-author --no-edit` pada commit yang belum di-push, lalu periksa lagi sebelum push.

### Verifikasi lewat API GitHub (wajib, setelah push)

Jalankan untuk setiap commit yang baru di-push (ganti `HEAD` dengan SHA lain bila lebih dari satu):

```bash
gh api "repos/cassieorcasey/kalkulator-alokasi-portofolio/commits/$(git rev-parse HEAD)" --jq '[.author.login, .committer.login, .commit.author.email, .commit.committer.email]'
```

Hasil yang benar:

```json
["cassieorcasey","cassieorcasey","sheishirorakki@gmail.com","sheishirorakki@gmail.com"]
```

`author.login` harus `cassieorcasey` (id akun 217584528). Tanpa `gh`, pakai `GET https://api.github.com/repos/cassieorcasey/kalkulator-alokasi-portofolio/commits/<sha>` (repo privat perlu autentikasi) atau tool `get_commit` bila tersedia.

Laporkan hasilnya ke pengguna. Bila tidak cocok, atau API tidak bisa diakses, katakan apa adanya dan jangan menyebutnya terverifikasi. Jangan rewrite history atau force push tanpa izin.
