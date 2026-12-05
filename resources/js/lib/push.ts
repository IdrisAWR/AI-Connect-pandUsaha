/** Null when the browser cannot do push, or the service worker is not registered (npm run dev). */
export async function pushRegistration(): Promise<ServiceWorkerRegistration | null> {
    if (!('serviceWorker' in navigator) || !('PushManager' in window) || !('Notification' in window)) return null;

    return (await navigator.serviceWorker.getRegistration()) ? navigator.serviceWorker.ready : null;
}

export async function currentSubscription(): Promise<PushSubscription | null> {
    return (await pushRegistration())?.pushManager.getSubscription() ?? null;
}

/** The VAPID public key arrives as URL-safe base64; the browser wants bytes. */
export function keyBytes(key: string) {
    const base64 = key.replace(/-/g, '+').replace(/_/g, '/');

    return Uint8Array.from(atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, '=')), (c) => c.charCodeAt(0));
}
