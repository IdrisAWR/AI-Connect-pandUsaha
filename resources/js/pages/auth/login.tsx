import { t } from '@/lib/i18n';
import { Head, useForm } from '@inertiajs/react';
import { LoaderCircle } from 'lucide-react';
import { FormEventHandler } from 'react';

import InputError from '@/components/input-error';
import PasswordInput from '@/components/password-input';
import TextLink from '@/components/text-link';
import { Button } from '@/components/ui/button';
import { Checkbox } from '@/components/ui/checkbox';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import AuthLayout from '@/layouts/auth-layout';

export default function Login({ status, canResetPassword }: { status?: string; canResetPassword: boolean }) {
    const { data, setData, post, processing, errors, reset } = useForm({
        email: '',
        password: '',
        remember: false as boolean,
    });

    const submit: FormEventHandler = (e) => {
        e.preventDefault();
        post(route('login'), {
            onFinish: () => reset('password'),
        });
    };

    return (
        <AuthLayout title={t('Selamat datang kembali')} description={t('Masuk untuk melanjutkan konsultasimu')}>
            <Head title={t('Masuk')} />

            {status && <p className="text-success text-sm">{status}</p>}

            <form className="flex flex-col gap-4" onSubmit={submit}>
                <div className="grid gap-2">
                    <Label htmlFor="email">{t('Email')}</Label>
                    <Input
                        id="email"
                        type="email"
                        required
                        autoFocus
                        autoComplete="email"
                        value={data.email}
                        onChange={(e) => setData('email', e.target.value)}
                    />
                    <InputError message={errors.email} />
                </div>

                <div className="grid gap-2">
                    <div className="flex items-center justify-between">
                        <Label htmlFor="password">{t('Kata sandi')}</Label>
                        {canResetPassword && (
                            <TextLink href={route('password.request')} className="text-sm">
                                {t('Lupa kata sandi?')}
                            </TextLink>
                        )}
                    </div>
                    <PasswordInput
                        id="password"
                        required
                        autoComplete="current-password"
                        value={data.password}
                        onChange={(e) => setData('password', e.target.value)}
                    />
                    <InputError message={errors.password} />
                </div>

                <div className="flex items-center gap-3">
                    <Checkbox id="remember" checked={data.remember} onCheckedChange={(checked) => setData('remember', checked === true)} />
                    <Label htmlFor="remember">{t('Ingat saya')}</Label>
                </div>

                <Button type="submit" className="mt-2 w-full" disabled={processing}>
                    {processing && <LoaderCircle className="h-4 w-4 animate-spin" />}
                    {t('Masuk')}
                </Button>

                <p className="text-muted-foreground text-center text-sm">
                    {t('Belum memiliki akun?')} <TextLink href={route('register')}>{t('Daftar Akun')}</TextLink>
                </p>
            </form>
        </AuthLayout>
    );
}
