<?php

namespace App\Services;

use App\Models\User;
use Throwable;

class BusinessProfile
{
    /** Field => what the model should look for. `business_name` lives in its own column. */
    public const FIELDS = [
        'business_name' => 'nama usaha',
        'business_type' => 'bidang usaha, misalnya makanan, perdagangan, jasa',
        'product' => 'produk atau jasa yang dijual',
        'shelf_life' => 'daya tahan produk',
        'location' => 'kabupaten atau kota, tanpa alamat rumah',
        'revenue' => 'perkiraan omzet beserta periodenya',
        'documents' => 'izin atau dokumen yang SUDAH dimiliki, sebutkan jenisnya saja',
        'needs' => 'kendala atau hal yang ingin diurus',
    ];

    public function __construct(private Groq $groq) {}

    public static function configured(): bool
    {
        return filled(config('services.groq.key'));
    }

    /** @return array<string, string> */
    public function values(User $user): array
    {
        $stored = [...($user->business_profile ?? []), 'business_name' => $user->business_name];

        return collect(self::FIELDS)->map(fn ($_, $field) => (string) ($stored[$field] ?? ''))->all();
    }

    /** Reads a conversation into the profile. Returns false when the AI could not be used. */
    public function learn(User $user, array $messages): bool
    {
        if (! self::configured() || $messages === []) {
            return false;
        }

        try {
            $found = $this->groq->extract(array_slice($messages, -12), self::FIELDS);
        } catch (Throwable $e) {
            report($e);

            return false;
        }

        // Re-read: the user may have edited the profile while the model was working.
        $user->refresh();
        $current = $this->values($user);
        $locked = $user->business_profile_locked ?? [];

        foreach (self::FIELDS as $field => $_) {
            $value = $this->clean($found[$field] ?? null);
            // A name given at registration counts as the user's own.
            $keep = in_array($field, $locked, true) || ($field === 'business_name' && $current[$field] !== '');

            if ($value !== '' && ! $keep) {
                $current[$field] = $value;
            }
        }

        $this->store($user, $current, $locked);

        return true;
    }

    /** Saves what the user typed and locks the fields they changed; clearing one unlocks it. */
    public function edit(User $user, array $input): void
    {
        $current = $this->values($user);
        $locked = $user->business_profile_locked ?? [];

        foreach ($current as $field => $old) {
            $new = trim((string) ($input[$field] ?? ''));

            if ($new === $old) {
                continue;
            }

            $current[$field] = $new;
            $locked = $new === '' ? array_diff($locked, [$field]) : [...$locked, $field];
        }

        $this->store($user, $current, array_values(array_unique($locked)));
    }

    private function store(User $user, array $values, array $locked): void
    {
        $name = $values['business_name'];
        unset($values['business_name']);

        $user->forceFill([
            'business_name' => $name === '' ? null : $name,
            'business_profile' => array_filter($values, fn ($value) => $value !== ''),
            'business_profile_locked' => $locked,
        ])->save();
    }

    private function clean(mixed $value): string
    {
        if (! is_string($value)) {
            return '';
        }

        // Identity numbers (NIK, NPWP, NIB, accounts) must never be collected.
        return mb_substr(trim(preg_replace('/\d(?:[ .\-]?\d){9,}/', '[nomor disembunyikan]', $value)), 0, 200);
    }
}
