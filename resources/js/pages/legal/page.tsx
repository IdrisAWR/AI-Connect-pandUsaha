import Toggles from '@/components/toggles';
import { locale, t } from '@/lib/i18n';
import { Head, Link } from '@inertiajs/react';

export default function LegalPage({ title, sections }: { title: string; sections: [string, string][] }) {
    return (
        <main className="mx-auto max-w-2xl space-y-6 p-6 pt-20 md:py-16">
            <Head title={title} />
            <Toggles className="fixed top-4 right-4" />
            <Link href={route('home')} className="text-sm underline underline-offset-4">
                {t('Kembali ke PandUsaha')}
            </Link>
            <h1 className="text-3xl font-semibold">{t(title)}</h1>
            {locale() === 'jv' && <p className="text-muted-foreground text-sm">{t('Teks resmi ditulis dalam Bahasa Indonesia')}</p>}
            <p className="text-muted-foreground text-sm">{t('Draf untuk demo, belum ditinjau ahli hukum')}</p>
            {sections.map(([heading, body]) => (
                <section key={heading} className="space-y-2">
                    <h2 className="text-lg font-semibold">{heading}</h2>
                    <p>{body}</p>
                </section>
            ))}
        </main>
    );
}
