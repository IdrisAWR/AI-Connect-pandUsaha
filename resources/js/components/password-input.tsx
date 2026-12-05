import { Input } from '@/components/ui/input';
import { t } from '@/lib/i18n';
import { Eye, EyeOff } from 'lucide-react';
import { ComponentProps, useState } from 'react';

export default function PasswordInput(props: ComponentProps<'input'>) {
    const [visible, setVisible] = useState(false);
    const Icon = visible ? EyeOff : Eye;

    return (
        <div className="relative">
            <Input {...props} type={visible ? 'text' : 'password'} className="pr-12" />
            <button
                type="button"
                onClick={() => setVisible(!visible)}
                aria-label={visible ? t('Sembunyikan kata sandi') : t('Tampilkan kata sandi')}
                aria-pressed={visible}
                className="text-muted-foreground absolute inset-y-0 right-0 flex w-12 items-center justify-center rounded-md"
            >
                <Icon className="size-4" strokeWidth={1.5} />
            </button>
        </div>
    );
}
