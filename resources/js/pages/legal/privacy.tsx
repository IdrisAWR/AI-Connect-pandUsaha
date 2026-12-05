import LegalPage from './page';

export default function Privacy() {
    return (
        <LegalPage
            title="Kebijakan Privasi"
            sections={[
                ['Data yang disimpan', 'Nama, nama usaha, email, kata sandi dalam bentuk hash, jawaban konsultasi, ringkasan, dan pesanmu.'],
                [
                    'Pemrosesan oleh AI',
                    'Pesan dan rekaman suaramu dikirim ke layanan AI Pandu (dijalankan di Railway), yang memakai Groq untuk menyusun jawaban dan transkrip. Rekaman tidak disimpan oleh aplikasi ini. Jangan menuliskan atau mengucapkan NIK, NPWP, kata sandi, atau OTP.',
                ],
                [
                    'Dokumen dan notifikasi',
                    'Jenis, nama, dan tanggal berakhir dokumen yang kamu isi disimpan untuk pengingat. Jika notifikasi diaktifkan, alamat perangkat disimpan dan pesan pengingat dikirim lewat layanan notifikasi browsermu.',
                ],
                [
                    'Profil usaha',
                    'Setelah masuk, data usaha yang kamu sebutkan dalam chat dibaca oleh AI Groq dan disimpan sebagai Profil Usaha. Kamu bisa mengubah atau menghapusnya di tab Profil Usaha.',
                ],
                [
                    'Tanpa akun',
                    'Tiga pesan pertama bisa dikirim tanpa akun dan disimpan sementara di sesi browser. Jika kamu lalu daftar atau masuk, percakapan itu dipindahkan ke akunmu.',
                ],
                ['Penghapusan', 'Kamu bisa menghapus setiap percakapan, atau menghapus akun beserta seluruh percakapan lewat Pengaturan.'],
            ]}
        />
    );
}
