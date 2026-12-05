<?php

namespace App\Http\Controllers;

use App\Rules\NoPrivateData;
use App\Services\AiService;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cookie;
use Inertia\Inertia;
use Inertia\Response;
use Throwable;

class GuestChatController extends Controller
{
    public const LIMIT = 3;

    public function show(Request $request, AiService $ai): Response
    {
        // Returning visitors skip the welcome screen.
        Cookie::queue('seen_welcome', '1', 60 * 24 * 365);

        $messages = $request->session()->get('guest_messages', []);

        return Inertia::render('guest-chat', [
            'messages' => $messages,
            'greeting' => $ai->greeting(),
            'remaining' => max(0, self::LIMIT - $this->sent($messages)),
            'limit' => self::LIMIT,
        ]);
    }

    /** Without `text` this retries the reply to the last unanswered message. */
    public function send(Request $request, AiService $ai): RedirectResponse
    {
        $data = $request->validate(['text' => ['nullable', 'string', 'max:1000', new NoPrivateData]]);
        $messages = $request->session()->get('guest_messages', []);

        if (filled($data['text'] ?? null)) {
            if ($this->sent($messages) >= self::LIMIT) {
                return back()->withErrors(['limit' => __('Pesan gratis sudah habis. Daftar atau masuk untuk melanjutkan.')]);
            }

            $messages[] = ['role' => 'user', 'text' => $data['text']];
            $request->session()->put('guest_messages', $messages);
        }

        abort_if((collect($messages)->last()['role'] ?? null) !== 'user', 422);

        try {
            $messages[] = $ai->reply($messages);
            $request->session()->put('guest_messages', $messages);
        } catch (Throwable $e) {
            report($e);

            return back()->withErrors(['ai' => __('Pandu belum berhasil menjawab. Silakan coba lagi.')]);
        }

        return back();
    }

    private function sent(array $messages): int
    {
        return collect($messages)->where('role', 'user')->count();
    }
}
