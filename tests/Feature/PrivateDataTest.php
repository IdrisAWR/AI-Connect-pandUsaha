<?php

namespace Tests\Feature;

use App\Models\User;
use App\Rules\NoPrivateData;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Validator;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class PrivateDataTest extends TestCase
{
    use RefreshDatabase;

    #[DataProvider('messages')]
    public function test_detection(string $text, bool $allowed): void
    {
        $this->assertSame($allowed, Validator::make(['text' => $text], ['text' => new NoPrivateData])->passes(), $text);
    }

    public static function messages(): array
    {
        return [
            ['NIK saya 3404012345670001', false],
            ['npwp 12.345.678.9-012.000', false],
            ['hubungi 0812-3456-7890', false],
            ['rekening saya 1234567890', false],
            ['password saya: rahasiaku', false],
            ['kode OTP 482913', false],
            ['omzet saya Rp 3.000.000 sebulan', true],
            ['omzet 1500000000 setahun, kena pajak?', true],
            ['saya lupa password OSS, gimana?', true],
            ['apa itu NPWP dan NIB?', true],
        ];
    }

    public function test_private_data_is_never_stored_or_sent(): void
    {
        Http::fake();
        $text = ['text' => 'NIK saya 3404012345670001'];

        $this->post(route('guest.send'), $text)->assertSessionHasErrors('text')->assertSessionMissing('guest_messages');
        $this->actingAs($user = User::factory()->create())->post(route('consultations.store'), $text)->assertSessionHasErrors('text');

        $this->assertSame(0, $user->consultations()->count());
        Http::assertNothingSent();
    }
}
