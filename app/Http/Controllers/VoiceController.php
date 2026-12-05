<?php

namespace App\Http\Controllers;

use App\Services\AiService;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Throwable;

class VoiceController extends Controller
{
    /** Turns a recording into text; the user checks it before sending. */
    public function __invoke(Request $request, AiService $ai): JsonResponse
    {
        $request->validate([
            // Browsers label audio-only recordings as video/webm or video/mp4.
            'audio' => ['required', 'file', 'max:10240', 'mimetypes:audio/webm,video/webm,audio/ogg,application/ogg,audio/mp4,video/mp4,audio/x-m4a,audio/mpeg,audio/wav,audio/x-wav'],
        ]);

        try {
            return response()->json(['text' => $ai->transcribe($request->file('audio'))]);
        } catch (Throwable $e) {
            report($e);

            return response()->json(['message' => __('Suara belum bisa diproses. Coba ketik saja.')], 502);
        }
    }
}
