<?php

namespace App\Http\Controllers;

use App\Models\Consultation;
use App\Rules\NoPrivateData;
use App\Services\AiService;
use App\Services\BusinessProfile;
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
    public function create(Request $request, AiService $ai): Response|RedirectResponse
    {
        // Set when a guest conversation was just moved into this account.
        if ($id = $request->session()->pull('resume_consultation')) {
            return to_route('consultations.show', $id);
        }

        return Inertia::render('chat', ['greeting' => $ai->greeting()]);
    }

    public function store(Request $request, AiService $ai): RedirectResponse
    {
        $data = $request->validate(['text' => ['required', 'string', 'max:1000', new NoPrivateData]]);

        $consultation = $request->user()->consultations()->create(['messages' => [['role' => 'user', 'text' => $data['text']]]]);
        $redirect = to_route('consultations.show', $consultation);

        return $this->respond($consultation, $ai) ? $redirect : $redirect->withErrors(['ai' => __(self::AI_FAILED)]);
    }

    public function show(Request $request, Consultation $consultation): Response
    {
        $this->own($request, $consultation);

        return Inertia::render('chat', [
            'consultation' => $consultation,
            // The team service has no summary endpoint, so the button needs its own key.
            'canSummarize' => filled(config('services.groq.key')),
        ]);
    }

    /** Without `text` this retries the reply to the last unanswered message. */
    public function message(Request $request, Consultation $consultation, AiService $ai): RedirectResponse
    {
        $this->own($request, $consultation);

        $data = $request->validate(['text' => ['nullable', 'string', 'max:1000', new NoPrivateData]]);
        $messages = $consultation->messages;

        if (filled($data['text'] ?? null)) {
            if (count($messages) >= self::MAX_MESSAGES) {
                return back()->withErrors(['text' => __('Percakapan ini sudah panjang. Mulai chat baru.')]);
            }

            $messages[] = ['role' => 'user', 'text' => $data['text']];
            $consultation->update(['messages' => $messages, 'summary' => null]);
        }

        abort_if((collect($messages)->last()['role'] ?? null) !== 'user', 422);

        return $this->respond($consultation, $ai) ? back() : back()->withErrors(['ai' => __(self::AI_FAILED)]);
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

    private function respond(Consultation $consultation, AiService $ai): bool
    {
        try {
            $messages = $consultation->messages;
            $messages[] = $ai->reply($messages);
            $consultation->update(['messages' => $messages]);

            $user = request()->user();
            defer(fn () => app(BusinessProfile::class)->learn($user, $messages));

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
