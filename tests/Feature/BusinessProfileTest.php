<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class BusinessProfileTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        config(['services.groq.key' => 'test-key', 'services.ai.url' => 'https://ai.test']);
        Http::preventStrayRequests();
    }

    private function fakeAi(array $found): void
    {
        Http::fake([
            'https://ai.test/*' => Http::response(['jawaban' => 'Oke', 'model' => 'm']),
            'https://api.groq.com/*' => Http::response(['choices' => [['message' => ['content' => json_encode($found)]]]]),
        ]);
    }

    public function test_chatting_fills_the_profile_without_identity_numbers()
    {
        $this->fakeAi(['product' => 'Keripik tempe', 'documents' => 'NIB 1234567890123', 'location' => '', 'revenue' => ['x']]);
        $this->actingAs($user = User::factory()->create());

        $this->post('/konsultasi', ['text' => 'saya jual keripik tempe']);

        $this->assertSame(['product' => 'Keripik tempe', 'documents' => 'NIB [nomor disembunyikan]'], $user->refresh()->business_profile);
    }

    public function test_fields_the_user_edited_are_not_overwritten_until_cleared()
    {
        $this->fakeAi(['product' => 'Dari AI', 'location' => 'Sleman', 'business_name' => 'Nama AI']);
        $this->actingAs($user = User::factory()->create(['business_name' => 'Warung Saya']));

        $this->put('/profil-usaha', ['business_name' => 'Warung Saya', 'product' => 'Bakpia'])->assertSessionHasNoErrors();
        $this->post('/konsultasi', ['text' => 'halo']);

        $this->assertSame('Warung Saya', $user->refresh()->business_name);
        $this->assertSame('Bakpia', $user->business_profile['product']);
        $this->assertSame('Sleman', $user->business_profile['location']);

        $this->put('/profil-usaha', ['business_name' => 'Warung Saya', 'product' => '', 'location' => 'Sleman']);
        $this->post('/profil-usaha/baca');
        $this->assertSame('Dari AI', $user->refresh()->business_profile['product']);
    }

    public function test_without_a_key_chat_still_works_and_reading_reports_it()
    {
        config(['services.groq.key' => null]);
        $this->fakeAi([]);
        $this->actingAs($user = User::factory()->create());

        $this->post('/konsultasi', ['text' => 'halo'])->assertSessionHasNoErrors();
        $this->post('/profil-usaha/baca')->assertSessionHasErrors('profile');

        Http::assertSentCount(1);
        $this->get('/profil-usaha')->assertInertia(fn ($page) => $page->component('business-profile')->where('canRead', false));
    }

    public function test_profile_can_be_deleted_and_guests_cannot_reach_it()
    {
        $this->get('/profil-usaha')->assertRedirect(route('login'));

        $this->actingAs($user = User::factory()->create(['business_name' => 'X']));
        $this->put('/profil-usaha', ['product' => 'Y']);
        $this->delete('/profil-usaha');

        $this->assertNull($user->refresh()->business_name);
        $this->assertNull($user->business_profile);
    }
}
