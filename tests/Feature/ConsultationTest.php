<?php

namespace Tests\Feature;

use App\Models\Consultation;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class ConsultationTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        config(['services.groq.key' => 'test-key']);
        Http::preventStrayRequests();
    }

    private function groqSays(string $text)
    {
        return Http::response(['choices' => [['message' => ['content' => $text]]]]);
    }

    public function test_guest_gets_three_messages_and_no_more()
    {
        Http::fake(['*' => $this->groqSays('Baik')]);

        foreach (['satu', 'dua', 'tiga'] as $text) {
            $this->post('/chat', ['text' => $text])->assertSessionHasNoErrors();
        }
        $this->post('/chat', ['text' => 'empat'])->assertSessionHasErrors('limit');

        Http::assertSentCount(3);
        Http::assertSent(fn ($request) => $request->url() === 'https://api.groq.com/openai/v1/chat/completions'
            && $request->hasHeader('Authorization', 'Bearer test-key')
            && $request['messages'][0]['role'] === 'system');
        $this->assertCount(6, session('guest_messages'));
        $this->get('/chat')->assertInertia(fn ($page) => $page->component('guest-chat')->where('remaining', 0));
    }

    public function test_a_retry_does_not_use_up_the_guest_quota()
    {
        Http::fakeSequence()->push([], 500)->pushResponse($this->groqSays('Baik'));

        $this->post('/chat', ['text' => 'halo'])->assertSessionHasErrors('ai');
        $this->post('/chat')->assertSessionHasNoErrors();
        $this->post('/chat')->assertStatus(422);
        $this->get('/chat')->assertInertia(fn ($page) => $page->where('remaining', 2)->has('messages', 2));
    }

    public function test_guest_conversation_moves_to_the_account_on_register()
    {
        $this->withSession(['guest_messages' => [['role' => 'user', 'text' => 'Belum punya NIB']]]);

        $this->post('/register', ['name' => 'A', 'email' => 'a@example.com', 'password' => 'password', 'password_confirmation' => 'password', 'terms' => true]);

        $consultation = Consultation::sole();
        $this->assertSame('Belum punya NIB', $consultation->title);
        $this->assertNull(session('guest_messages'));
        $this->get('/dashboard')->assertRedirect(route('consultations.show', $consultation));
        $this->get('/dashboard')->assertOk();
    }

    public function test_guest_conversation_moves_to_the_account_on_login()
    {
        $user = User::factory()->create();
        $this->withSession(['guest_messages' => [['role' => 'user', 'text' => 'halo']]]);

        $this->post('/login', ['email' => $user->email, 'password' => 'password']);

        $this->assertSame(1, $user->consultations()->count());
    }

    public function test_user_chats_summarizes_and_the_summary_goes_stale_after_a_new_message()
    {
        $summary = json_encode(['understanding' => 'a', 'needs' => ['b'], 'steps' => ['c'], 'documents' => []]);
        Http::fakeSequence()->pushResponse($this->groqSays('Halo'))->pushResponse($this->groqSays($summary))->pushResponse($this->groqSays('Oke'));
        $this->actingAs($user = User::factory()->create());

        $this->post('/konsultasi', ['text' => 'halo'])->assertSessionHasNoErrors();
        $c = $user->consultations()->sole();
        $this->post(route('consultations.summarize', $c));
        $this->assertSame(['b'], $c->refresh()->summary['needs']);

        $this->post(route('consultations.message', $c), ['text' => 'lanjut']);
        $this->assertNull($c->refresh()->summary);
        $this->assertCount(4, $c->messages);
        $this->get(route('consultations.show', $c))->assertOk();
    }

    public function test_a_groq_failure_keeps_the_message_and_a_malformed_summary_is_rejected()
    {
        Http::fakeSequence()->push([], 500)->pushResponse($this->groqSays('{"understanding":"a"}'));
        $this->actingAs($user = User::factory()->create());

        $this->post('/konsultasi', ['text' => 'halo'])->assertSessionHasErrors('ai');
        $c = $user->consultations()->sole();
        $this->assertCount(1, $c->messages);

        $this->post(route('consultations.summarize', $c))->assertSessionHasErrors('ai');
        $this->assertNull($c->refresh()->summary);
    }

    public function test_another_account_cannot_see_or_change_a_consultation()
    {
        $c = User::factory()->create()->consultations()->create(['messages' => [['role' => 'user', 'text' => 'x']]]);
        $this->actingAs(User::factory()->create());

        $this->get(route('consultations.show', $c))->assertNotFound();
        $this->post(route('consultations.message', $c), ['text' => 'x'])->assertNotFound();
        $this->post(route('consultations.summarize', $c))->assertNotFound();
        $this->delete(route('consultations.destroy', $c))->assertNotFound();
    }

    public function test_welcome_shows_only_on_the_first_visit()
    {
        $this->get('/')->assertInertia(fn ($page) => $page->component('welcome'));
        $this->withCookie('seen_welcome', '1')->get('/')->assertRedirect(route('guest.chat'));
        $this->get('/?intro=1')->assertOk();
    }

    public function test_guides_and_legal_pages_render()
    {
        $this->get('/ketentuan')->assertOk();
        $this->get('/privasi')->assertOk();
        $this->actingAs(User::factory()->create());
        $this->get('/panduan/perizinan')->assertOk();
        $this->get('/panduan/pajak')->assertOk();
        $this->get('/panduan/written_at')->assertNotFound();
    }

    public function test_javanese_cookie_changes_server_text_and_ai_language()
    {
        Http::fake(['*' => $this->groqSays('Nggih')]);

        $this->withUnencryptedCookie('locale', 'jv')->get('/chat')->assertSee('lang="jv"', false);
        $this->post('/chat', ['text' => 'halo']);
        Http::assertSent(fn ($request) => str_contains($request['messages'][0]['content'], 'Basa Jawa'));

        $this->post('/login', ['email' => 'x@example.com', 'password' => 'salah'])
            ->assertSessionHasErrors(['email' => 'Email utawa tembung sandhi ora cocog.']);
    }
}
