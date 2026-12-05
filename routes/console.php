<?php

use App\Models\Document;
use App\Services\Push;
use Illuminate\Foundation\Inspiring;
use Illuminate\Support\Facades\Artisan;
use Illuminate\Support\Facades\Schedule;
use Minishlink\WebPush\VAPID;

Artisan::command('inspire', function () {
    $this->comment(Inspiring::quote());
})->purpose('Display an inspiring quote');

Artisan::command('push:keys', function () {
    $keys = VAPID::createVapidKeys();
    $this->line("VAPID_PUBLIC_KEY={$keys['publicKey']}");
    $this->line("VAPID_PRIVATE_KEY={$keys['privateKey']}");
})->purpose('Print a new key pair for web push');

Artisan::command('reminders:send', function (Push $push) {
    $sent = 0;
    $soon = today()->addDays(max(Document::MILESTONES));

    foreach (Document::with('user')->whereDate('expires_at', '<=', $soon)->lazyById() as $document) {
        $milestone = $document->dueMilestone();

        if ($milestone === null) {
            continue;
        }

        $delivered = $push->send($document->user, fn () => [
            'title' => __('Pengingat dokumen'),
            'body' => $document->days_left < 0
                ? __(':name sudah berakhir.', ['name' => $document->name])
                : __(':name berakhir :days hari lagi.', ['name' => $document->name, 'days' => $document->days_left]),
        ]);

        // Left unmarked when nothing arrived, so the next run tries again.
        if ($delivered > 0) {
            $document->update(['reminded_at_days' => $milestone]);
            $sent++;
        }
    }

    $this->info("Pengingat terkirim: $sent");
})->purpose('Send document expiry reminders');

Schedule::command('reminders:send')->dailyAt('08:00')->withoutOverlapping();
