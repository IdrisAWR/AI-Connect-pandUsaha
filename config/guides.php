<?php

// Official links live here only; model output is never used as a source link.
return [
    // Not yet reviewed by a licensing or tax professional.
    'written_at' => '5 Desember 2026',

    'perizinan' => [
        'title' => 'Perizinan Usaha',
        'intro' => 'Kebutuhan izin berbeda menurut jenis kegiatan, skala, dan lokasi usaha. Gunakan panduan ini sebagai titik awal.',
        'steps' => [
            ['title' => 'Siapkan data dasar', 'body' => 'Data pelaku usaha, nama usaha, lokasi, dan gambaran kegiatan yang dijalankan.'],
            ['title' => 'Tentukan kode KBLI', 'body' => 'KBLI adalah kode klasifikasi kegiatan usaha. Pilih yang paling sesuai dengan kegiatanmu.'],
            ['title' => 'Daftar NIB lewat OSS', 'body' => 'NIB (Nomor Induk Berusaha) diurus melalui sistem OSS milik pemerintah.'],
            ['title' => 'Periksa izin tambahan', 'body' => 'Perlu dikonfirmasi: usaha makanan, minuman, atau produk tertentu dapat memerlukan sertifikat halal, SPP-IRT, atau izin edar.'],
        ],
        'sources' => [
            ['title' => 'OSS, perizinan berusaha', 'url' => 'https://oss.go.id'],
            ['title' => 'BPJPH, sertifikasi halal', 'url' => 'https://bpjph.halal.go.id'],
        ],
    ],

    'pajak' => [
        'title' => 'Pajak',
        'intro' => 'Kewajiban pajak bergantung pada bentuk usaha, omzet, dan status administrasimu. Panduan ini tidak menghitung pajak terutang.',
        'steps' => [
            ['title' => 'Kenali status NPWP', 'body' => 'NPWP adalah nomor identitas wajib pajak. Cek apakah kamu sudah memilikinya dan statusnya aktif.'],
            ['title' => 'Catat omzet', 'body' => 'Omzet adalah total penjualan sebelum dikurangi biaya. Catat secara rutin setiap bulan.'],
            ['title' => 'Cek ketentuan yang berlaku', 'body' => 'Perlu dikonfirmasi: tarif dan fasilitas untuk UMKM dapat berubah. Periksa ketentuan terbaru di situs DJP.'],
            ['title' => 'Laporkan sesuai jadwal', 'body' => 'Pelajari jenis pelaporan yang berlaku untukmu dan batas waktunya, lalu simpan bukti lapor.'],
        ],
        'sources' => [
            ['title' => 'Direktorat Jenderal Pajak (DJP)', 'url' => 'https://www.pajak.go.id'],
        ],
    ],
];
