<?php

namespace Tests\Feature;

use App\Models\Consultation;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class ConsultationTest extends TestCase
{
    use RefreshDatabase;

    protected function setUp(): void
    {
        parent::setUp();
        config(['services.groq.key' => null, 'services.ai.url' => 'https://ai.test']);
        Cache::put('ai.greeting', ['text' => 'Halo', 'chips' => ['Saya jualan makanan']], 60);
        Http::preventStrayRequests();
    }

    private function groqSays(string $text)
    {
        return Http::response(['choices' => [['message' => ['content' => $text]]]]);
    }

    private function aiSays(string $text)
    {
        return Http::response(['jawaban' => $text, 'sumber' => 'PP 28/2025', 'chips' => ['Lanjut'], 'model' => 'm']);
    }

    public function test_guest_gets_three_messages_and_no_more()
    {
        Http::fake(['*' => $this->aiSays('Baik')]);

        foreach (['satu', 'dua', 'tiga'] as $text) {
            $this->post('/chat', ['text' => $text])->assertSessionHasNoErrors();
        }
        $this->post('/chat', ['text' => 'empat'])->assertSessionHasErrors('limit');

        Http::assertSentCount(3);
        Http::assertSent(fn ($request) => $request->url() === 'https://ai.test/tanya'
            && $request['pertanyaan'] === 'dua'
            && $request['riwayat'] === [['role' => 'user', 'text' => 'satu'], ['role' => 'bot', 'text' => 'Baik']]);
        $this->assertSame('PP 28/2025', session('guest_messages')[1]['source']);
        $this->assertCount(6, session('guest_messages'));
        $this->get('/chat')->assertInertia(fn ($page) => $page->component('guest-chat')->where('remaining', 0));
    }

    public function test_a_retry_does_not_use_up_the_guest_quota()
    {
        Http::fakeSequence()->push([], 500)->pushResponse($this->aiSays('Baik'));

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
        config(['services.groq.key' => 'test-key']);
        Http::fake(['https://ai.test/*' => $this->aiSays('Halo'), 'https://api.groq.com/*' => $this->groqSays($summary)]);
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

    public function test_an_ai_failure_keeps_the_message_and_a_malformed_summary_is_rejected()
    {
        config(['services.groq.key' => 'test-key']);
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

    public function test_legal_pages_render_and_guides_are_gone()
    {
        $this->get('/ketentuan')->assertOk();
        $this->get('/privasi')->assertOk();
        $this->actingAs(User::factory()->create())->get('/panduan/pajak')->assertNotFound();
    }

    public function test_the_services_busy_fallback_counts_as_a_failure()
    {
        Http::fake(['*' => Http::response(['jawaban' => 'Maaf, sibuk', 'model' => null])]);

        $this->post('/chat', ['text' => 'halo'])->assertSessionHasErrors('ai');
        $this->assertCount(1, session('guest_messages'));
    }

    public function test_greeting_falls_back_when_the_service_is_down()
    {
        Cache::forget('ai.greeting');
        Http::fake(['*' => Http::response([], 500)]);

        $this->get('/chat')->assertInertia(fn ($page) => $page->has('greeting.chips', 4));
    }

    public function test_voice_is_transcribed_and_other_files_are_rejected()
    {
        Http::fake(['https://ai.test/transkrip' => Http::response(['teks' => ' perlu PIRT? '])]);
        $audio = UploadedFile::fake()->create('voice.webm', 20, 'audio/webm');

        $this->postJson('/suara', ['audio' => $audio])->assertOk()->assertJson(['text' => 'perlu PIRT?']);
        $this->postJson('/suara', ['audio' => UploadedFile::fake()->create('a.pdf', 20, 'application/pdf')])->assertStatus(422);
    }

    public function test_javanese_cookie_changes_server_text()
    {
        Http::fake(['*' => $this->aiSays('Nggih')]);

        $this->withUnencryptedCookie('locale', 'jv')->get('/chat')->assertSee('lang="jv"', false);
        $this->post('/chat', ['text' => 'halo']);
        $this->post('/login', ['email' => 'x@example.com', 'password' => 'salah'])
            ->assertSessionHasErrors(['email' => 'Email utawa tembung sandhi ora cocog.']);
    }
}
