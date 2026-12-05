import InputError from '@/components/input-error';
import { Button } from '@/components/ui/button';
import { Dialog, DialogClose, DialogContent, DialogDescription, DialogFooter, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import AppLayout from '@/layouts/app-layout';
import { t } from '@/lib/i18n';
import { Head, router, useForm, usePage } from '@inertiajs/react';
import { LoaderCircle, RefreshCw } from 'lucide-react';
import { FormEvent, useEffect, useState } from 'react';

const fields = [
    ['business_name', 'Nama usaha'],
    ['business_type', 'Bidang usaha'],
    ['product', 'Produk atau jasa'],
    ['shelf_life', 'Daya tahan produk'],
    ['location', 'Kabupaten atau kota'],
    ['revenue', 'Perkiraan omzet'],
    ['documents', 'Izin atau dokumen yang dimiliki'],
    ['needs', 'Kendala yang ingin diurus'],
] as const;

type Values = Record<(typeof fields)[number][0], string>;

export default function BusinessProfile({ profile, locked, canRead }: { profile: Values; locked: string[]; canRead: boolean }) {
    const { errors: pageErrors } = usePage().props as { errors: Record<string, string> };
    const { data, setData, put, processing, errors, recentlySuccessful } = useForm<Values>(profile);
    const [reading, setReading] = useState(false);
    const filled = fields.filter(([key]) => profile[key]).length;

    // Show what the server now holds after a save, a re-read or a delete.
    useEffect(() => setData(profile), [JSON.stringify(profile)]);

    const submit = (e: FormEvent) => {
        e.preventDefault();
        put(route('business.update'), { preserveScroll: true });
    };

    const read = () =>
        router.post(
            route('business.refresh'),
            {},
            { preserveScroll: true, preserveState: true, onStart: () => setReading(true), onFinish: () => setReading(false) },
        );

    return (
        <AppLayout title={t('Profil Usaha')}>
            <Head title={t('Profil Usaha')} />

            <div className="mx-auto flex w-full max-w-2xl flex-col gap-6 p-4 md:p-8">
                <header className="space-y-2">
                    <h1 className="text-2xl font-semibold md:text-3xl">{t('Profil Usaha')}</h1>
                    <p className="text-muted-foreground text-sm">
                        {t('Terisi otomatis dari percakapanmu dengan Pandu. Isian yang kamu ubah sendiri tidak akan ditimpa.')}
                    </p>
                    <p className="text-muted-foreground text-sm tabular-nums">
                        {t(':filled dari :total data terisi', { filled, total: fields.length })}
                    </p>
                </header>

                {canRead ? (
                    <Button type="button" variant="outline" className="self-start" disabled={reading} onClick={read}>
                        {reading ? <LoaderCircle className="animate-spin" /> : <RefreshCw strokeWidth={1.75} />}
                        {t('Perbarui dari percakapan')}
                    </Button>
                ) : (
                    <p className="bg-card rounded-xl border p-4 text-sm">{t('Pengisian otomatis belum aktif. Kamu tetap bisa mengisi sendiri.')}</p>
                )}
                <InputError message={pageErrors.profile} />

                <form onSubmit={submit} className="bg-card space-y-4 rounded-2xl border p-4 md:p-6">
                    {fields.map(([key, label]) => (
                        <div key={key} className="grid gap-2">
                            <div className="flex items-baseline justify-between gap-2">
                                <Label htmlFor={key}>{t(label)}</Label>
                                {locked.includes(key) && <span className="text-muted-foreground text-xs">{t('Diisi olehmu')}</span>}
                            </div>
                            <Input id={key} maxLength={200} value={data[key]} onChange={(e) => setData(key, e.target.value)} />
                            <InputError message={errors[key]} />
                        </div>
                    ))}
                    <div className="flex items-center gap-4">
                        <Button disabled={processing}>{t('Simpan')}</Button>
                        {recentlySuccessful && <p className="text-muted-foreground text-sm">{t('Tersimpan')}</p>}
                    </div>
                </form>

                <p className="text-muted-foreground text-xs">{t('Jangan isi NIK, NPWP, nomor rekening, atau alamat rumah.')}</p>

                <Dialog>
                    <DialogTrigger asChild>
                        <Button variant="ghost" className="text-destructive self-start">
                            {t('Hapus data profil')}
                        </Button>
                    </DialogTrigger>
                    <DialogContent>
                        <DialogTitle>{t('Hapus data profil usaha?')}</DialogTitle>
                        <DialogDescription>{t('Semua isian profil dikosongkan. Percakapanmu tidak ikut terhapus.')}</DialogDescription>
                        <DialogFooter className="gap-2">
                            <DialogClose asChild>
                                <Button variant="outline">{t('Batal')}</Button>
                            </DialogClose>
                            <DialogClose asChild>
                                <Button variant="destructive" onClick={() => router.delete(route('business.destroy'), { preserveScroll: true })}>
                                    {t('Hapus')}
                                </Button>
                            </DialogClose>
                        </DialogFooter>
                    </DialogContent>
                </Dialog>
            </div>
        </AppLayout>
    );
}
