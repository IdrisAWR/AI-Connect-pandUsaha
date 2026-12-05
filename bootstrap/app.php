<?php

use App\Http\Middleware\HandleInertiaRequests;
use App\Http\Middleware\SetLocale;
use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Exceptions;
use Illuminate\Foundation\Configuration\Middleware;
use Illuminate\Http\Middleware\AddLinkHeadersForPreloadedAssets;
use Inertia\Middleware\EncryptHistory;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(
        web: __DIR__.'/../routes/web.php',
        commands: __DIR__.'/../routes/console.php',
        health: '/up',
    )
    ->withMiddleware(function (Middleware $middleware) {
        // The ngrok agent connects from this machine; trusting it makes asset and redirect URLs https.
        $middleware->trustProxies(at: ['127.0.0.1', '::1']);

        // Reset links are built from the request host, so only APP_URL's host is answered (skipped locally).
        $middleware->trustHosts();

        // A password change or reset signs out the account's other sessions.
        $middleware->authenticateSessions();

        // Written by the language button in the browser, so it cannot be encrypted.
        $middleware->encryptCookies(except: ['locale']);

        $middleware->web(append: [
            SetLocale::class,
            HandleInertiaRequests::class,
            AddLinkHeadersForPreloadedAssets::class,
            EncryptHistory::class,
        ]);
    })
    ->withExceptions(function (Exceptions $exceptions) {
        //
    })->create();
