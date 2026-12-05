import { Button } from '@/components/ui/button';
import { t } from '@/lib/i18n';
import { LoaderCircle, Mic, Square } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

const MAX_SECONDS = 60;

interface Props {
    onText: (text: string) => void;
    onError: (message: string) => void;
}

export default function VoiceButton({ onText, onError }: Props) {
    const [state, setState] = useState<'idle' | 'recording' | 'sending'>('idle');
    const recorder = useRef<MediaRecorder | null>(null);
    const gone = useRef(false);

    // Release the microphone if the page is left mid-recording.
    useEffect(() => {
        gone.current = false;

        return () => {
            gone.current = true;
            if (recorder.current?.state === 'recording') recorder.current.stop();
        };
    }, []);

    const upload = async (audio: Blob) => {
        setState('sending');
        const form = new FormData();
        form.append('audio', audio, 'voice');
        const token = document.cookie.match(/XSRF-TOKEN=([^;]+)/)?.[1] ?? '';

        try {
            const response = await fetch(route('voice'), {
                method: 'POST',
                body: form,
                headers: { Accept: 'application/json', 'X-XSRF-TOKEN': decodeURIComponent(token) },
            });
            const data = await response.json();
            if (!response.ok) throw new Error(data.message);
            onText(data.text);
        } catch {
            onError(t('Suara belum bisa diproses. Coba ketik saja.'));
        } finally {
            setState('idle');
        }
    };

    const toggle = async () => {
        if (state === 'recording') return recorder.current?.stop();

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            const chunks: Blob[] = [];
            const next = new MediaRecorder(stream);
            const limit = setTimeout(() => next.state === 'recording' && next.stop(), MAX_SECONDS * 1000);

            next.ondataavailable = (e) => chunks.push(e.data);
            next.onstop = () => {
                clearTimeout(limit);
                stream.getTracks().forEach((track) => track.stop());
                if (!gone.current) upload(new Blob(chunks, { type: next.mimeType }));
            };
            next.start();
            recorder.current = next;
            onError('');
            setState('recording');
        } catch {
            onError(t('Mikrofon tidak bisa dipakai. Izinkan akses mikrofon di browser.'));
        }
    };

    return (
        <Button
            type="button"
            size="icon"
            variant={state === 'recording' ? 'destructive' : 'ghost'}
            onClick={toggle}
            disabled={state === 'sending'}
            aria-label={state === 'recording' ? t('Berhenti merekam') : t('Rekam suara')}
            aria-pressed={state === 'recording'}
        >
            {state === 'sending' ? <LoaderCircle className="animate-spin" /> : state === 'recording' ? <Square /> : <Mic strokeWidth={1.75} />}
        </Button>
    );
}
