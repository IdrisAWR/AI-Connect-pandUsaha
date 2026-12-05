import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { Fragment, useLayoutEffect, useRef } from 'react';

gsap.registerPlugin(ScrollTrigger);

interface Props {
    text: string;
    as?: 'h1' | 'h2';
    className?: string;
}

/** A heading whose words appear one by one: h1 on load, h2 in step with scrolling. */
export default function RevealHeading({ text, as: Tag = 'h2', className }: Props) {
    const ref = useRef<HTMLHeadingElement>(null);

    // Layout effect so the words are hidden before the first paint.
    useLayoutEffect(() => {
        const media = gsap.matchMedia();

        media.add('(prefers-reduced-motion: no-preference)', () => {
            gsap.from(ref.current!.children, {
                opacity: 0,
                y: 24,
                duration: 0.5,
                stagger: 0.1,
                ease: 'power2.out',
                scrollTrigger: Tag === 'h1' ? undefined : { trigger: ref.current, start: 'top 90%', end: 'top 55%', scrub: true },
            });
        });

        return () => media.revert();
    }, [text, Tag]);

    return (
        <Tag ref={ref} className={className}>
            {text.split(' ').map((word, i) => (
                <Fragment key={i}>
                    <span className="inline-block">{word}</span>{' '}
                </Fragment>
            ))}
        </Tag>
    );
}
