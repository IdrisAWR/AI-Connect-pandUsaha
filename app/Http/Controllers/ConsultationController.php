<?php

namespace App\Http\Controllers;

use App\Models\Consultation;
use App\Services\Groq;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Inertia\Inertia;
use Inertia\Response;
use Throwable;

class ConsultationController extends Controller
{
    private const MAX_MESSAGES = 40;

    private const AI_FAILED = 'Pandu belum berhasil menjawab. Pesanmu tersimpan, silakan coba lagi.';

    /** Home for signed-in users: an empty chat. */
    public function create(Request $request): Response|RedirectResponse
    {
        // Set when a guest conversation was just moved into this account.
        if ($id = $request->session()->pull('resume_consultation')) {
            return to_route('consultations.show', $id);
        }

        return Inertia::render('chat');
    }

    public function store(Request $request, Groq $groq): RedirectResponse
    {
        $data = $request->validate(['text' => ['required', 'string', 'max:1000']]);

        $consultation = $request->user()->consultations()->create(['messages' => [['role' => 'user', 'text' => $data['text']]]]);
        $redirect = to_route('consultations.show', $consultation);

        return $this->respond($consultation, $groq) ? $redirect : $redirect->withErrors(['ai' => __(self::AI_FAILED)]);
    }

    public function show(Request $request, Consultation $consultation): Response
    {
        $this->own($request, $consultation);

        return Inertia::render('chat', [
            'consultation' => $consultation,
            'sources' => [...config('guides.perizinan.sources'), ...config('guides.pajak.sources')],
            'sourcesDate' => config('guides.written_at'),
        ]);
    }

    /** Without `text` this retries the reply to the last unanswered message. */
    public function message(Request $request, Consultation $consultation, Groq $groq): RedirectResponse
    {
        $this->own($request, $consultation);

        $data = $request->validate(['text' => ['nullable', 'string', 'max:1000']]);
        $messages = $consultation->messages;

        if (filled($data['text'] ?? null)) {
            if (count($messages) >= self::MAX_MESSAGES) {
                return back()->withErrors(['text' => __('Percakapan ini sudah panjang. Mulai chat baru.')]);
            }

            $messages[] = ['role' => 'user', 'text' => $data['text']];
            $consultation->update(['messages' => $messages, 'summary' => null]);
        }

        abort_if((collect($messages)->last()['role'] ?? null) !== 'user', 422);

        return $this->respond($consultation, $groq) ? back() : back()->withErrors(['ai' => __(self::AI_FAILED)]);
    }

    public function summarize(Request $request, Consultation $consultation, Groq $groq): RedirectResponse
    {
        $this->own($request, $consultation);
        abort_if($consultation->messages === [], 422);

        try {
            $consultation->update(['summary' => $groq->summarize($consultation->messages)]);
        } catch (Throwable $e) {
            report($e);

            return back()->withErrors(['ai' => __('Ringkasan belum berhasil dibuat. Silakan coba lagi.')]);
        }

        return back();
    }

    public function destroy(Request $request, Consultation $consultation): RedirectResponse
    {
        $this->own($request, $consultation);
        $consultation->delete();

        return to_route('dashboard');
    }

    private function respond(Consultation $consultation, Groq $groq): bool
    {
        try {
            $messages = $consultation->messages;
            $messages[] = ['role' => 'pandu', 'text' => $groq->reply($messages)];
            $consultation->update(['messages' => $messages]);

            return true;
        } catch (Throwable $e) {
            report($e);

            return false;
        }
    }

    // 404 rather than 403 so other accounts' ids are not confirmed to exist.
    private function own(Request $request, Consultation $consultation): void
    {
        abort_unless((int) $consultation->user_id === $request->user()->id, 404);
    }
}
