import ServiceNote from '@/components/service-note';
import SourceList from '@/components/source-list';
import { Button } from '@/components/ui/button';
import AppLayout from '@/layouts/app-layout';
import { t } from '@/lib/i18n';
import { type Source } from '@/types';
import { Head, Link } from '@inertiajs/react';

interface Guide {
    title: string;
    intro: string;
    steps: { title: string; body: string }[];
    sources: Source[];
}

export default function GuideShow({ guide, writtenAt }: { guide: Guide; writtenAt: string }) {
    return (
        <AppLayout title={t(guide.title)}>
            <Head title={t(guide.title)} />

            <div className="mx-auto flex w-full max-w-2xl flex-col gap-8 p-4 md:p-8">
                <header className="space-y-2">
                    <h1 className="text-2xl font-semibold md:text-3xl">{t(guide.title)}</h1>
                    <p className="text-muted-foreground">{t(guide.intro)}</p>
                </header>

                <ol className="bg-card divide-y rounded-2xl border">
                    {guide.steps.map((step, i) => (
                        <li key={step.title} className="flex gap-4 p-4">
                            <span className="bg-secondary flex size-7 shrink-0 items-center justify-center rounded-full text-sm font-semibold tabular-nums">
                                {i + 1}
                            </span>
                            <div>
                                <h2 className="font-semibold">{t(step.title)}</h2>
                                <p className="text-muted-foreground text-sm">{t(step.body)}</p>
                            </div>
                        </li>
                    ))}
                </ol>

                <section className="space-y-2">
                    <h2 className="text-lg font-semibold">{t('Sumber resmi')}</h2>
                    <SourceList sources={guide.sources} date={writtenAt} />
                </section>

                <div>
                    <Button asChild>
                        <Link href={route('dashboard')}>{t('Tanya Pandu')}</Link>
                    </Button>
                </div>
                <ServiceNote />
            </div>
        </AppLayout>
    );
}
