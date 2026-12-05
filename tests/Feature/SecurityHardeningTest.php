<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class SecurityHardeningTest extends TestCase
{
    use RefreshDatabase;

    public function test_registration_is_throttled(): void
    {
        foreach (range(1, 6) as $i) {
            $this->post('/register', []);
        }

        $this->post('/register', [])->assertTooManyRequests();
    }

    public function test_changing_the_password_removes_push_devices_and_keeps_this_session(): void
    {
        $user = User::factory()->create();
        $user->pushSubscriptions()->forceCreate(['user_id' => $user->id, 'endpoint' => 'https://fcm.googleapis.com/x', 'public_key' => 'k', 'auth_token' => 'a']);

        $this->actingAs($user)->put('/settings/password', [
            'current_password' => 'password',
            'password' => 'new-password',
            'password_confirmation' => 'new-password',
        ])->assertSessionHasNoErrors();

        $this->assertSame(0, $user->pushSubscriptions()->count());
        $this->get('/settings/password')->assertOk();
    }

    public function test_a_session_with_an_old_password_is_signed_out(): void
    {
        $user = User::factory()->create();

        $this->actingAs($user)
            ->withSession(['password_hash_web' => 'hash-of-the-old-password'])
            ->get('/settings/password')
            ->assertRedirect('/login');

        $this->assertGuest();
    }
}
