import LegalPage from './page';

export default function Terms() {
    return (
        <LegalPage
            title="Ketentuan Layanan"
            sections={[
                [
                    'Sifat layanan',
                    'PandUsaha memberi informasi awal dan panduan administratif. PandUsaha bukan lembaga pemerintah, penerbit izin, atau otoritas pajak.',
                ],
                [
                    'Batas informasi',
                    'Jawaban disusun dengan bantuan AI dan bisa keliru. Periksa ketentuan terbaru di sumber resmi sebelum mengambil keputusan.',
                ],
                ['Tanggung jawab pengguna', 'Jaga kerahasiaan akunmu dan jangan mengirim data pribadi yang tidak diperlukan.'],
            ]}
        />
    );
}
