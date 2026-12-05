<?php

namespace App\Services;

use Illuminate\Http\Client\PendingRequest;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use RuntimeException;
use Throwable;

/** Client for the team's RAG service in /ai-service. */
class AiService
{
    // Copy of the service's /sapaan, shown when it cannot be reached.
    private const GREETING = [
        'text' => '👋 Sugeng rawuh, Juragan! Saya bantu urus izin & pajak usahanya, santai aja. Jualan apa nih? Ketik aja, atau pilih di bawah 😊',
        'chips' => ['Saya jualan makanan', 'Izin apa yang saya butuhkan?', 'Saya kena pajak nggak?', 'Cara daftar halal gratis'],
    ];

    /** @return array{text: string, chips: string[]} */
    public function greeting(): array
    {
        if ($cached = Cache::get('ai.greeting')) {
            return $cached;
        }

        try {
            $data = $this->http(5)->get('sapaan')->throw()->json();
            $greeting = ['text' => (string) $data['jawaban'], 'chips' => $this->chips($data['chips'] ?? [])];
        } catch (Throwable $e) {
            report($e);
            $greeting = self::GREETING;
        }

        // A short life for the fallback so a sleeping service is retried soon, without slowing every page.
        Cache::put('ai.greeting', $greeting, $greeting === self::GREETING ? 60 : 3600);

        return $greeting;
    }

    /**
     * Answers the last message, which must be the user's.
     *
     * @return array{role: string, text: string, source: string, chips: string[]}
     */
    public function reply(array $messages): array
    {
        $question = array_pop($messages);
        $history = array_map(
            fn ($m) => ['role' => $m['role'] === 'user' ? 'user' : 'bot', 'text' => $m['text']],
            array_slice($messages, -6),
        );

        $data = $this->http(60)->post('tanya', ['pertanyaan' => $question['text'], 'riwayat' => $history])->throw()->json();

        // When every model fails the service still answers 200, with a "busy" text and model = null.
        if (empty($data['model']) || ! is_string($data['jawaban'] ?? null) || trim($data['jawaban']) === '') {
            throw new RuntimeException('Layanan AI tidak memberi jawaban.');
        }

        return [
            'role' => 'pandu',
            'text' => $data['jawaban'],
            'source' => is_string($data['sumber'] ?? null) ? $data['sumber'] : '',
            'chips' => $this->chips($data['chips'] ?? []),
        ];
    }

    public function transcribe(UploadedFile $audio): string
    {
        $text = $this->http(60)
            ->attach('audio', $audio->get(), 'voice.'.($audio->guessExtension() ?: 'webm'))
            ->post('transkrip')
            ->throw()
            ->json('teks');

        return is_string($text) && trim($text) !== '' ? trim($text) : throw new RuntimeException('Transkrip kosong.');
    }

    private function http(int $timeout): PendingRequest
    {
        return Http::baseUrl(rtrim(config('services.ai.url'), '/'))->timeout($timeout);
    }

    private function chips(mixed $chips): array
    {
        return array_values(array_filter(is_array($chips) ? $chips : [], 'is_string'));
    }
}
