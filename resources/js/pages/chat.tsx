import Chat from '@/components/chat';
import ServiceNote from '@/components/service-note';
import SourceList from '@/components/source-list';
import { Button } from '@/components/ui/button';
import { Dialog, DialogClose, DialogContent, DialogDescription, DialogFooter, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import AppLayout from '@/layouts/app-layout';
import { t } from '@/lib/i18n';
import { type Consultation, type Source, type Summary } from '@/types';
import { Head, router, usePage } from '@inertiajs/react';
import { LoaderCircle, Trash2 } from 'lucide-react';
import { useState } from 'react';

interface Props {
    consultation?: Consultation;
    sources?: Source[];
    sourcesDate?: string;
}

export default function ChatPage({ consultation, sources = [], sourcesDate = '' }: Props) {
    const { errors } = usePage().props as { errors: Record<string, string> };
    const [summarizing, setSummarizing] = useState(false);
    const messages = consultation?.messages ?? [];
    const answered = messages.at(-1)?.role === 'pandu';

    const summarize = () =>
        router.post(
            route('consultations.summarize', consultation!.id),
            {},
            {
                preserveScroll: true,
                onStart: () => setSummarizing(true),
                onFinish: () => setSummarizing(false),
            },
        );

    return (
        <AppLayout title={consultation?.title ?? t('Chat baru')} actions={consultation && <DeleteChat id={consultation.id} />}>
            <Head title={consultation?.title ?? t('Tanya Pandu')} />

            <Chat
                // A different conversation must not inherit the previous draft.
                key={consultation?.id ?? 'new'}
                messages={messages}
                url={consultation ? route('consultations.message', consultation.id) : route('consultations.store')}
                error={errors.ai || errors.text}
                footer={<p>{t('Diproses oleh Groq. Jangan kirim kata sandi, OTP, atau data pribadi yang tidak diperlukan.')}</p>}
            >
                {consultation?.summary ? (
                    <>
                        <SummaryCard summary={consultation.summary} />
                        <section className="space-y-2">
                            <h2 className="font-semibold">{t('Sumber resmi')}</h2>
                            <SourceList sources={sources} date={sourcesDate} />
                        </section>
                        <ServiceNote />
                    </>
                ) : (
                    answered && (
                        <Button variant="outline" size="sm" className="self-start" disabled={summarizing} onClick={summarize}>
                            {summarizing && <LoaderCircle className="animate-spin" />}
                            {summarizing ? t('Menyusun ringkasan...') : t('Buat ringkasan')}
                        </Button>
                    )
                )}
            </Chat>
        </AppLayout>
    );
}

function DeleteChat({ id }: { id: number }) {
    return (
        <Dialog>
            <DialogTrigger asChild>
                <Button variant="ghost" size="icon" aria-label={t('Hapus percakapan')}>
                    <Trash2 strokeWidth={1.5} />
                </Button>
            </DialogTrigger>
            <DialogContent>
                <DialogTitle>{t('Hapus percakapan ini?')}</DialogTitle>
                <DialogDescription>{t('Pesan dan ringkasan akan dihapus permanen.')}</DialogDescription>
                <DialogFooter className="gap-2">
                    <DialogClose asChild>
                        <Button variant="outline">{t('Batal')}</Button>
                    </DialogClose>
                    <Button variant="destructive" onClick={() => router.delete(route('consultations.destroy', id))}>
                        {t('Hapus')}
                    </Button>
                </DialogFooter>
            </DialogContent>
        </Dialog>
    );
}

function SummaryCard({ summary }: { summary: Summary }) {
    const lists = [
        ['Kemungkinan kebutuhan (perlu dikonfirmasi)', summary.needs],
        ['Langkah berikutnya', summary.steps],
        ['Dokumen yang perlu disiapkan', summary.documents],
    ] as const;

    return (
        <article className="bg-card border-primary/40 space-y-4 rounded-2xl border p-6">
            <h2 className="font-serif text-xl font-semibold">{t('Ringkasan kendala')}</h2>
            <p className="text-sm">{summary.understanding}</p>
            {lists.map(
                ([title, items]) =>
                    items.length > 0 && (
                        <section key={title} className="space-y-2">
                            <h3 className="font-semibold">{t(title)}</h3>
                            <ul className="list-disc space-y-1 pl-5 text-sm">
                                {items.map((item, i) => (
                                    <li key={i}>{item}</li>
                                ))}
                            </ul>
                        </section>
                    ),
            )}
            <p className="text-muted-foreground text-xs">{t('Disusun dengan AI. Persyaratan dapat berbeda sesuai kegiatan dan kondisi usaha.')}</p>
        </article>
    );
}
