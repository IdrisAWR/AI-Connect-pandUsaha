import { t } from '@/lib/i18n';
export default function ServiceNote() {
    return (
        <p className="text-muted-foreground text-xs leading-relaxed">
            {t(
                'PandUsaha menyediakan informasi awal dan membantu menyusun langkah administratif. Informasi ini bukan keputusan resmi pemerintah atau pengganti konsultasi profesional. Periksa ketentuan terbaru melalui sumber resmi sebelum mengambil keputusan.',
            )}
        </p>
    );
}
