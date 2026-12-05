<?php

namespace Tests\Feature;

use App\Models\PushSubscription;
use App\Models\User;
use App\Services\Push;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Mockery;
use Tests\TestCase;

class DocumentReminderTest extends TestCase
{
    use RefreshDatabase;

    private function document(User $user, ?int $daysLeft)
    {
        return $user->documents()->create(['type' => 'PIRT', 'name' => 'PIRT keripik', 'expires_at' => $daysLeft === null ? null : today()->addDays($daysLeft)]);
    }

    public function test_each_milestone_is_sent_once()
    {
        $user = User::factory()->create();
        $due = $this->document($user, 30);
        $this->document($user, 91);
        $this->document($user, null);
        $this->mock(Push::class)->shouldReceive('send')->times(3)->andReturn(1);

        $this->artisan('reminders:send');
        $this->artisan('reminders:send');
        $this->assertSame(30, $due->refresh()->reminded_at_days);

        $this->travel(23)->days();
        $this->artisan('reminders:send');
        $this->assertSame(7, $due->refresh()->reminded_at_days);
        // The 91-day document has now reached 68 days, which is the third send.
    }

    public function test_an_undelivered_reminder_is_tried_again()
    {
        $document = $this->document(User::factory()->create(), -1);
        $this->mock(Push::class)->shouldReceive('send')->twice()->andReturn(0);

        $this->artisan('reminders:send');
        $this->artisan('reminders:send');

        $this->assertNull($document->refresh()->reminded_at_days);
    }

    public function test_changing_the_date_restarts_reminders_and_other_accounts_are_blocked()
    {
        $user = User::factory()->create();
        $document = $this->document($user, 5);
        $document->update(['reminded_at_days' => 7]);
        $url = route('documents.update', $document);

        $this->actingAs(User::factory()->create())->put($url, ['type' => 'PIRT', 'name' => 'x'])->assertNotFound();
        $this->delete(route('documents.destroy', $document))->assertNotFound();

        $this->actingAs($user)->put($url, ['type' => 'PIRT', 'name' => 'x', 'expires_at' => today()->addYear()->format('Y-m-d')])
            ->assertSessionHasNoErrors();
        $this->assertNull($document->refresh()->reminded_at_days);
        $this->get('/dokumen')->assertInertia(fn ($page) => $page->component('documents')->has('documents', 1));
    }

    public function test_only_browser_push_services_can_subscribe()
    {
        $this->actingAs($user = User::factory()->create());
        $keys = ['p256dh' => 'k', 'auth' => 'a'];

        foreach (['https://127.0.0.1/x', 'https://fcm.googleapis.com.evil.test/x', 'http://fcm.googleapis.com/x'] as $endpoint) {
            $this->post('/notifikasi', ['endpoint' => $endpoint, 'keys' => $keys])->assertSessionHasErrors('endpoint');
        }
        $this->post('/notifikasi', ['endpoint' => 'https://fcm.googleapis.com/fcm/send/abc', 'keys' => $keys])->assertSessionHasNoErrors();

        $this->assertSame($user->id, PushSubscription::sole()->user_id);
    }

    protected function tearDown(): void
    {
        Mockery::close();
        parent::tearDown();
    }
}
