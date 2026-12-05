<?php

namespace App\Http\Controllers;

use App\Models\Document;
use App\Services\Push;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Validation\Rule;
use Inertia\Inertia;
use Inertia\Response;

class DocumentController extends Controller
{
    public function index(Request $request): Response
    {
        return Inertia::render('documents', [
            'documents' => $request->user()->documents()->orderByRaw('expires_at is null')->orderBy('expires_at')->get(),
            'types' => Document::TYPES,
            'pushKey' => Push::configured() ? config('services.vapid.public') : null,
        ]);
    }

    public function store(Request $request): RedirectResponse
    {
        $request->user()->documents()->create($this->input($request));

        return back();
    }

    public function update(Request $request, Document $document): RedirectResponse
    {
        $this->own($request, $document);
        $document->fill($this->input($request));

        // A new expiry date starts the reminders over.
        if ($document->isDirty('expires_at')) {
            $document->reminded_at_days = null;
        }

        $document->save();

        return back();
    }

    public function destroy(Request $request, Document $document): RedirectResponse
    {
        $this->own($request, $document);
        $document->delete();

        return back();
    }

    private function input(Request $request): array
    {
        return $request->validate([
            'type' => ['required', Rule::in(Document::TYPES)],
            'name' => ['required', 'string', 'max:100'],
            'expires_at' => ['nullable', 'date_format:Y-m-d', 'after:2000-01-01', 'before:2100-01-01'],
        ]);
    }

    private function own(Request $request, Document $document): void
    {
        abort_unless((int) $document->user_id === $request->user()->id, 404);
    }
}
