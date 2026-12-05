import { t } from '@/lib/i18n';
// Components
import { Head, useForm } from '@inertiajs/react';
import { LoaderCircle } from 'lucide-react';
import { FormEventHandler } from 'react';

import TextLink from '@/components/text-link';
import { Button } from '@/components/ui/button';
import AuthLayout from '@/layouts/auth-layout';

export default function VerifyEmail({ status }: { status?: string }) {
    const { post, processing } = useForm({});

    const submit: FormEventHandler = (e) => {
        e.preventDefault();

        post(route('verification.send'));
    };

    return (
        <AuthLayout title={t('Verifikasi email')} description={t('Klik tautan yang kami kirim ke emailmu')}>
            <Head title={t('Verifikasi email')} />

            {status === 'verification-link-sent' && (
                <div className="text-success mb-4 text-center text-sm font-medium">{t('Tautan verifikasi baru sudah dikirim.')}</div>
            )}

            <form onSubmit={submit} className="space-y-6 text-center">
                <Button disabled={processing} variant="secondary">
                    {processing && <LoaderCircle className="h-4 w-4 animate-spin" />}
                    {t('Kirim ulang email verifikasi')}
                </Button>

                <TextLink href={route('logout')} method="post" className="mx-auto block text-sm">
                    {t('Keluar')}
                </TextLink>
            </form>
        </AuthLayout>
    );
}
