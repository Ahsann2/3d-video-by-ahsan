# Hybrid 3D, 2D, dan anotasi yang ditulis

Baca referensi ini saat sebuah shot membutuhkan manusia/objek 2D, panah, ukuran, angka teknis, atau label pendek. Dasar produksi tetap Blender → frame 3D → overlay SVG transparan bila diperlukan → FFmpeg. Remotion dan HyperFrames merupakan pilihan integrasi, bukan persyaratan.

## Isi

- [Komposisi dan keputusan visual](#komposisi-dan-keputusan-visual)
- [Aturan animasi tulisan](#aturan-animasi-tulisan)
- [Satu timeline frame untuk seluruh produksi](#satu-timeline-frame-untuk-seluruh-produksi)
- [Menggunakan generator](#menggunakan-generator)
- [Anchor Blender, depth, dan occlusion](#anchor-blender-depth-dan-occlusion)
- [Komposit dan master](#komposit-dan-master)
- [Remotion dan HyperFrames opsional](#remotion-dan-hyperframes-opsional)
- [Verifikasi sebelum merender seluruh film](#verifikasi-sebelum-merender-seluruh-film)

## Komposisi dan keputusan visual

**Master bersih adalah default.** Biarkan objek 3D, gerak, material, pencahayaan, dan kamera menjelaskan adegan. Jangan menambahkan judul generik, penghitung halaman, footer, panel dekoratif, dial/HUD, atau subtitle secara otomatis. Subtitle yang sudah terbakar pada video referensi bukan bagian gaya yang harus ditiru. Bila subtitle memang diminta, susun sebagai keluaran terpisah yang dapat dimatikan.

Tambahkan anotasi hanya ketika informasi tersebut membantu memahami aksi: arah aliran, titik kontak, ukuran, putaran, atau hubungan sebab-akibat. Angka harus berasal dari data, geometri, atau asumsi yang dinyatakan pada naskah; jangan mengarang telemetri untuk membuat layar terlihat teknis. Satu label relevan atau satu panah biasanya cukup untuk satu fokus. Pertahankan hierarki: mekanisme 3D paling dominan, kemudian aksi pendukung, lalu anotasi.

2D boleh berupa manusia untuk skala, gestur penggunaan, benda kecil, atau penjelas singkat di sekitar objek. Animasikan tindakan yang berhubungan dengan adegan. Pertahankan 3D sebagai sumber bentuk, kedalaman, mekanisme, dan mayoritas durasi. Jangan mengubah film menjadi rangkaian slide, ilustrasi datar dengan zoom, atau panel teks yang menyembunyikan objek 3D.

### Integrasi 2D yang masuk akal

| Jenis elemen | Penempatan dan gerak | Pemeriksaan |
| --- | --- | --- |
| Angka/panah untuk penjelasan | Ruang layar, mengikuti proyeksi titik 3D bila perlu | Tetap terbaca; ujung panah melekat pada bagian yang benar selama kamera bergerak |
| Orang 2D sebagai pembanding skala | Plane atau Grease Pencil di dunia 3D; boleh sedikit menghadap kamera jika gaya membutuhkannya | Ukuran konsisten, kaki tidak meluncur, occlusion masuk akal, bayangan kontak mengikat ke lantai |
| Benda kecil 2D yang berinteraksi | Anchor ke titik/permukaan 3D; gunakan pose atau layer kedalaman yang sesuai | Perspektif, titik sentuh, kecepatan, arah cahaya, dan blur sesuai shot |
| Insert penjelas 2D | Singkat, dekat konteks, lalu kembali ke aksi 3D | Tidak menjadi pengganti model atau gerak mekanisme utama |

Samakan palet dan kontras dengan render 3D. Ketebalan garis sebaiknya stabil saat kamera bergerak bila elemen berfungsi sebagai penjelasan di layar. Untuk elemen yang benar-benar berada di dunia, biarkan ukuran, perspektif, depth of field, dan occlusion mengikuti kamera. Gunakan material/Grease Pencil di Blender bila elemen harus menyusup di belakang bagian mesin atau menerima cahaya. Overlay SVG sendiri tidak mempunyai depth buffer, pencahayaan, atau bayangan otomatis.

Jaga detail utama, sambungan, dan titik kontak tetap terlihat. Mulai dengan margin layar sekitar 5% lalu sesuaikan dengan komposisi; angka ini pedoman desain, bukan standar platform. Periksa tiap perubahan kamera dan framing akhir. Jangan menempelkan label ke tepi layar atau menumpuk anotasi demi memenuhi kuota. Tahan posisi label setelah menulis bila aman; bila harus mengikuti objek, gunakan gerak yang terukur dan tidak bergetar.

## Aturan animasi tulisan

Angka, satuan, lingkaran, garis penunjuk, dan panah harus tergambar sepanjang jalur pena. Setiap glyph/stroke menyusul stroke sebelumnya. Batang panah ditulis lebih dulu, baru mata panah. Jangan menampilkan glyph lengkap lalu memudarkannya, memperbesarnya, atau menutupnya dengan kotak yang digeser. Pergantian opacity saja bukan animasi menulis.

`scripts/stroke_annotations.py` mengeluarkan hanya geometri jalur yang sudah tergambar pada frame tersebut. Jalur yang belum ditulis tidak disisipkan sebagai `<text>`, glyph tersembunyi, atau path lengkap di balik mask. Penulisan menggunakan panjang lintasan, sehingga tidak ada pengacakan bentuk per frame. Ini memberikan hasil yang sama saat frame dirender berurutan, diulang, atau diakses acak.

Mulai dengan 12–30 frame untuk satu tanda sederhana dan 30–75 frame untuk angka pendek beserta satuannya pada 30 fps, lalu sesuaikan dengan panjang tulisan dan ritme narasi. Ini titik awal penyutradaraan, bukan durasi wajib. Label panjang memerlukan waktu lebih banyak atau harus dipendekkan. `draw_frames` minimal dua interval, tetapi jangan menggunakan nilai minimum untuk memaksakan tulisan panjang. Efek pudar keluar boleh dipakai setelah tulisan selesai; kemunculan tetap melalui gerak pena.

Satuan menjadi bagian tulisan yang sama: `1200 rpm`, `25 mm`, `5 N·m`, `80 °C`, `9.8 m/s²`. Pertahankan kapitalisasi yang benar pada data; generator mempertahankan `MPa`, `mPa`, `MW`, dan `mW` sebagai teks yang berbeda. Tulis nilai dan satuan yang benar-benar dibutuhkan shot, bukan semua spesifikasi sekaligus. Contoh angka di referensi ini hanya untuk menunjukkan API.

## Satu timeline frame untuk seluruh produksi

Gunakan indeks frame absolut mulai dari nol. `frames` adalah jumlah frame, sehingga frame terakhir adalah `frames - 1`. Semua waktu anotasi dan track merupakan integer pada timeline yang sama dengan render Blender, audio, dan compositor.

- Batas keseluruhan adalah `frames / fps <= 180` detik. Pada 30 fps maksimal 5.400 frame; pada 24 fps maksimal 4.320; pada 60 fps maksimal 10.800.
- FPS helper dapat berupa angka positif atau string rasional seperti `"30000/1001"`. Generator menerima sampai 240 fps dan menghitung batas durasi menggunakan pecahan tepat. Untuk `30000/1001`, 5.394 frame masih di bawah 180 detik; 5.395 melewati batas. Assembler bawaan menerima FPS integer `1–120` dengan default `30`; FPS rasional atau FPS helper di luar rentang tersebut memerlukan compositor alternatif yang mendukungnya, tanpa pembulatan diam-diam.
- `start` adalah frame pertama proses menulis, dengan panjang stroke nol. Frame `start + 1` menampilkan goresan pertama. Tulisan lengkap pada `start + draw_frames` dan hilang pada `end` yang eksklusif.
- `end` harus lebih besar daripada `start + draw_frames`, agar setidaknya satu frame lengkap ada. `fade_out_frames` hanya berlaku setelah selesainya tulisan dan dapat bernilai nol.
- Jika scene Blender mulai pada frame lain, petakan sekali: `absolute_frame = blender_frame - scene.frame_start`. Jangan membiarkan komponen 2D menciptakan clock atau offset baru secara tersembunyi.

## Menggunakan generator

Python 3.10+ cukup untuk SVG. PNG melalui flag generator memerlukan CairoSVG pada interpreter yang dipakai. Jika CairoSVG tidak tersedia, hasil SVG tetap dapat dirasterisasi dengan Inkscape yang sudah tersedia di lingkungan, atau dibaca sebagai aset SVG oleh compositor yang mendukungnya. Tidak ada layanan render berbayar yang diperlukan oleh helper ini.

### Spesifikasi minimal

Simpan JSON berikut sebagai `annotations.json` di proyek video. `mode` sengaja `clean`; aktifkan `annotated` hanya untuk shot/master yang memerlukan anotasi.

```json
{
  "width": 1280,
  "height": 720,
  "fps": 30,
  "frames": 180,
  "mode": "clean",
  "tracks": {
    "shaft": [
      {"frame": 0, "x": 620, "y": 390, "visible": true},
      {"frame": 179, "x": 690, "y": 405, "visible": true}
    ]
  },
  "annotations": [
    {
      "id": "shaft-speed",
      "kind": "label",
      "text": "1200 rpm",
      "size": 38,
      "anchor": "shaft",
      "at": [45, -100],
      "start": 20,
      "draw_frames": 55,
      "end": 160,
      "fade_out_frames": 8,
      "color": "#efc56a",
      "stroke_width": 3
    },
    {
      "id": "shaft-pointer",
      "kind": "arrow",
      "anchor": "shaft",
      "at": [0, 0],
      "points": [[70, -50], [40, -24], [0, 0]],
      "head_length": 12,
      "start": 78,
      "draw_frames": 24,
      "end": 160,
      "color": "#efc56a"
    }
  ]
}
```

Root memerlukan `width`, `height`, `fps`, dan `frames`. `annotations` dan `tracks` boleh kosong. `mode` yang tidak diberikan berarti `clean`. Ukuran dibatasi 1–16.384 piksel per sisi. Key yang tidak dikenal ditolak agar typo tidak diam-diam diabaikan. Spec tetap divalidasi dalam mode bersih.

### API Python

Tambahkan direktori `scripts` skill yang sudah ditemukan ke `sys.path`, lalu impor modul. Compile sekali untuk satu urutan frame:

```python
import json
from pathlib import Path
from stroke_annotations import AnnotationScene

spec = json.loads(Path("annotations.json").read_text())
scene = AnnotationScene.from_dict(spec)

# Default mengikuti spec. Tanpa mode, spec baru memakai clean.
Path("clean.svg").write_text(scene.render_svg(60))

# Track tersimpan di JSON.
Path("frame_000060.svg").write_text(
    scene.render_svg(60, mode="annotated")
)

# Anchor frame ini menggantikan track dengan nama yang sama.
svg = scene.render_svg(
    60,
    mode="annotated",
    anchors={"shaft": {"x": 660.2, "y": 397.5, "visible": True}},
)
```

API ringkas `render_svg(spec, frame, mode=..., anchors=...)` juga tersedia. `anchors={"shaft": (x, y)}` merupakan bentuk ringkas dengan `visible=True`. Anchor yang disebut anotasi tetapi tidak memiliki track atau nilai frame ini menimbulkan error saat anotasi aktif. Mode bersih tidak memerlukan evaluasi anchor karena tidak menggambar overlay.

### CLI

Jalankan dari proyek dengan path `scripts/stroke_annotations.py` yang benar untuk pemasangan skill tersebut:

```bash
python /path/to/3d-video/scripts/stroke_annotations.py --spec annotations.json --validate
python /path/to/3d-video/scripts/stroke_annotations.py --spec annotations.json --frame 60 --output annotation.svg --mode annotated
python /path/to/3d-video/scripts/stroke_annotations.py --spec annotations.json --frame 60 --output clean.svg --mode clean
python /path/to/3d-video/scripts/stroke_annotations.py --spec annotations.json --sequence overlays --format png --mode annotated
```

`--sequence` menulis `frame_000000.png`, `frame_000001.png`, dan seterusnya. `--start N --stop M` membatasi render ke interval `[N, M)` sambil mempertahankan nomor frame absolut. `--format svg` tidak membutuhkan paket Python tambahan. Untuk satu SVG dengan Inkscape:

```bash
inkscape annotation.svg --export-type=png --export-filename=annotation.png
```

### Field anotasi

| Field umum | Arti / default |
| --- | --- |
| `kind` | `label`, `arrow`, `circle`, atau `strokes`; wajib |
| `id` | Identifier unik; default `annotation-N`; huruf/underscore lalu huruf, angka, titik, underscore, atau tanda minus |
| `at` | `[x, y]` dalam piksel; default `[0, 0]`; merupakan offset jika `anchor` dipakai |
| `anchor` | Nama track atau anchor frame ini; opsional |
| `start`, `draw_frames`, `end` | Default `0`, `30`, dan jumlah frame; harus memenuhi batas waktu di atas |
| `fade_out_frames` | Default `0`; harus menyisakan setidaknya satu frame lengkap sebelum fade |
| `color` | `#RGB` atau `#RRGGBB`; default `#f5f4ef` |
| `stroke_width` | Lebar garis piksel, default `3`, rentang `0.1–256` |
| `opacity` | `0–1`, default `1`; tidak mengubah urutan menulis |

| Kind | Field khusus | Koordinat lokal |
| --- | --- | --- |
| `label` | `text`; `size` default `36`; `tracking` default `0.10` em | `at` berada di kiri atas grid huruf kapital; descender seperti `p` dapat melewati tinggi `size` |
| `arrow` | `points` berisi minimal dua `[x,y]`; `head_length` opsional | Batang mengikuti titik berurutan, mata panah di titik terakhir; semua ditambah `at` dan anchor |
| `circle` | `radius` positif | `at` adalah pusat; mulai menggambar dari bagian atas dan berputar searah jarum jam |
| `strokes` | `paths`, daftar jalur; tiap jalur adalah daftar minimal dua titik berbeda | Jalur pertama diselesaikan sebelum jalur berikutnya; pakai untuk simbol khusus yang digambar sendiri |

Ukuran label `size` dibatasi `1–2048`, `tracking` `0–2` em. `text` satu baris, maksimal 100 karakter; batas ini batas input, bukan rekomendasi panjang label. Lingkaran memakai 96 segmen tetap; kurva glyph disampling 16 segmen per kurva. Hasilnya cocok untuk callout biasa; untuk close-up ekstrem, buat stroke dengan resolusi yang sesuai melalui `strokes`.

Alphabet berisi angka `0–9`, Latin `A–Z` dan `a–z`, spasi, serta:

```text
. , : · - − + = / % × ± ° ² ³ µ μ Ω θ ω τ ( ) [ ]
```

Satuan seperti `mm`, `cm`, `m`, `km`, `µm`, `kg`, `g`, `s`, `ms`, `min`, `Hz`, `kHz`, `MHz`, `N`, `kN`, `Pa`, `kPa`, `MPa`, `GPa`, `W`, `kW`, `V`, `mV`, `A`, `mA`, `Ω`, `°C`, `°F`, `K`, `rpm`, dan `rad/s` dapat ditulis dari alphabet tersebut. `supported_glyphs()` mengembalikan daftar tepat pada versi terpasang. Emoji, aksen, baris baru, aksara lain, dan markup matematika ditolak. Helper ini tidak melakukan shaping font, ligature, superscript bebas, layout otomatis, deteksi tabrakan, atau verifikasi kebenaran satuan. Buat simbol yang diperlukan sebagai jalur `strokes`; jangan menambahkan fallback teks yang muncul seketika.

## Anchor Blender, depth, dan occlusion

Untuk point tracking, proyeksikan anchor 3D setelah scene dievaluasi pada frame yang sama. `bpy_extras.object_utils.world_to_camera_view(scene, camera, world_point)` memberi koordinat kamera ternormalisasi dengan asal kiri bawah; koordinat SVG berawal dari kiri atas. Konversi menjadi `x = ndc.x * width` dan `y = (1 - ndc.y) * height`. Nilai `z < 0` berarti titik berada di belakang kamera. [Dokumentasi API Blender](https://docs.blender.org/api/2.92/bpy_extras.object_utils.html) menjelaskan konvensi ini; [indeks API terkini](https://docs.blender.org/api/current/genindex-W.html) masih mencantumkan fungsi tersebut. Periksa API pada versi Blender yang dipakai sebelum mengubah kode terkait evaluasi scene.

Contoh untuk anchor Empty yang sudah diparent ke bagian bergerak:

```python
import bpy
from bpy_extras.object_utils import world_to_camera_view

scene = bpy.context.scene
samples = []
for absolute_frame in range(total_frames):
    scene.frame_set(scene.frame_start + absolute_frame)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera.evaluated_get(depsgraph)
    marker = bpy.data.objects["AnnotationAnchor"].evaluated_get(depsgraph)
    ndc = world_to_camera_view(scene, camera, marker.matrix_world.translation)
    in_view = ndc.z > 0 and 0 <= ndc.x <= 1 and 0 <= ndc.y <= 1
    samples.append({
        "frame": absolute_frame,
        "x": float(ndc.x * width),
        "y": float((1 - ndc.y) * height),
        "visible": bool(in_view),
    })
```

`total_frames`, `width`, dan `height` harus diambil dari timeline/output final yang sama; contoh mengasumsikan render full-frame tanpa crop. Perhitungkan resolution percentage, crop, pixel aspect, dan pemetaan ulang pascaproduksi bila digunakan. Parent biasa cukup untuk gerak rigid; untuk permukaan yang deformasi, tempatkan anchor dengan constraint/bone/attachment yang benar pada hasil evaluasi.

Proyeksi ini **tidak menguji occlusion**. Titik di dalam frame masih dapat tertutup casing. Untuk callout yang harus menghilang di balik benda, hitung visibility dari ray cast atau depth/object mask yang sesuai, kemudian kirim `visible=False`. Untuk occlusion sebagian pada garis/orang 2D, kompositkan mask kedalaman, atau render elemen itu di Blender. Mematikan seluruh anchor tidak memberi occlusion per piksel.

Track dapat memuat satu sample per frame atau keyframe yang lebih jarang. Posisi di antara keyframe diinterpolasi linear; di luar rentang sample, posisi ujung ditahan. `visible` merupakan nilai diskret dari sample terakhir dan berubah pada frame sample berikutnya. Jangan menginterpolasi melewati cut kamera: pecah anotasi/track pada cut atau ekspor setiap frame. Recompute dari pose kamera final setelah revisi. Helper hanya memindahkan origin; rotasi, perspektif, skala dunia, dan pelipatan permukaan perlu dilakukan di Blender atau melalui geometry per frame yang dibuat pemanggil.

## Komposit dan master

Pertahankan render 3D yang bersih sebagai sumber. Gunakan overlay terpisah agar master annotated dapat diperbarui tanpa mengubah model dan material. Jika anotasi tidak membantu, cukup keluarkan master bersih; jangan membuat variasi tambahan untuk memenuhi daftar berkas.

### Assembler bawaan

`scripts/video_pipeline.py` membaca frame beauty/layer dari `1` sampai `N`, sedangkan helper anotasi menulis `0` sampai `N - 1`. Ekspor anotasi ke `frames/annotations/`, lalu isi bagian `annotations` pada `job.json` seperti berikut:

```json
{
  "annotations": {
    "pattern": "frames/annotations/frame_{frame:06d}.png",
    "frame_offset": -1
  }
}
```

`frame_offset: -1` adalah default: frame Blender `n` memakai overlay `n - 1`, sehingga beauty `frame_000001.png` berpasangan dengan anotasi `frame_000000.png`. Gunakan `frame_offset: 0` hanya bila urutan overlay sengaja sudah diganti namanya menjadi `1..N`. Pertahankan jumlah frame, dimensi, dan FPS identik. Assembler ini mendukung FPS integer `1–120` dengan default `30`; untuk FPS rasional atau FPS helper lainnya, gunakan compositor alternatif yang sesuai dan pertahankan FPS tepat.

### FFmpeg manual

Contoh berikut mengasumsikan kedua urutan PNG lengkap, mulai `frame_000000.png`, berukuran sama, 180 frame pada 30 fps. Frame overlay yang tidak memiliki anotasi tetap berupa PNG transparan. Contoh membuat intermediate video tanpa audio; gabungkan SFX dari pipeline utama pada tahap mux yang sama timeline-nya. Voiceover dan musik hanya ditambahkan bila diminta.

```bash
ffmpeg -framerate 30 -start_number 0 -i three_d/frame_%06d.png -framerate 30 -start_number 0 -i overlays/frame_%06d.png -filter_complex "[0:v][1:v]overlay=0:0:format=auto:shortest=1,format=yuv420p[v]" -map "[v]" -frames:v 180 -r 30 -c:v libx264 -crf 18 -an annotated.mp4
```

Gunakan FPS/jumlah frame proyek sebenarnya. [Filter overlay resmi FFmpeg](https://ffmpeg.org/ffmpeg-filters.html#overlay) menjelaskan urutan main input dan overlay input beserta sinkronisasinya. Jangan mengandalkan frame terakhir yang membeku untuk menutupi urutan overlay yang kurang lengkap. Simpan alpha selama tahap perantara; MP4 H.264 final merupakan hasil komposit yang sudah opaque.

## Remotion dan HyperFrames opsional

### Remotion

Gunakan bila proyek sudah mempunyai komposisi React, pengaturan timing yang sesuai, atau aset 2D yang lebih mudah dibuat di sana. `useCurrentFrame()` menggunakan indeks nol; pada komponen yang mendapat offset waktu, nilainya dapat relatif terhadap komponen tersebut. Ambil frame pada root dan teruskan sebagai prop jika compositor anak harus memakai timeline absolut. [Dokumentasi hook](https://www.remotion.dev/docs/use-current-frame).

Urutan PNG/SVG hasil helper dapat diletakkan di `public/overlays/` dan render 3D di `public/three_d/`. `Img` dan `staticFile()` adalah API resmi untuk aset yang harus tersedia ketika frame dirender. [Dokumentasi aset dan image sequence](https://www.remotion.dev/docs/assets).

```tsx
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';

export const HybridShot = () => {
  const frame = useCurrentFrame(); // Gunakan di root komposisi.
  const file = `frame_${String(frame).padStart(6, '0')}.png`;
  const style = {position: 'absolute' as const, width: '100%', height: '100%'};
  return (
    <AbsoluteFill>
      <Img src={staticFile(`three_d/${file}`)} style={style} />
      <Img src={staticFile(`overlays/${file}`)} style={style} />
    </AbsoluteFill>
  );
};
```

Konfigurasikan `fps`, dimensi, dan `durationInFrames` composition dari timeline yang sama. Untuk master clean, tidak perlu me-render komponen overlay. Contoh ini memilih aset per frame, bukan menggerakkan tulisan memakai wall clock. Remotion tidak harus dipasang untuk memakai helper SVG atau pipeline Blender/FFmpeg.

### HyperFrames

Nama produk pada dokumentasi resmi adalah **HyperFrames**. Ia memakai komposisi HTML/CSS/JavaScript dengan rendering frame yang dapat di-seek. [Pengantar resmi](https://hyperframes.heygen.com/introduction).

Penjelasan teknis resmi HeyGen mendeskripsikan runtime `window.__hf.seek(timeSeconds)` dan adapter dengan `getDurationFrames()` serta `seekFrame(frame)`; adapter bisa memiliki `init`. Gunakan integer frame proyek sebagai otoritas, lalu konversi ke detik hanya pada batas API yang memerlukannya. [Artikel teknis resmi tentang runtime](https://www.heygen.com/research/html-to-video).

Integrasi harus mengikuti cara pendaftaran adapter pada versi yang benar-benar terpasang. Jangan mengarang nama paket, command CLI, fungsi registrasi, atau mengubah global runtime dari contoh singkat. Bila belum ada proyek HyperFrames, jalur yang dapat dipakai langsung adalah mengekspor layer 2D menjadi frame transparan dan mengompositkannya bersama render Blender. Jangan memakai `requestAnimationFrame`, timer browser, atau animasi CSS yang berjalan sendiri sebagai sumber waktu untuk hasil final. Nilai, pose, visibility, dan reveal harus dapat direkonstruksi hanya dari nomor frame.

Dokumentasi eksternal di atas diperiksa pada 29 November 2026. Tidak ada paket Remotion/HyperFrames yang diperlukan oleh skrip ini. Jika memilih paket, aset, atau layanan tambahan, periksa terms untuk penggunaan proyek tersebut; ketersediaan kode sumber tidak berarti semua komponen atau layanan mempunyai ketentuan gratis yang sama.

## Verifikasi sebelum merender seluruh film

Periksa paling sedikit frame sebelum penulisan, goresan awal, tengah, lengkap, akhir interval, dan mode clean. Parse SVG untuk memastikan tidak ada `<text>` atau background opaque. Rasterisasi untuk memeriksa alpha dan tebal garis. Pada frame awal, belum boleh ada angka utuh yang hanya ditutupi mask; pada frame tengah, jalur benar-benar belum lengkap. Scrub maju/mundur dan render ulang frame yang sama untuk memastikan geometri stabil.

Periksa anchor saat kamera bergerak, cut, dan ketika objek tertutup. Pada hasil komposit, pastikan jarak antara pointer dan bagian tetap benar, label tidak menutup mekanisme, 2D memiliki kontak/bayangan yang sesuai, tidak ada perubahan ukuran yang mengganggu, dan tulisannya selesai sebelum penonton harus membaca. Verifikasi durasi output dari frame count/FPS serta metadata hasil encode; keseluruhan film tetap maksimal 180 detik.
