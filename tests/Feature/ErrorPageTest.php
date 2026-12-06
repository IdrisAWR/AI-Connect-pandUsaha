<?php

namespace Tests\Feature;

use Tests\TestCase;

class ErrorPageTest extends TestCase
{
    public function test_unknown_url_shows_the_custom_page_in_the_chosen_language(): void
    {
        $this->get('/tidak-ada')->assertNotFound()->assertSee('Halaman ini tidak ditemukan');
        $this->withUnencryptedCookie('locale', 'jv')->get('/tidak-ada')->assertSee('Kaca iki ora ketemu');
    }

    public function test_every_error_view_renders(): void
    {
        foreach ([401, 403, 404, 405, 419, 429, 500, 502, 503] as $code) {
            \Route::get("/err-$code", fn () => abort($code));
            config(['app.debug' => false]);

            $this->get("/err-$code")->assertStatus($code)->assertSee('PandUsaha')->assertSee('<svg', false);
        }
    }
}
