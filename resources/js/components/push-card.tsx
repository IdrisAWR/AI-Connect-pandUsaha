import InputError from '@/components/input-error';
import { Button } from '@/components/ui/button';
import { t } from '@/lib/i18n';
import { currentSubscription, keyBytes, pushRegistration } from '@/lib/push';
import { router, usePage } from '@inertiajs/react';
import { Bell, BellOff } from 'lucide-react';
import { useEffect, useState } from 'react';

type State = 'checking' | 'unsupported' | 'off' | 'on';

export default function PushCard({ publicKey }: { publicKey: string | null }) {
    const { errors } = usePage().props as { errors: Record<string, string> };
    const [state, setState] = useState<State>('checking');
    const [message, setMessage] = useState('');

    useEffect(() => {
        pushRegistration().then(async (registration) => {
            if (!registration) return setState('unsupported');
            const subscription = await registration.pushManager.getSubscription();
            setState(subscription ? 'on' : 'off');
            // Re-sent on each visit so the server follows this account and language.
            if (subscription && publicKey) save(subscription);
        });
    }, []);

    const save = (subscription: PushSubscription) =>
        router.post(route('push.store'), subscription.toJSON() as never, {
            preserveScroll: true,
            preserveState: true,
            onSuccess: () => setState('on'),
        });

    const enable = async () => {
        setMessage('');

        try {
            if ((await Notification.requestPermission()) !== 'granted') {
                return setMessage(t('Izin notifikasi ditolak. Aktifkan lewat pengaturan browser.'));
            }
            const registration = (await pushRegistration())!;
            save(await registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(publicKey!) }));
        } catch {
            setMessage(t('Notifikasi belum bisa diaktifkan di perangkat ini.'));
        }
    };

    const disable = async () => {
        const subscription = await currentSubscription();
        if (subscription) {
            await subscription.unsubscribe();
            router.delete(route('push.destroy'), { data: { endpoint: subscription.endpoint }, preserveScroll: true });
        }
        setState('off');
    };

    return (
        <section className="bg-card space-y-3 rounded-2xl border p-4">
            <h2 className="font-semibold">{t('Notifikasi pengingat')}</h2>
            <p className="text-muted-foreground text-sm">{t('Dikirim 90, 30, dan 7 hari sebelum berakhir, serta saat sudah berakhir.')}</p>

            {!publicKey ? (
                <p className="text-sm">{t('Notifikasi belum diatur di server.')}</p>
            ) : state === 'unsupported' ? (
                <p className="text-sm">{t('Perangkat ini belum mendukung. Di iPhone, pasang dulu PandUsaha ke layar utama.')}</p>
            ) : state === 'on' ? (
                <div className="flex flex-wrap gap-2">
                    <Button variant="outline" onClick={() => router.post(route('push.test'), {}, { preserveScroll: true })}>
                        <Bell strokeWidth={1.75} />
                        {t('Kirim notifikasi uji')}
                    </Button>
                    <Button variant="ghost" onClick={disable}>
                        <BellOff strokeWidth={1.75} />
                        {t('Matikan')}
                    </Button>
                </div>
            ) : (
                <Button onClick={enable} disabled={state === 'checking'}>
                    <Bell strokeWidth={1.75} />
                    {t('Aktifkan di perangkat ini')}
                </Button>
            )}
            <InputError message={message || errors.push || errors.endpoint} />
        </section>
    );
}
