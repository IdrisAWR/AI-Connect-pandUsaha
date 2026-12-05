import Chat from '@/components/chat';
import Logo from '@/components/logo';
import SignupWalkthrough from '@/components/signup-walkthrough';
import Toggles from '@/components/toggles';
import { Button } from '@/components/ui/button';
import { t } from '@/lib/i18n';
import { type Greeting, type Message } from '@/types';
import { Head, Link, usePage } from '@inertiajs/react';
import { useState } from 'react';

export default function GuestChat({
    messages,
    greeting,
    remaining,
    limit,
}: {
    messages: Message[];
    greeting: Greeting;
    remaining: number;
    limit: number;
}) {
    const { errors } = usePage().props as { errors: Record<string, string> };
    const [walkthrough, setWalkthrough] = useState(false);
    const exhausted = remaining === 0;

    return (
        <div className="flex min-h-svh flex-col">
            <Head title={t('Tanya Pandu')} />

            <header className="bg-background sticky top-0 z-10 flex h-16 items-center justify-between border-b px-4">
                <Link href={route('home', { intro: 1 })} aria-label="PandUsaha" className="flex items-center gap-2 font-semibold">
                    <Logo className="size-8" />
                    <span className="hidden sm:inline">PandUsaha</span>
                </Link>
                <div className="flex items-center gap-2">
                    <Toggles />
                    <Button asChild variant="ghost" size="sm">
                        <Link href={route('login')}>{t('Masuk')}</Link>
                    </Button>
                    <Button asChild size="sm">
                        <Link href={route('register')}>{t('Daftar')}</Link>
                    </Button>
                </div>
            </header>

            <Chat
                messages={messages}
                greeting={greeting}
                url={route('guest.send')}
                error={errors.ai || errors.limit || errors.text}
                onBlocked={exhausted ? () => setWalkthrough(true) : undefined}
                footer={
                    <>
                        <p className="tabular-nums">
                            {exhausted ? t('Pesan gratis sudah habis.') : t('Sisa :remaining dari :limit pesan gratis.', { remaining, limit })}{' '}
                            {exhausted && (
                                <button type="button" onClick={() => setWalkthrough(true)} className="text-primary underline underline-offset-4">
                                    {t('Lanjutkan percakapan')}
                                </button>
                            )}
                        </p>
                        <p>{t('Dijawab oleh AI. Jangan kirim kata sandi, OTP, NIK, atau NPWP. Informasi awal, bukan keputusan resmi.')}</p>
                    </>
                }
            />

            <SignupWalkthrough open={walkthrough} onOpenChange={setWalkthrough} />
        </div>
    );
}
