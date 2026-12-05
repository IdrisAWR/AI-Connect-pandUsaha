<?php

namespace Tests\Feature;

use Tests\TestCase;

class ProxyTest extends TestCase
{
    private const HEADERS = ['X-Forwarded-Proto' => 'https', 'X-Forwarded-Host' => 'demo.ngrok-free.app'];

    public function test_a_local_tunnel_gets_https_urls()
    {
        $this->get('/dashboard', self::HEADERS)->assertRedirect('https://demo.ngrok-free.app/login');
    }

    public function test_a_remote_client_cannot_fake_the_forwarded_host()
    {
        $this->withServerVariables(['REMOTE_ADDR' => '203.0.113.9'])
            ->get('/dashboard', self::HEADERS)
            ->assertRedirect(config('app.url').'/login');
    }
}
