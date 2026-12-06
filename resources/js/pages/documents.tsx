import InputError from '@/components/input-error';
import PushCard from '@/components/push-card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import AppLayout from '@/layouts/app-layout';
import { locale, t } from '@/lib/i18n';
import { cn } from '@/lib/utils';
import { Head, router, useForm } from '@inertiajs/react';
import { Pencil, Trash2 } from 'lucide-react';
import { FormEvent, useState } from 'react';

interface Document {
    id: number;
    type: string;
    name: string;
    expires_at: string | null;
    days_left: number | null;
}

function status({ days_left }: Document): [string, string] {
    if (days_left === null) return [t('Tanpa masa berlaku'), 'text-muted-foreground'];
    if (days_left < 0) return [t('Sudah berakhir'), 'text-destructive'];
    if (days_left === 0) return [t('Berakhir hari ini'), 'text-destructive'];

    return [t('Berakhir :days hari lagi', { days: days_left }), days_left <= 90 ? 'text-primary' : 'text-success'];
}

export default function Documents({ documents, types, pushKey }: { documents: Document[]; types: string[]; pushKey: string | null }) {
    const [editing, setEditing] = useState<number | null>(null);
    const form = useForm({ type: types[0], name: '', expires_at: '' });
    const { data, setData, errors, processing } = form;

    const reset = () => {
        setEditing(null);
        setData({ type: types[0], name: '', expires_at: '' });
        form.clearErrors();
    };

    const submit = (e: FormEvent) => {
        e.preventDefault();
        const options = { preserveScroll: true, onSuccess: reset };

        if (editing) form.put(route('documents.update', editing), options);
        else form.post(route('documents.store'), options);
    };

    const edit = (document: Document) => {
        setEditing(document.id);
        setData({ type: document.type, name: document.name, expires_at: document.expires_at ?? '' });
        window.document.getElementById('name')?.focus();
    };

    const remove = (document: Document) => {
        if (confirm(t('Hapus :name?', { name: document.name }))) {
            router.delete(route('documents.destroy', document.id), { preserveScroll: true, onSuccess: reset });
        }
    };

    return (
        <AppLayout title={t('Notifikasi Pengingat')}>
            <Head title={t('Notifikasi Pengingat')} />

            <div className="mx-auto flex w-full max-w-2xl flex-col gap-6 p-4 md:p-8">
                <header className="space-y-2">
                    <h1 className="text-2xl font-semibold md:text-3xl">{t('Notifikasi Pengingat')}</h1>
                    <p className="text-muted-foreground text-sm">{t('Catat masa berlaku izinmu. Nomor dokumen dan file tidak perlu.')}</p>
                </header>

                <PushCard publicKey={pushKey} />

                {documents.length === 0 ? (
                    <p className="text-muted-foreground text-sm">{t('Belum ada dokumen yang ditambahkan.')}</p>
                ) : (
                    <ul className="bg-card divide-y rounded-2xl border">
                        {documents.map((document) => {
                            const [label, color] = status(document);

                            return (
                                <li key={document.id} className="flex items-center gap-2 p-4">
                                    <div className="min-w-0 flex-1">
                                        <p className="font-medium break-words">{document.name}</p>
                                        <p className="text-muted-foreground text-sm">
                                            {[
                                                t(document.type),
                                                document.expires_at &&
                                                    new Date(`${document.expires_at}T00:00`).toLocaleDateString(locale(), { dateStyle: 'long' }),
                                            ]
                                                .filter(Boolean)
                                                .join(' · ')}
                                        </p>
                                        <p className={cn('text-sm font-medium', color)}>{label}</p>
                                    </div>
                                    <Button variant="ghost" size="icon" aria-label={`${t('Ubah')} ${document.name}`} onClick={() => edit(document)}>
                                        <Pencil strokeWidth={1.5} />
                                    </Button>
                                    <Button
                                        variant="ghost"
                                        size="icon"
                                        aria-label={`${t('Hapus')} ${document.name}`}
                                        onClick={() => remove(document)}
                                    >
                                        <Trash2 strokeWidth={1.5} />
                                    </Button>
                                </li>
                            );
                        })}
                    </ul>
                )}

                <form onSubmit={submit} className="bg-card space-y-4 rounded-2xl border p-4">
                    <h2 className="font-semibold">{editing ? t('Ubah dokumen') : t('Tambah dokumen')}</h2>
                    <div className="grid gap-2">
                        <Label htmlFor="type">{t('Jenis dokumen')}</Label>
                        <select
                            id="type"
                            value={data.type}
                            onChange={(e) => setData('type', e.target.value)}
                            className="bg-card border-input focus-visible:ring-ring h-12 rounded-md border px-3 focus-visible:ring-2 focus-visible:outline-hidden"
                        >
                            {types.map((type) => (
                                <option key={type} value={type}>
                                    {t(type)}
                                </option>
                            ))}
                        </select>
                        <InputError message={errors.type} />
                    </div>
                    <div className="grid gap-2">
                        <Label htmlFor="name">{t('Nama dokumen')}</Label>
                        <Input id="name" required maxLength={100} value={data.name} onChange={(e) => setData('name', e.target.value)} />
                        <InputError message={errors.name} />
                    </div>
                    <div className="grid gap-2">
                        <Label htmlFor="expires_at">{t('Tanggal berakhir')}</Label>
                        <p id="expires-help" className="text-muted-foreground text-xs">
                            {t('Isi sesuai yang tertulis di dokumen. Kosongkan jika tidak ada masa berlaku.')}
                        </p>
                        <Input
                            id="expires_at"
                            type="date"
                            aria-describedby="expires-help"
                            value={data.expires_at}
                            onChange={(e) => setData('expires_at', e.target.value)}
                        />
                        <InputError message={errors.expires_at} />
                    </div>
                    <div className="flex gap-2">
                        <Button disabled={processing}>{t('Simpan')}</Button>
                        {editing && (
                            <Button type="button" variant="ghost" onClick={reset}>
                                {t('Batal')}
                            </Button>
                        )}
                    </div>
                </form>
            </div>
        </AppLayout>
    );
}
