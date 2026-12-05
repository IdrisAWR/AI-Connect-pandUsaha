import { cn } from '@/lib/utils';

// Decorative: the product name is always written next to it or in the page heading.
export default function Logo({ className }: { className?: string }) {
    return <img src="/logo-mark.png" alt="" className={cn('object-contain', className)} />;
}
