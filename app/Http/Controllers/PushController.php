<?php

namespace App\Http\Controllers;

use App\Models\PushSubscription;
use App\Services\Push;
use Closure;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;

class PushController extends Controller
{
    // The server posts to this address, so only the browsers' own push services are accepted.
    private const HOSTS = '/(^|\.)(fcm\.googleapis\.com|push\.services\.mozilla\.com|notify\.windows\.com|push\.apple\.com)$/';

    public function store(Request $request): RedirectResponse
    {
        $data = $request->validate([
            'endpoint' => ['required', 'url:https', 'max:500', function (string $attribute, mixed $value, Closure $fail) {
                if (! preg_match(self::HOSTS, (string) parse_url($value, PHP_URL_HOST))) {
                    $fail(__('Layanan notifikasi browser ini belum didukung.'));
                }
            }],
            'keys.p256dh' => ['required', 'string', 'max:255'],
            'keys.auth' => ['required', 'string', 'max:255'],
        ]);

        // One device belongs to whoever enabled it last.
        PushSubscription::updateOrCreate(['endpoint' => $data['endpoint']], [
            'user_id' => $request->user()->id,
            'public_key' => $data['keys']['p256dh'],
            'auth_token' => $data['keys']['auth'],
            'locale' => app()->getLocale(),
        ]);

        return back();
    }

    public function destroy(Request $request): RedirectResponse
    {
        $request->user()->pushSubscriptions()->where('endpoint', $request->string('endpoint'))->delete();

        return back();
    }

    public function test(Request $request, Push $push): RedirectResponse
    {
        $delivered = $push->send($request->user(), fn () => [
            'title' => 'PandUsaha',
            'body' => __('Notifikasi pengingat sudah aktif di perangkat ini.'),
        ]);

        return $delivered > 0 ? back() : back()->withErrors(['push' => __('Notifikasi uji belum terkirim.')]);
    }
}
