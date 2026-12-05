<?php

namespace App\Providers;

use App\Services\BusinessProfile;
use Illuminate\Auth\Events\Login;
use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Foundation\Console\ServeCommand;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Event;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Support\ServiceProvider;

class AppServiceProvider extends ServiceProvider
{
    public function boot(): void
    {
        // Windows needs this to create push encryption keys, and `artisan serve` drops unlisted variables.
        ServeCommand::$passthroughVariables[] = 'OPENSSL_CONF';

        // New accounts are free to create, so the per-IP cap is what bounds the shared quota.
        RateLimiter::for('ai', fn (Request $request) => [
            Limit::perMinute(10)->by('minute:'.$request->user()->id),
            Limit::perDay(100)->by('day:'.$request->user()->id),
            Limit::perDay(300)->by('ip:'.$request->ip()),
        ]);

        // Open to guests too, and every call costs the team service's quota.
        RateLimiter::for('voice', fn (Request $request) => [
            Limit::perMinute(6)->by('minute:'.($request->user()?->id ?? $request->ip())),
            Limit::perDay(60)->by('day:'.($request->user()?->id ?? $request->ip())),
        ]);

        // The 3-message quota lives in the session, so clearing cookies resets it; the IP cap bounds the cost.
        RateLimiter::for('guest-chat', fn (Request $request) => [
            Limit::perMinute(6)->by('minute:'.$request->ip()),
            Limit::perDay(30)->by('day:'.$request->ip()),
        ]);

        // Covers both login and registration: a guest conversation follows them into the account.
        Event::listen(function (Login $event) {
            if ($messages = session()->pull('guest_messages')) {
                session()->put('resume_consultation', $event->user->consultations()->create(['messages' => $messages])->id);
                defer(fn () => app(BusinessProfile::class)->learn($event->user, $messages));
            }
        });
    }
}
