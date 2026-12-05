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

export default function Register() {
    const { data, setData, post, processing, errors, reset } = useForm({
        name: '',
        business_name: '',
        email: '',
        password: '',
        password_confirmation: '',
        terms: false as boolean,
    });

    const submit: FormEventHandler = (e) => {
        e.preventDefault();
        post(route('register'), {
            onFinish: () => reset('password', 'password_confirmation'),
        });
    };

    return (
        <AuthLayout title={t('Buat akun PandUsaha')} description={t('Mulai dengan data dasar, informasi usaha lainnya bisa ditambahkan nanti')}>
            <Head title={t('Daftar Akun')} />
            <form className="flex flex-col gap-4" onSubmit={submit}>
                <div className="grid gap-2">
                    <Label htmlFor="name">{t('Nama lengkap')}</Label>
                    <Input id="name" required autoFocus autoComplete="name" value={data.name} onChange={(e) => setData('name', e.target.value)} />
                    <InputError message={errors.name} />
                </div>

                <div className="grid gap-2">
                    <Label htmlFor="business_name">{t('Nama usaha (opsional)')}</Label>
                    <Input
                        id="business_name"
                        autoComplete="organization"
                        value={data.business_name}
                        onChange={(e) => setData('business_name', e.target.value)}
                    />
                    <InputError message={errors.business_name} />
                </div>

                <div className="grid gap-2">
                    <Label htmlFor="email">{t('Email')}</Label>
                    <Input
                        id="email"
                        type="email"
                        required
                        autoComplete="email"
                        value={data.email}
                        onChange={(e) => setData('email', e.target.value)}
                    />
                    <InputError message={errors.email} />
                </div>

                <div className="grid gap-2">
                    <Label htmlFor="password">{t('Kata sandi')}</Label>
                    <p id="password-rule" className="text-muted-foreground text-xs">
                        {t('Minimal 8 karakter')}
                    </p>
                    <PasswordInput
                        id="password"
                        required
                        minLength={8}
                        aria-describedby="password-rule"
                        autoComplete="new-password"
                        value={data.password}
                        onChange={(e) => setData('password', e.target.value)}
                    />
                    <InputError message={errors.password} />
                </div>

                <div className="grid gap-2">
                    <Label htmlFor="password_confirmation">{t('Ulangi kata sandi')}</Label>
                    <PasswordInput
                        id="password_confirmation"
                        required
                        autoComplete="new-password"
                        value={data.password_confirmation}
                        onChange={(e) => setData('password_confirmation', e.target.value)}
                    />
                </div>

                <div className="flex items-start gap-3">
                    <Checkbox id="terms" checked={data.terms} onCheckedChange={(checked) => setData('terms', checked === true)} />
                    <label htmlFor="terms" className="text-sm">
                        {t('Saya menyetujui')}{' '}
                        <a href={route('terms')} target="_blank" className="underline underline-offset-4">
                            {t('Ketentuan Layanan')}
                        </a>{' '}
                        {t('dan')}{' '}
                        <a href={route('privacy')} target="_blank" className="underline underline-offset-4">
                            {t('Kebijakan Privasi')}
                        </a>
                    </label>
                </div>
                <InputError message={errors.terms} />

                <Button type="submit" className="mt-2 w-full" disabled={processing}>
                    {processing && <LoaderCircle className="h-4 w-4 animate-spin" />}
                    {t('Buat Akun')}
                </Button>

                <p className="text-muted-foreground text-center text-sm">
                    {t('Sudah memiliki akun?')} <TextLink href={route('login')}>{t('Masuk')}</TextLink>
                </p>
            </form>
        </AuthLayout>
    );
}
