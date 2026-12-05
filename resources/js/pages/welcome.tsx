import Logo from '@/components/logo';
import NetBackground from '@/components/net-background';
import RevealHeading from '@/components/reveal-heading';
import Toggles from '@/components/toggles';
import { Button } from '@/components/ui/button';
import { useSmoothScroll } from '@/hooks/use-smooth-scroll';
import { t } from '@/lib/i18n';
import { Head, Link } from '@inertiajs/react';

const sections = [
    {
        title: 'Ceritakan kendalamu dengan bahasa sehari-hari',
        body: 'Tidak perlu hafal istilah hukum atau pajak. Jangan kirim NIK, NPWP, kata sandi, atau OTP.',
    },
    {
        title: 'Dapatkan ringkasan dan langkah berikutnya',
        body: 'Setelah masuk, percakapanmu bisa diringkas menjadi kemungkinan kebutuhan, langkah, dan dokumen yang disiapkan.',
    },
    {
        title: 'Periksa lagi lewat sumber resmi',
        body: 'PandUsaha memberi informasi awal, bukan keputusan resmi pemerintah atau pengganti konsultasi profesional.',
    },
];

export default function Welcome() {
    useSmoothScroll();

    const start = (
        <Button asChild size="lg">
            <Link href="/chat">{t('Mulai tanya Pandu')}</Link>
        </Button>
    );

    return (
        <div className="text-center">
            <Head title={t('Pendamping usaha')} />
            <Toggles className="fixed top-4 right-4 z-20" />

            <header className="relative flex min-h-svh flex-col items-center justify-center px-6 py-8">
                <NetBackground />
                {/* Pointer events pass through the empty space so the net still follows the cursor. */}
                <div className="pointer-events-none relative flex w-full flex-col items-center gap-6 [&_a]:pointer-events-auto">
                    <Logo className="h-48 w-full md:h-56" />
                    <p className="text-primary text-lg font-semibold">PandUsaha</p>
                    <RevealHeading
                        as="h1"
                        text={t('Urusan usaha lebih jelas, langkah jadi terarah')}
                        className="max-w-xl font-serif text-3xl leading-tight font-semibold text-balance md:text-5xl"
                    />
                    <p className="text-muted-foreground max-w-md">
                        {t('Ceritakan kendala perizinan atau pajak usahamu, Pandu bantu susun langkah awalnya')}
                    </p>
                    <div className="flex w-full max-w-xs flex-col gap-3">
                        {start}
                        <Button asChild size="lg" variant="outline">
                            <Link href={route('login')}>{t('Masuk')}</Link>
                        </Button>
                    </div>
                    <p className="text-muted-foreground text-sm">{t('3 pesan gratis tanpa akun')}</p>
                </div>
            </header>

            <main className="mx-auto max-w-2xl px-6">
                {sections.map((section) => (
                    <section key={section.title} className="flex min-h-[70svh] flex-col items-center justify-center gap-6 border-t">
                        <RevealHeading text={t(section.title)} className="font-serif text-3xl leading-tight font-semibold text-balance md:text-4xl" />
                        <p className="text-muted-foreground max-w-md">{t(section.body)}</p>
                    </section>
                ))}
                <div className="border-t py-16">{start}</div>
            </main>

            <footer className="text-muted-foreground flex justify-center gap-6 border-t py-8 text-sm">
                <Link href={route('privacy')}>{t('Kebijakan Privasi')}</Link>
                <Link href={route('terms')}>{t('Ketentuan Layanan')}</Link>
            </footer>
        </div>
    );
}
