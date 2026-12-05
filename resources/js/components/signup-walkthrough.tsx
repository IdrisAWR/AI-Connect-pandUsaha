import { Button } from '@/components/ui/button';
import { Dialog, DialogContent, DialogDescription, DialogTitle } from '@/components/ui/dialog';
import { t } from '@/lib/i18n';
import { cn } from '@/lib/utils';
import { Link } from '@inertiajs/react';
import { FileText, History, MessagesSquare } from 'lucide-react';
import { TouchEvent, useRef, useState } from 'react';

const slides = [
    { icon: MessagesSquare, title: 'Pesan gratismu sudah habis', body: 'Daftar atau masuk untuk melanjutkan tanya jawab dengan Pandu.' },
    { icon: History, title: 'Percakapanmu ikut tersimpan', body: 'Chat yang baru saja kamu mulai dipindahkan ke akunmu dan bisa dilanjutkan.' },
    { icon: FileText, title: 'Riwayat dan sumber aturan', body: 'Jawaban Pandu disertai sumber aturan, dan chatmu bisa dibuka lagi kapan saja.' },
];

export default function SignupWalkthrough({ open, onOpenChange }: { open: boolean; onOpenChange: (open: boolean) => void }) {
    const [step, setStep] = useState(0);
    const touchStart = useRef(0);
    const { icon: Icon, title, body } = slides[step];
    const last = step === slides.length - 1;
    const go = (to: number) => setStep(Math.min(slides.length - 1, Math.max(0, to)));

    const swipe = (e: TouchEvent) => {
        const distance = e.changedTouches[0].clientX - touchStart.current;
        if (Math.abs(distance) > 48) go(step + (distance < 0 ? 1 : -1));
    };

    return (
        <Dialog
            open={open}
            onOpenChange={(value) => {
                if (value) setStep(0);
                onOpenChange(value);
            }}
        >
            <DialogContent className="max-w-sm rounded-2xl">
                <div
                    className="flex min-h-56 flex-col items-center justify-center gap-4 text-center"
                    onTouchStart={(e) => (touchStart.current = e.touches[0].clientX)}
                    onTouchEnd={swipe}
                >
                    <span className="bg-secondary text-primary flex size-16 items-center justify-center rounded-full">
                        <Icon className="size-8" strokeWidth={1.5} />
                    </span>
                    <DialogTitle className="font-serif text-xl">{t(title)}</DialogTitle>
                    <DialogDescription>{t(body)}</DialogDescription>
                </div>

                <div className="flex justify-center gap-2">
                    {slides.map((slide, i) => (
                        <button
                            key={slide.title}
                            type="button"
                            onClick={() => go(i)}
                            aria-label={t('Langkah :step dari :total', { step: i + 1, total: slides.length })}
                            aria-current={i === step}
                            className={cn('h-2 rounded-full', i === step ? 'bg-primary w-6' : 'bg-input w-2')}
                        />
                    ))}
                </div>

                {last ? (
                    <div className="grid gap-2">
                        <Button asChild>
                            <Link href={route('register')}>{t('Daftar Akun')}</Link>
                        </Button>
                        <Button asChild variant="outline">
                            <Link href={route('login')}>{t('Masuk')}</Link>
                        </Button>
                    </div>
                ) : (
                    <div className="grid gap-2">
                        <Button onClick={() => go(step + 1)}>{t('Lanjut')}</Button>
                        <Button asChild variant="ghost">
                            <Link href={route('login')}>{t('Sudah punya akun? Masuk')}</Link>
                        </Button>
                    </div>
                )}
            </DialogContent>
        </Dialog>
    );
}
