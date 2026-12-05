<?php

namespace App\Rules;

use Closure;
use Illuminate\Contracts\Validation\ValidationRule;

/** Rejects a chat message before it is stored or sent to the AI. Same idea as the censor in ai-service/main.py. */
class NoPrivateData implements ValidationRule
{
    // shortcut: pattern matching only, so spelled-out or oddly spaced numbers get through.
    private const PATTERNS = [
        // NPWP in its dotted form
        '/\b\d{2}\.\d{3}\.\d{3}\.\d-\d{3}\.\d{3}\b/',
        // Phone number
        '/(?<!\d)(?:\+62|62|0)8\d{1,3}[\s-]?\d{3,4}[\s-]?\d{3,5}(?!\d)/',
        // NIK, NPWP, NIB or card number: 13 digits or more
        '/(?<![\d.])\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{1,7}(?![\d.])/',
        // Bank or e-wallet account
        '/\b(?:no\.?\s*rek(?:ening)?|norek|rekening|rek\.?|bca|bri|bni|mandiri|bsi|dana|ovo|gopay)\s*(?:saya|ku|aku|:|=)?\s*\d[\d\s-]{6,20}\d/i',
        // A secret that is actually written out; asking "lupa password OSS" stays allowed.
        '/\b(?:password|passwd|kata sandi|sandi|pin|otp)\b\s*(?:saya|ku|aku|nya)?\s*(?:(?:[:=]|adalah)\s*\S+|(?=\S*\d)\S{4,})/i',
    ];

    public function validate(string $attribute, mixed $value, Closure $fail): void
    {
        foreach (self::PATTERNS as $pattern) {
            if (preg_match($pattern, (string) $value)) {
                $fail(__('Pesan tidak terkirim karena berisi data pribadi (misalnya NIK, NPWP, nomor HP, rekening, kata sandi, atau OTP). Hapus data tersebut, lalu kirim lagi.'));

                return;
            }
        }
    }
}
