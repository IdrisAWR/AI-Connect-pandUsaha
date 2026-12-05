<?php

namespace App\Services;

use App\Models\User;
use GuzzleHttp\Client;
use Minishlink\WebPush\Subscription;
use Minishlink\WebPush\WebPush;
use Throwable;

class Push
{
    public static function configured(): bool
    {
        return filled(config('services.vapid.public')) && filled(config('services.vapid.private'));
    }

    /**
     * Sends to every device of the user, in each device's language.
     *
     * @param  callable(): array{title: string, body: string}  $message
     * @return int number of devices that accepted it
     */
    public function send(User $user, callable $message): int
    {
        if (! self::configured()) {
            return 0;
        }

        $original = app()->getLocale();
        $delivered = 0;

        try {
            $webPush = new WebPush(
                ['VAPID' => [
                    'subject' => config('app.url'),
                    'publicKey' => config('services.vapid.public'),
                    'privateKey' => config('services.vapid.private'),
                ]],
                client: new Client(['timeout' => 10, 'allow_redirects' => false, 'http_errors' => false]),
            );

            foreach ($user->pushSubscriptions as $device) {
                app()->setLocale($device->locale);
                $webPush->queueNotification(
                    new Subscription($device->endpoint, $device->public_key, $device->auth_token, 'aes128gcm'),
                    json_encode([...$message(), 'url' => '/dokumen']),
                    ['TTL' => 86400],
                );
            }

            foreach ($webPush->flush() as $report) {
                if ($report->isSuccess()) {
                    $delivered++;
                } elseif ($report->isSubscriptionExpired()) {
                    $user->pushSubscriptions()->where('endpoint', $report->getEndpoint())->delete();
                } else {
                    logger()->warning('Push gagal: '.$report->getReason());
                }
            }
        } catch (Throwable $e) {
            // On Windows, "Unable to create the key" means OPENSSL_CONF is not set (see README).
            report($e);
        } finally {
            app()->setLocale($original);
        }

        return $delivered;
    }
}
